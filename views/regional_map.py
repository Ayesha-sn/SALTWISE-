import json
from pathlib import Path

import streamlit as st
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
from shapely.geometry import shape, Point
from shapely.strtree import STRtree


# ------------------------------------------------------------------
# 1. SETTINGS
# ------------------------------------------------------------------

GIS_FILE = Path("data/gis/soil_salinity_0_50cm_simplified.geojson")

SALINITY_COLORS = {
    "Non saline 0-<2 dS/m": "#4C956C",
    "Very slightly saline 2-<4 dS/m": "#A7C957",
    "Slightly saline 4-<8 dS/m": "#F2CC8F",
    "Moderately saline 8-<16 dS/m": "#F4A261",
    "Strongly saline 16-<40 dS/m": "#E76F51",
    "Very strongly saline >=40 dS/m": "#9D4EDD",
    "Not mapped": "#B8B8B8",
}

# Legend, filter and chart order follow the salinity scale, not the alphabet
CATEGORY_ORDER = list(SALINITY_COLORS.keys())

# Approximate town centres for quick demos. Check them before presenting.
EXAMPLE_LOCATIONS = {
    "Choose an example...": None,
    "Madinat Zayed (approx.)": (23.66, 53.70),
    "Ghayathi (approx.)": (23.84, 52.81),
    "Ruwais (approx.)": (24.11, 52.73),
}


# ------------------------------------------------------------------
# 2. DATA LOADING (cached)
# ------------------------------------------------------------------

# cache_resource keeps one shared copy. cache_data would copy the large
# GeoJSON every time the page reruns, which is slow.
@st.cache_resource
def load_regional_geojson():
    """Load the simplified regional soil salinity polygons."""

    with open(GIS_FILE, "r", encoding="utf-8") as file:
        geojson = json.load(file)

    records = []

    for feature in geojson["features"]:
        properties = feature["properties"]

        records.append({
            "OBJECTID": properties["OBJECTID"],
            "CATEGORY": properties.get("CATEGORY") or "Not mapped",
            "RATING": properties.get("RATING"),
            "HECTARES": properties.get("HECTARES"),
            "CONFIDENCELEVEL": properties.get("CONFIDENCELEVEL"),
        })

    return geojson, pd.DataFrame(records)


@st.cache_resource
def build_spatial_index():
    """
    Build a spatial index so a point can be matched to a polygon quickly.

    Returns the index and the OBJECTID of each polygon, in the same order.
    """

    geojson, _ = load_regional_geojson()

    geometries = [shape(f["geometry"]) for f in geojson["features"]]
    object_ids = [f["properties"]["OBJECTID"] for f in geojson["features"]]

    return STRtree(geometries), object_ids


# ------------------------------------------------------------------
# 3. LOCATION LOOKUP
# ------------------------------------------------------------------

def apply_example():
    """Fill the latitude and longitude boxes from the example menu."""

    coords = EXAMPLE_LOCATIONS[st.session_state["example_choice"]]

    if coords:
        st.session_state["lookup_lat"] = coords[0]
        st.session_state["lookup_lon"] = coords[1]


def run_lookup(lat, lon, df):
    """Find the polygon that contains a point and store the result."""

    tree, object_ids = build_spatial_index()

    # Shapely points are (x, y), which means (longitude, latitude)
    hits = tree.query(Point(lon, lat), predicate="intersects")

    result = {"lat": lat, "lon": lon, "found": False}

    if len(hits) > 0:
        object_id = object_ids[int(hits[0])]
        row = df[df["OBJECTID"] == object_id].iloc[0]

        result.update(
            found=True,
            category=row["CATEGORY"],
            hectares=row["HECTARES"],
            rating=row["RATING"],
            confidence=row["CONFIDENCELEVEL"],
        )

    st.session_state["lookup_result"] = result


def show_lookup_section(df):

    st.subheader("📍 Check a location")

    st.write(
        "Enter coordinates to see the mapped soil salinity category "
        "at that point."
    )

    st.session_state.setdefault("lookup_lat", 23.66)
    st.session_state.setdefault("lookup_lon", 53.70)

    st.selectbox(
        "Quick example",
        list(EXAMPLE_LOCATIONS.keys()),
        key="example_choice",
        on_change=apply_example,
    )

    col1, col2 = st.columns(2)

    lat = col1.number_input(
        "Latitude",
        min_value=-90.0,
        max_value=90.0,
        step=0.01,
        format="%.5f",
        key="lookup_lat",
    )

    lon = col2.number_input(
        "Longitude",
        min_value=-180.0,
        max_value=180.0,
        step=0.01,
        format="%.5f",
        key="lookup_lon",
    )

    if st.button("Look up this location", type="primary"):
        run_lookup(lat, lon, df)

    result = st.session_state.get("lookup_result")

    if result is None:
        return

    if not result["found"]:

        st.warning(
            "No classified data was found for this location. It lies "
            "outside the polygons in this dataset. This does not mean the "
            "soil is non-saline."
        )

    elif result["category"] == "Not mapped":

        st.warning(
            "This location is inside an area marked **Not mapped** in the "
            "source dataset, so no salinity category is available. This does "
            "not mean the soil is non-saline."
        )

    else:

        st.success(f"Mapped category: **{result['category']}**")

        c1, c2, c3 = st.columns(3)

        c1.metric("Polygon area", f"{result['hectares']:,.0f} ha")
        c2.metric("Rating", str(result["rating"]))
        c3.metric("Confidence level", str(result["confidence"]))

    st.caption(
        "This is a regional map-based indication for the polygon containing "
        "the point, not a measurement of an individual field. The map uses "
        "simplified geometry, so results close to a polygon boundary are "
        "approximate."
    )


# ------------------------------------------------------------------
# 4. MAP PAGE
# ------------------------------------------------------------------

def show_summary_metrics(df):
    """Summarise the layer by area, which is more meaningful than counts."""

    area = df["HECTARES"].fillna(0)
    total_ha = area.sum()
    unmapped_ha = area[df["CATEGORY"] == "Not mapped"].sum()
    mapped_ha = total_ha - unmapped_ha

    col1, col2, col3 = st.columns(3)

    col1.metric("Classified area", f"{mapped_ha:,.0f} ha")
    col2.metric("Marked 'Not mapped'", f"{unmapped_ha:,.0f} ha")
    col3.metric("Polygons", f"{len(df):,}")


def render_regional_map():

    st.title("Regional Soil Salinity Map")

    st.write(
        "Explore mapped soil salinity across the Abu Dhabi region "
        "using the Environment Agency – Abu Dhabi GIS dataset."
    )

    if not GIS_FILE.exists():
        st.error("The regional GIS dataset could not be found.")
        return

    with st.spinner("Loading regional GIS data..."):
        geojson, df = load_regional_geojson()

    show_summary_metrics(df)

    st.divider()

    show_lookup_section(df)

    st.divider()

    st.subheader("Explore the salinity distribution")

    # Category filter, in scale order
    present = set(df["CATEGORY"].dropna().unique())
    categories = [c for c in CATEGORY_ORDER if c in present]
    categories += sorted(present - set(categories))  # any unexpected labels

    selected_categories = st.multiselect(
        "Choose salinity categories to display",
        options=categories,
        default=categories,
    )

    filtered_df = df[df["CATEGORY"].isin(selected_categories)]

    if filtered_df.empty:
        st.info("Select at least one category to display the map.")
        return

    filtered_ids = set(filtered_df["OBJECTID"])

    filtered_geojson = {
        "type": "FeatureCollection",
        "features": [
            feature
            for feature in geojson["features"]
            if feature["properties"]["OBJECTID"] in filtered_ids
        ],
    }

    fig = px.choropleth_map(
        filtered_df,
        geojson=filtered_geojson,
        locations="OBJECTID",
        featureidkey="properties.OBJECTID",
        color="CATEGORY",
        color_discrete_map=SALINITY_COLORS,
        category_orders={"CATEGORY": CATEGORY_ORDER},
        hover_name="CATEGORY",
        hover_data={
            "OBJECTID": True,
            "HECTARES": ":,.2f",
            "RATING": True,
            "CONFIDENCELEVEL": True,
        },
        map_style="open-street-map",
        zoom=5,
        center={"lat": 23.8, "lon": 54.5},
        opacity=0.65,
        height=650,
    )

    fig.update_layout(
        margin={"r": 0, "t": 10, "l": 0, "b": 0},
        legend_title_text="Soil salinity category",
    )

    fig.update_traces(
        marker_line_width=0.3,
        marker_line_color="#FFFFFF",
    )

    # Show the looked-up location and zoom to it
    result = st.session_state.get("lookup_result")

    if result is not None:

        fig.add_trace(
            go.Scattermap(
                lat=[result["lat"]],
                lon=[result["lon"]],
                mode="markers",
                marker=dict(size=16, color="#1B3A2A"),
                name="Looked-up location",
                hoverinfo="text",
                text=[f"{result['lat']:.4f}, {result['lon']:.4f}"],
            )
        )

        fig.update_layout(
            map=dict(
                center={"lat": result["lat"], "lon": result["lon"]},
                zoom=8,
            )
        )

    st.plotly_chart(fig, use_container_width=True)

    st.caption(
        "Source: Environment Agency – Abu Dhabi, Soil Salinity "
        "0–50 cm GIS layer. Grey polygons represent areas marked "
        "as Not mapped in the source dataset. Gaps with no polygon at all "
        "are also not covered by the dataset."
    )

    st.divider()

    st.subheader("Polygon records")

    st.dataframe(
        filtered_df[
            ["OBJECTID", "CATEGORY", "HECTARES", "RATING", "CONFIDENCELEVEL"]
        ].rename(columns={
            "OBJECTID": "Feature ID",
            "CATEGORY": "Salinity category",
            "HECTARES": "Area (hectares)",
            "RATING": "Rating",
            "CONFIDENCELEVEL": "Confidence level",
        }),
        use_container_width=True,
        hide_index=True,
    )