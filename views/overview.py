
import streamlit as st
import plotly.express as px
import pandas as pd


def show_overview(df, gis_data):

    st.title("🌱 SALTWISE")
    st.markdown("### From Salty Soil to Smarter Land Use")

    st.markdown(
        """
        **What is SALTWISE?**

        SALTWISE is a soil salinity monitoring and decision-support prototype
        designed to help users understand land conditions, explore regional
        salinity patterns, and identify possible land management actions.
        """
    )

    st.caption(
        "Explore the problem, understand the evidence, and discover possible actions."
    )

    st.info(
        "Demonstration dashboard: all field records "
        "and measurements are fictional."
    )

    st.divider()

    # --------------------------------------------------
    # REGIONAL GIS ANALYSIS
    # --------------------------------------------------

    st.subheader("Regional Soil Salinity Analysis")

    st.caption(
        "WRM district-based boundary | GIS analysis of mapped soil salinity"
    )

    total_classified_area = gis_data["CLIPPED_HECTARES"].sum()
    boundary_area = 6047969.26

    coverage_percentage = (
        total_classified_area / boundary_area
    ) * 100

    uncovered_area = boundary_area - total_classified_area

    non_sal = gis_data.loc[
        gis_data["CATEGORY"] == "Non saline 0-<2 dS/m",
        "CLIPPED_HECTARES"
    ].sum()

    saline_area = gis_data.loc[
        gis_data["CATEGORY"] != "Non saline 0-<2 dS/m",
        "CLIPPED_HECTARES"
    ].sum()

    non_sal_percentage = (
        non_sal / total_classified_area
    ) * 100

    saline_percentage = (
        saline_area / total_classified_area
    ) * 100

    col1, col2, col3 = st.columns(3)

    col1.metric(
        "Classified Area",
        f"{total_classified_area:,.0f} ha"
    )

    col2.metric(
        "Non-Saline Area",
        f"{non_sal:,.0f} ha",
        f"{non_sal_percentage:.2f}%"
    )

    col3.metric(
        "Saline Area (ECe ≥ 2)",
        f"{saline_area:,.0f} ha",
        f"{saline_percentage:.2f}%"
    )

    st.caption(
        "Percentages are calculated from classified mapped area, "
        "not the entire WRM boundary."
    )

    st.info(
        f"**What this means:** Of the soil area successfully classified, "
        f"{saline_percentage:.1f}% falls into a saline category "
        "(ECe ≥ 2 dS/m). This highlights the importance of "
        "monitoring soil conditions before choosing land uses or crops."
    )

    # --------------------------------------------------
    # GIS DATA COVERAGE
    # --------------------------------------------------

    with st.container(border=True):

        st.subheader("🗺️ GIS Data Coverage")

        st.write(
            "How much of the WRM district-based boundary has "
            "classified soil salinity data?"
        )

        missing_percentage = 100 - coverage_percentage

        col1, col2 = st.columns(2)

        col1.metric(
            "Classified coverage",
            f"{coverage_percentage:.1f}%"
        )

        col2.metric(
            "Uncovered area",
            f"{missing_percentage:.1f}%"
        )

        st.markdown(
            f"""
            <div style="height:18px; border-radius:9px; overflow:hidden;
                        background:#E4E1D8; margin-bottom:12px;">
                <div style="height:100%; width:{coverage_percentage:.1f}%;
                            background:#2F6B4F;"></div>
            </div>
            """,
            unsafe_allow_html=True,
        )

        st.caption(
            f"{total_classified_area:,.0f} ha of the "
            f"{boundary_area:,.0f} ha boundary has classified data."
        )

        st.info(
            "The uncovered area represents locations without classified "
            "GIS polygons. It does not mean these locations are non-saline.",
            icon="ℹ️",
        )

    # --------------------------------------------------
    # UNDERSTANDING THE PROBLEM
    # --------------------------------------------------

    st.header("1. Understanding the Problem")

    st.write(
        "Soil salinity can reduce land productivity and limit which crops "
        "can grow successfully. Understanding where salinity occurs is "
        "an important first step towards better land management."
    )

    st.divider()

    # --------------------------------------------------
    # REGIONAL EVIDENCE
    # --------------------------------------------------

    st.header("2. What the Regional Data Shows")

    salinity_colors = {
        "Non saline 0-<2 dS/m": "#4C9A6A",
        "Very slightly saline 2-<4 dS/m": "#A8C66C",
        "Slightly saline 4-<8 dS/m": "#E9C46A",
        "Moderately saline 8-<16 dS/m": "#F4A261",
        "Strongly saline 16-<40 dS/m": "#E76F51",
        "Very strongly saline >=40 dS/m": "#A4343A",
    }

    salinity_order = list(salinity_colors)

    gis_chart = gis_data[
        ["CATEGORY", "CLIPPED_HECTARES"]
    ].copy()

    share = (
        gis_chart["CLIPPED_HECTARES"]
        / total_classified_area * 100
    )

    gis_chart["Share"] = share.map(
        lambda x: "<0.1%" if 0 < x < 0.1 else f"{x:.1f}%"
    )

    gis_chart["Area Label"] = [
        f"{area:,.0f} ha ({pct})"
        for area, pct in zip(
            gis_chart["CLIPPED_HECTARES"],
            gis_chart["Share"]
        )
    ]

    fig = px.bar(
        gis_chart,
        x="CLIPPED_HECTARES",
        y="CATEGORY",
        orientation="h",
        color="CATEGORY",
        color_discrete_map=salinity_colors,
        category_orders={"CATEGORY": salinity_order},
        text="Area Label",
        custom_data=["Share"],
        title="Regional Soil Salinity Distribution",
    )

    fig.update_traces(
        textposition="outside",
        cliponaxis=False,
        hovertemplate=(
            "<b>%{y}</b><br>"
            "%{x:,.0f} ha<br>"
            "%{customdata[0]} of classified area"
            "<extra></extra>"
        ),
    )

    fig.update_layout(
        height=450,
        xaxis_title="Area (hectares)",
        yaxis_title="",
        showlegend=False,
        xaxis_range=[
            0,
            gis_chart["CLIPPED_HECTARES"].max() * 1.3
        ],
    )

    st.plotly_chart(fig, use_container_width=True)

    st.download_button(
        label="Download Regional Salinity Data",
        data=gis_data.to_csv(index=False),
        file_name="saltwise_regional_salinity.csv",
        mime="text/csv"
    )

    st.divider()

    # --------------------------------------------------
    # DEMONSTRATION FIELD OVERVIEW
    # --------------------------------------------------

    with st.container(border=True):

        st.header("3. Explore Land Conditions & Possible Actions")

        st.write(
            "Here is a quick health check of the demonstration fields. "
            "Scroll down to the registry to see each one."
        )

        total_fields = len(df)
        average_ece = df["ece"].mean()
        review_fields = int(df["needs_review"].sum())

        high_salinity = int(
            (df["salinity_level"] == "Very strongly saline").sum()
        )

        col1, col2, col3, col4 = st.columns(4)

        cards = [
            (
                col1,
                "Registered fields",
                total_fields,
                "Demonstration records"
            ),
            (
                col2,
                "Average soil ECe",
                f"{average_ece:.1f} dS/m",
                "Average across all fields"
            ),
            (
                col3,
                "Need review",
                f"{review_fields} of {total_fields}",
                "Flagged for a closer look"
            ),
            (
                col4,
                "Very strongly saline",
                high_salinity,
                "ECe of 40 dS/m or more"
            ),
        ]

        for column, label, value, note in cards:
            with column.container(border=True):
                st.metric(label, value)
                st.caption(note)

        st.markdown("**Fields to check first**")

        st.caption(
            "Fields are flagged when ECe is ≥ 8.0 dS/m "
            "or drainage is recorded as Poor. "
            "This is a preliminary screening rule, not a diagnosis."
        )

        review_df = df[
            df["needs_review"].astype(bool)
        ].sort_values(
            "ece",
            ascending=False
        )

        if review_df.empty:

            st.success(
                "No fields are currently flagged for review."
            )

        else:

            st.dataframe(
                review_df[
                    [
                        "field_id",
                        "location",
                        "crop",
                        "ece",
                        "salinity_level"
                    ]
                ],
                column_config={
                    "field_id": "Field",
                    "location": "Location",
                    "crop": "Crop",
                    "ece": st.column_config.NumberColumn(
                        "ECe (dS/m)",
                        format="%.1f"
                    ),
                    "salinity_level": "Salinity level",
                },
                use_container_width=True,
                hide_index=True,
            )

    st.divider()

    # --------------------------------------------------
    # SOIL SALINITY DISTRIBUTION
    # --------------------------------------------------

    st.subheader("Soil Salinity Overview")

    level_colors = {
        "Non-saline": "#4C9A6A",
        "Very slightly saline": "#A8C66C",
        "Slightly saline": "#E9C46A",
        "Moderately saline": "#F4A261",
        "Strongly saline": "#E76F51",
        "Very strongly saline": "#A4343A",
    }

    level_order = list(level_colors)

    grouped = df.groupby("salinity_level")["field_id"]

    salinity_counts = pd.DataFrame({
        "Salinity Level": level_order,

        "Number of Fields": grouped.size().reindex(
            level_order,
            fill_value=0
        ).values,

        "Fields": grouped.agg(
            lambda ids: ", ".join(ids.astype(str))
        ).reindex(
            level_order,
            fill_value="None"
        ).values,
    })

    salinity_counts["Label"] = [
        f"{count}  ({ids})" if count else "0"
        for count, ids in zip(
            salinity_counts["Number of Fields"],
            salinity_counts["Fields"],
        )
    ]

    saline_fields = int(
        df["salinity_level"].isin(level_order[1:]).sum()
    )

    st.markdown(
        f"**{saline_fields} of {len(df)} demonstration fields are saline.**"
    )

    chart_total = int(
        salinity_counts["Number of Fields"].sum()
    )

    st.caption(
        f"Chart total: {chart_total} of {len(df)} demonstration fields."
    )

    fig_fields = px.bar(
        salinity_counts,
        x="Number of Fields",
        y="Salinity Level",
        orientation="h",
        text="Label",
        color="Salinity Level",
        color_discrete_map=level_colors,
        category_orders={
            "Salinity Level": level_order
        },
        custom_data=["Fields"],
    )

    fig_fields.update_traces(
        textposition="outside",
        cliponaxis=False,
        hovertemplate=(
            "<b>%{y}</b><br>"
            "Number of fields: %{x}<br>"
            "Field IDs: %{customdata[0]}"
            "<extra></extra>"
        ),
    )

    fig_fields.update_xaxes(
        visible=False,
        range=[
            0,
            max(
                1,
                salinity_counts["Number of Fields"].max()
            ) * 1.4
        ],
    )

    fig_fields.update_layout(
        height=300,
        showlegend=False,
        yaxis_title="",
        margin=dict(t=10, b=10),
    )

    st.plotly_chart(
        fig_fields,
        use_container_width=True,
        config={"displayModeBar": False},
    )

    st.divider()

    # --------------------------------------------------
    # FIELD REGISTRY
    # --------------------------------------------------

    st.subheader("Field Registry")
    st.write(
        "Compare your demonstration fields. ECe measures soil salinity: "
        "a higher value means saltier soil."
    )

    level_colors = {
        "Non-saline": "#4C9A6A",
        "Very slightly saline": "#A8C66C",
        "Slightly saline": "#E9C46A",
        "Moderately saline": "#F4A261",
        "Strongly saline": "#E76F51",
        "Very strongly saline": "#A4343A",
    }

    present_levels = set(df["salinity_level"].dropna())
    selected_salinity = st.selectbox(
        "Filter by salinity level",
        ["All"] + [x for x in level_colors if x in present_levels],
    )

    filtered_df = df.copy()

    if selected_salinity != "All":
        filtered_df = filtered_df[
            filtered_df["salinity_level"] == selected_salinity
        ]

    if filtered_df.empty:
        st.info("No fields to show.")
    else:
        table = filtered_df.sort_values("ece", ascending=False)[
            [
                "field_id", "location", "crop", "salinity_level",
                "needs_review", "ece", "ecw", "drainage",
            ]
        ].copy()

        table["needs_review"] = table["needs_review"].astype(bool).map(
            {True: "Needs review", False: "No review needed"}
        )

        def color_level(level):
            if level not in level_colors:
                return ""
            text = "white" if level == "Very strongly saline" else "black"
            return f"background-color: {level_colors[level]}; color: {text}"

        st.dataframe(
            table.style.map(color_level, subset=["salinity_level"]),
            column_config={
                "field_id": "Field ID",
                "location": "Location",
                "crop": "Crop Type",
                "salinity_level": "Salinity Level",
                "needs_review": "Review Status",
                "ece": st.column_config.NumberColumn(
                    "ECe (dS/m)", format="%.1f"
                ),
                "ecw": st.column_config.NumberColumn(
                    "ECw (dS/m)", format="%.1f"
                ),
                "drainage": "Drainage",
            },
            use_container_width=True,
            hide_index=True,
        )

    st.caption(
        f"Showing {len(filtered_df)} of {len(df)} demonstration fields. "
        "Salinity categories are broad screening classifications."
    )

    # Field snapshot
    st.markdown("**Field snapshot**")

    if df.empty:
        st.info("No field records available.")
    else:
        field_id = st.selectbox("Choose a field", df["field_id"].tolist())
        field = df[df["field_id"] == field_id].iloc[0]

        with st.container(border=True):
            st.markdown(f"**{field['location']}** | {field['crop']}")

            col1, col2, col3 = st.columns(3)
            col1.metric("Soil ECe", f"{field['ece']:.1f} dS/m")
            col2.metric("Water ECw", f"{field['ecw']:.1f} dS/m")
            col3.metric("Drainage", str(field["drainage"]))

            st.write(f"Salinity level: **{field['salinity_level']}**")

            if field["needs_review"]:
                st.warning("This field is flagged for review.")
            else:
                st.success("This field is not currently flagged for review.")

       # Methodology and limitations
    st.subheader("How SALTWISE Works")
    st.write("Four steps, from regional evidence to possible action.")

    steps = [
        ("01 · See the region",
         "Mapped GIS data shows soil salinity within the WRM "
         "district-based boundary."),
        ("02 · Check the field",
         "Each record holds soil salinity (ECe), water salinity (ECw), "
         "crop and drainage."),
        ("03 · Flag concerns",
         "Fields are classified by salinity, and some are flagged "
         "for a closer look."),
        ("04 · Explore options",
         "Possible management pathways need expert validation "
         "before real-world use."),
    ]

    for row_start in (0, 2):
        columns = st.columns(2)
        for column, (title, text) in zip(
            columns, steps[row_start:row_start + 2]
        ):
            with column.container(border=True):
                st.markdown(f"**{title}**")
                st.write(text)

    can_col, cannot_col = st.columns(2)

    with can_col:
        st.success(
            "**SALTWISE can help you**\n\n"
            "- See mapped regional salinity\n"
            "- Compare demonstration fields\n"
            "- Spot fields flagged for review"
        )

    with cannot_col:
        st.warning(
            "**SALTWISE cannot yet**\n\n"
            "- Show real-time soil conditions\n"
            "- Infer soil conditions in unmapped areas\n"
            "- Give validated farming advice"
        )

    with st.expander("Data sources and limitations"):
        st.markdown(f"""
        - **Source:** Abu Dhabi regional soil salinity dataset, clipped
          to a WRM district-based boundary.
        - **Coverage:** classified polygons cover about
          {coverage_percentage:.1f}% of the boundary. The rest includes
          unmapped areas and gaps.
        - **Classification:** based on ECe (saturated paste electrical
          conductivity), in dS/m. Review flags are preliminary screening.
        - **Boundary:** not confirmed to match the current Al Dhafra
          administrative boundary.
        - **Field records:** All individual field records and measurements
          are fictional demonstration data, not verified field observations.
        """)