import json
from pathlib import Path

import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
import streamlit as st
from shapely.geometry import shape, Point
from shapely.strtree import STRtree

from views import theme

GIS_FILE = Path("data/gis/soil_salinity_0_50cm_simplified.geojson")

# Order follows the salinity scale
CATEGORY_ORDER = [
    "Non saline 0-<2 dS/m", "Very slightly saline 2-<4 dS/m",
    "Slightly saline 4-<8 dS/m", "Moderately saline 8-<16 dS/m",
    "Strongly saline 16-<40 dS/m", "Very strongly saline >=40 dS/m",
    "Not mapped",
]
SALINITY_COLORS = dict(zip(CATEGORY_ORDER, theme.SALINITY + ["#B9B5AA"]))

# Approximate town centres for quick demos. Check them before presenting.
EXAMPLE_LOCATIONS = {
    "Choose an example...": None,
    "Madinat Zayed (approx.)": (23.66, 53.70),
    "Ghayathi (approx.)": (23.84, 52.81),
    "Ruwais (approx.)": (24.11, 52.73),
}
BASEMAPS = {"Light": "carto-positron", "Streets": "open-street-map"}


# cache_resource avoids copying the large GeoJSON on every rerun
@st.cache_resource
def load_regional_geojson():
    with open(GIS_FILE, "r", encoding="utf-8") as file:
        geojson = json.load(file)
    records = []
    for feature in geojson["features"]:
        p = feature["properties"]
        records.append({
            "OBJECTID": p["OBJECTID"],
            "CATEGORY": p.get("CATEGORY") or "Not mapped",
            "RATING": p.get("RATING"),
            "HECTARES": p.get("HECTARES"),
            "CONFIDENCELEVEL": p.get("CONFIDENCELEVEL"),
        })
    return geojson, pd.DataFrame(records)


@st.cache_resource
def build_spatial_index():
    geojson, _ = load_regional_geojson()
    geometries = [shape(f["geometry"]) for f in geojson["features"]]
    ids = [f["properties"]["OBJECTID"] for f in geojson["features"]]
    return STRtree(geometries), ids


def apply_example():
    coords = EXAMPLE_LOCATIONS[st.session_state["example_choice"]]
    if coords:
        st.session_state["lookup_lat"], st.session_state["lookup_lon"] = coords


def clear_lookup():
    st.session_state.pop("lookup_result", None)


def run_lookup(lat, lon, df):
    tree, ids = build_spatial_index()
    # Shapely points are (longitude, latitude)
    hits = tree.query(Point(lon, lat), predicate="intersects")
    result = {"lat": lat, "lon": lon, "found": False}
    if len(hits) > 0:
        row = df[df["OBJECTID"] == ids[int(hits[0])]].iloc[0]
        result.update(found=True, category=row["CATEGORY"],
                      hectares=row["HECTARES"], rating=row["RATING"],
                      confidence=row["CONFIDENCELEVEL"])
    st.session_state["lookup_result"] = result


def area_text(value):
    return "Not recorded" if pd.isna(value) else f"{value:,.0f} ha"


def show_lookup_section(df):
    theme.section("Location search", "Check a location")
    st.session_state.setdefault("lookup_lat", 23.66)
    st.session_state.setdefault("lookup_lon", 53.70)

    c1, c2, c3, c4 = st.columns([3, 2, 2, 2], vertical_alignment="bottom")
    c1.selectbox("Quick example", list(EXAMPLE_LOCATIONS),
                 key="example_choice", on_change=apply_example)
    lat = c2.number_input("Latitude", -90.0, 90.0, step=0.01,
                          format="%.5f", key="lookup_lat")
    lon = c3.number_input("Longitude", -180.0, 180.0, step=0.01,
                          format="%.5f", key="lookup_lon")
    if c4.button("Look up", type="primary", use_container_width=True):
        run_lookup(lat, lon, df)

    result = st.session_state.get("lookup_result")
    if result is None:
        return

    if not result["found"]:
        st.warning("No classified data was found for this location. It lies "
                   "outside the polygons in this dataset. This does not mean "
                   "the soil is non-saline.")
    elif result["category"] == "Not mapped":
        st.warning("This location is inside an area marked **Not mapped** in "
                   "the source dataset. This does not mean the soil is "
                   "non-saline.")
    else:
        theme.cards([
            ("Mapped category", result["category"],
             f"{result['lat']:.4f}, {result['lon']:.4f}"),
            ("Polygon area", area_text(result["hectares"]), "Source polygon"),
            ("Rating", result["rating"], "Source attribute"),
            ("Confidence level", result["confidence"], "Source attribute"),
        ])
    st.button("Remove pin", on_click=clear_lookup)
    st.caption("A regional map-based indication for the polygon containing "
               "the point, not a field measurement. The geometry is "
               "simplified, so results near boundaries are approximate.")


def build_map(filtered, geojson, basemap, opacity):
    ids = set(filtered["OBJECTID"])
    subset = {"type": "FeatureCollection", "features": [
        f for f in geojson["features"] if f["properties"]["OBJECTID"] in ids]}
    result = st.session_state.get("lookup_result")
    center = {"lat": 23.8, "lon": 54.0}
    if result:
        center = {"lat": result["lat"], "lon": result["lon"]}

    fig = px.choropleth_map(
        filtered, geojson=subset, locations="OBJECTID",
        featureidkey="properties.OBJECTID", color="CATEGORY",
        color_discrete_map=SALINITY_COLORS,
        category_orders={"CATEGORY": CATEGORY_ORDER},
        custom_data=["CATEGORY", "HECTARES", "RATING",
                     "CONFIDENCELEVEL", "OBJECTID"],
        map_style=basemap, zoom=8 if result else 6, center=center,
        opacity=opacity, height=700)
    fig.update_traces(
        marker_line_width=0.6, marker_line_color="#FFFDF8",
        hovertemplate="<b>%{customdata[0]}</b><br>"
        "Area: %{customdata[1]:,.0f} ha<br>Rating: %{customdata[2]}<br>"
        "Confidence: %{customdata[3]}<br>Feature %{customdata[4]}"
        "<extra></extra>")

    if result:
        # cream halo behind a terracotta pin
        for size, colour in ((24, "#FFFDF8"), (14, theme.CLAY)):
            fig.add_trace(go.Scattermap(
                lat=[result["lat"]], lon=[result["lon"]], mode="markers",
                marker=dict(size=size, color=colour),
                hovertemplate="<b>Looked-up location</b><br>"
                "%{lat:.4f}, %{lon:.4f}<extra></extra>"))

    fig.update_layout(
        margin=dict(r=0, t=0, l=0, b=0), showlegend=False,
        uirevision=f"{center}",
        hoverlabel=dict(bgcolor="#FFFDF8", bordercolor=theme.FOREST,
                        font=dict(color=theme.INK, size=14)))
    return fig


def render_regional_map():
    theme.apply()
    theme.html("<style>.block-container {max-width:1400px;}</style>")
    theme.section("Environment Agency – Abu Dhabi GIS dataset",
                  "Regional Soil Salinity Map")

    if not GIS_FILE.exists():
        st.error("The regional GIS dataset could not be found.")
        return
    with st.spinner("Loading regional GIS data..."):
        geojson, df = load_regional_geojson()

    area = df["HECTARES"].fillna(0)
    unmapped = area[df["CATEGORY"] == "Not mapped"].sum()
    theme.cards([
        ("Classified area", f"{area.sum() - unmapped:,.0f} ha", "Mapped soil"),
        ("Marked 'Not mapped'", f"{unmapped:,.0f} ha", "No category"),
        ("Polygons", f"{len(df):,}", "In this layer"),
    ])

    show_lookup_section(df)

    theme.section("Spatial view", "Explore the salinity distribution")
    present = set(df["CATEGORY"].dropna())
    categories = [c for c in CATEGORY_ORDER if c in present]
    categories += sorted(present - set(categories))
    totals = df.assign(HECTARES=area).groupby("CATEGORY")["HECTARES"].sum()

    map_col, panel = st.columns([3, 1], gap="medium")
    with panel:
        st.markdown("**Legend and layers**")
        selected = []
        for name in categories:
            swatch, box = st.columns([1, 8])
            with swatch:
                theme.html(f'<div style="width:14px;height:24px;background:'
                           f'{SALINITY_COLORS.get(name, "#777777")};"></div>')
            if box.checkbox(name, value=True, key=f"layer_{name}",
                            help=f"{totals.get(name, 0):,.0f} ha"):
                selected.append(name)
        st.divider()
        basemap = st.radio("Basemap", list(BASEMAPS), horizontal=True)
        opacity = st.slider("Layer opacity", 0.2, 1.0, 0.75, 0.05)

    filtered = df[df["CATEGORY"].isin(selected)]
    if filtered.empty:
        map_col.info("Select at least one category to display the map.")
        return

    with map_col:
        with st.spinner("Drawing map..."):
            event = st.plotly_chart(
                build_map(filtered, geojson, BASEMAPS[basemap], opacity),
                use_container_width=True, theme=None, key="salinity_map",
                on_select="rerun", selection_mode="points",
                config={"scrollZoom": True, "displaylogo": False})
        points = event.selection.points if event else []
        picked = df[df["OBJECTID"] == points[0].get("location")] if points             else df.iloc[0:0]
        if not picked.empty:
            row = picked.iloc[0]
            theme.cards([
                ("Selected polygon", row["CATEGORY"],
                 f"Feature {row['OBJECTID']}"),
                ("Area", area_text(row["HECTARES"]),
                 f"Rating {row['RATING']}, confidence "
                 f"{row['CONFIDENCELEVEL']}"),
            ])
        else:
            st.caption("Hover for details, or click a polygon to inspect it.")

    st.caption("Source: Environment Agency – Abu Dhabi, Soil Salinity 0–50 cm "
               "GIS layer. Grey polygons are marked Not mapped. Gaps with no "
               "polygon are also not covered by the dataset.")

    theme.section("Attribute table", "Polygon records")
    table = filtered[["OBJECTID", "CATEGORY", "HECTARES", "RATING",
                      "CONFIDENCELEVEL"]].rename(columns={
        "OBJECTID": "Feature ID", "CATEGORY": "Salinity category",
        "HECTARES": "Area (hectares)", "RATING": "Rating",
        "CONFIDENCELEVEL": "Confidence level"})
    st.dataframe(table, use_container_width=True, hide_index=True)
    st.download_button("Download shown records",
                       table.to_csv(index=False),
                       "saltwise_polygons.csv", "text/csv")