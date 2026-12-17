import pandas as pd
import streamlit as st

from views import theme

REGION = ["Non saline 0-<2 dS/m", "Very slightly saline 2-<4 dS/m",
          "Slightly saline 4-<8 dS/m", "Moderately saline 8-<16 dS/m",
          "Strongly saline 16-<40 dS/m", "Very strongly saline >=40 dS/m"]
LEVELS = ["Non-saline", "Very slightly saline", "Slightly saline",
          "Moderately saline", "Strongly saline", "Very strongly saline"]


def show_overview(df, gis_data):
    theme.apply()
    theme.hero(
        "SALTWISE", "From Salty Soil to Smarter Land Use",
        "A soil salinity monitoring and decision-support prototype for "
        "understanding land conditions, exploring regional patterns and "
        "identifying possible actions.")
    theme.html('<p class="demo">Demonstration dashboard: all field records '
               'and measurements are fictional.</p>')

    # Regional analysis (calculations unchanged)
    total = gis_data["CLIPPED_HECTARES"].sum()
    boundary_area = 6047969.26
    coverage = total / boundary_area * 100
    is_non = gis_data["CATEGORY"] == REGION[0]
    non_sal = gis_data.loc[is_non, "CLIPPED_HECTARES"].sum()
    saline = gis_data.loc[~is_non, "CLIPPED_HECTARES"].sum()
    saline_pct = saline / total * 100

    theme.section("WRM district-based boundary",
                  "Regional Soil Salinity Analysis")
    theme.cards([
        ("Classified area", f"{total:,.0f} ha", "GIS analysis of mapped soil"),
        ("Non-saline area", f"{non_sal:,.0f} ha",
         f"{non_sal / total * 100:.2f}% of classified area"),
        ("Saline area (ECe ≥ 2)", f"{saline:,.0f} ha",
         f"{saline_pct:.2f}% of classified area"),
    ])
    st.markdown(
        f"Of the soil area successfully classified, **{saline_pct:.1f}%** "
        "falls into a saline category. This highlights the importance of "
        "monitoring soil conditions before choosing land uses or crops."
    )

    # Coverage
    theme.section("GIS data coverage", "How much of the area has data?")
    theme.html(
        '<div style="height:14px;background:#E2DAC8;">'
        f'<div style="height:100%;width:{coverage:.1f}%;'
        f'background:{theme.FOREST};"></div></div>'
    )
    theme.cards([
        ("Classified coverage", f"{coverage:.1f}%",
         f"{total:,.0f} ha of {boundary_area:,.0f} ha"),
        ("Uncovered area", f"{100 - coverage:.1f}%",
         "No classified polygons. This does not mean non-saline."),
    ])

    theme.section("Understanding the problem", "Why salinity matters")
    st.write(
        "Soil salinity can reduce land productivity and limit which crops "
        "can grow successfully. Understanding where salinity occurs is an "
        "important first step towards better land management."
    )

    # Regional chart
    theme.section("Regional evidence", "What the Regional Data Shows")
    chart = gis_data[["CATEGORY", "CLIPPED_HECTARES"]].copy()
    area = chart.groupby("CATEGORY")["CLIPPED_HECTARES"].sum()
    rows = []
    for name, colour in zip(REGION, theme.SALINITY):
        if name in area.index:
            ha = area[name]
            pct = ha / total * 100
            share = "<0.1%" if 0 < pct < 0.1 else f"{pct:.1f}%"
            text = f"{ha:,.0f} ha ({share})"
            rows.append((name, ha, text, colour, f"{name}: {text}"))
    theme.bars(rows)
    st.download_button("Download Regional Salinity Data",
                       data=gis_data.to_csv(index=False),
                       file_name="saltwise_regional_salinity.csv",
                       mime="text/csv")

    # Field health check
    theme.section("Demonstration fields",
                  "Explore Land Conditions & Possible Actions")
    review = int(df["needs_review"].sum())
    very_high = int((df["salinity_level"] == LEVELS[-1]).sum())
    theme.cards([
        ("Registered fields", len(df), "Demonstration records"),
        ("Average soil ECe", f"{df['ece'].mean():.1f} dS/m", "All fields"),
        ("Need review", f"{review} of {len(df)}", "Flagged for a closer look"),
        ("Very strongly saline", very_high, "ECe of 40 dS/m or more"),
    ])
    st.markdown("**Fields to check first**")
    st.caption("Fields are flagged when ECe is ≥ 8.0 dS/m or drainage is "
               "recorded as Poor. A preliminary screening rule, not a diagnosis.")
    flagged = df[df["needs_review"].astype(bool)].sort_values(
        "ece", ascending=False)
    names = {
        "field_id": "Field ID", "location": "Location", "crop": "Crop Type",
        "salinity_level": "Salinity Level", "needs_review": "Review Status",
        "ece": st.column_config.NumberColumn("ECe (dS/m)", format="%.1f"),
        "ecw": st.column_config.NumberColumn("ECw (dS/m)", format="%.1f"),
        "drainage": "Drainage",
    }
    if flagged.empty:
        st.success("No fields are currently flagged for review.")
    else:
        st.dataframe(
            flagged[["field_id", "location", "crop", "ece", "salinity_level"]],
            column_config=names, use_container_width=True, hide_index=True)

    # Field distribution
    theme.section("Field distribution", "Soil Salinity Overview")
    grouped = df.groupby("salinity_level")["field_id"]
    counts = pd.DataFrame({
        "Level": LEVELS,
        "Count": grouped.size().reindex(LEVELS, fill_value=0).values,
        "Fields": grouped.agg(lambda i: ", ".join(i.astype(str)))
        .reindex(LEVELS, fill_value="None").values,
    })
    st.markdown(
        f"**{int(df['salinity_level'].isin(LEVELS[1:]).sum())} of {len(df)} "
        "demonstration fields are saline.**")
    st.caption(f"Chart total: {int(counts['Count'].sum())} of {len(df)} "
               "demonstration fields.")
    theme.bars([
        (level, n, f"{n}  ({ids})" if n else "0", colour,
         f"{level}. Field IDs: {ids}")
        for level, n, ids, colour in zip(
            counts["Level"], counts["Count"], counts["Fields"], theme.SALINITY)
    ])

    # Registry
    theme.section("Field records", "Field Registry")
    st.write("Compare your demonstration fields. ECe measures soil salinity: "
             "a higher value means saltier soil.")
    present = set(df["salinity_level"].dropna())
    chosen = st.selectbox("Filter by salinity level",
                          ["All"] + [x for x in LEVELS if x in present])
    shown = df if chosen == "All" else df[df["salinity_level"] == chosen]
    if shown.empty:
        st.info("No fields to show.")
    else:
        table = shown.sort_values("ece", ascending=False)[
            ["field_id", "location", "crop", "salinity_level",
             "needs_review", "ece", "ecw", "drainage"]].copy()
        table["needs_review"] = table["needs_review"].astype(bool).map(
            {True: "Needs review", False: "No review needed"})

        def tint(level):
            if level not in LEVELS:
                return ""
            i = LEVELS.index(level)
            text = "white" if i in (0, 4, 5) else "black"
            return f"background-color: {theme.SALINITY[i]}; color: {text}"

        st.dataframe(table.style.map(tint, subset=["salinity_level"]),
                     column_config=names, use_container_width=True,
                     hide_index=True)
    st.caption(f"Showing {len(shown)} of {len(df)} demonstration fields. "
               "Salinity categories are broad screening classifications.")

    st.markdown("**Field snapshot**")
    if df.empty:
        st.info("No field records available.")
    else:
        field_id = st.selectbox("Choose a field", df["field_id"].tolist())
        field = df[df["field_id"] == field_id].iloc[0]
        theme.cards([
            (field["location"], field["crop"], field["salinity_level"]),
            ("Soil ECe", f"{field['ece']:.1f} dS/m", "Saturated paste"),
            ("Water ECw", f"{field['ecw']:.1f} dS/m", "Irrigation water"),
            ("Drainage", field["drainage"], "Recorded condition"),
        ])
        if field["needs_review"]:
            st.warning("This field is flagged for review.")
        else:
            st.success("This field is not currently flagged for review.")

    # How it works
    theme.section("From evidence to action", "How SALTWISE Works")
    theme.cards([
        ("Step 01", "See the region", "Mapped GIS soil salinity within the "
         "WRM district-based boundary."),
        ("Step 02", "Check the field", "ECe, ECw, crop and drainage."),
        ("Step 03", "Flag concerns", "Fields are classified, and some are "
         "flagged for a closer look."),
        ("Step 04", "Explore options", "Pathways need expert validation "
         "before real-world use."),
    ])
    can, cannot = st.columns(2)
    can.markdown("**SALTWISE can help you**\n\n- See mapped regional salinity\n"
                 "- Compare demonstration fields\n- Spot fields flagged for review")
    cannot.markdown("**SALTWISE cannot yet**\n\n- Show real-time soil conditions\n"
                    "- Infer soil conditions in unmapped areas\n"
                    "- Give validated farming advice")
    with st.expander("Data sources and limitations"):
        st.markdown(
            "- **Source:** Abu Dhabi regional soil salinity dataset, clipped "
            "to a WRM district-based boundary.\n"
            f"- **Coverage:** classified polygons cover about {coverage:.1f}% "
            "of the boundary. The rest includes unmapped areas and gaps.\n"
            "- **Classification:** based on ECe (saturated paste electrical "
            "conductivity), in dS/m. Review flags are preliminary screening.\n"
            "- **Boundary:** not confirmed to match the current Al Dhafra "
            "administrative boundary.\n"
            "- **Field records:** all field records and measurements are "
            "fictional demonstration data, not verified field observations.")