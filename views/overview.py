
import streamlit as st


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

    st.caption("Explore the problem, understand the evidence, and discover possible actions.")

    st.info(
        "Demonstration dashboard: all field records "
        "and measurements are fictional."
    )

    st.divider()

        # Regional GIS analysis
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

    saline_area = total_classified_area - non_sal

    col1, col2, col3 = st.columns(3)

    col1.metric(
        "Classified Area",
        f"{total_classified_area:,.0f} ha"
    )

    col2.metric(
        "Non-Saline Area",
        f"{non_sal:,.0f} ha",
        "65.66%"
    )

    col3.metric(
        "Saline Area (ECe ≥ 2)",
        f"{saline_area:,.0f} ha",
        "34.34%"
    )

    st.caption(
        "Percentages are calculated from classified mapped area, "
        "not the entire WRM boundary."
    )

    st.info(
    f"**What this means:** Of the soil area successfully classified, "
    f"{saline_area / total_classified_area * 100:.1f}% falls into "
    "a saline category (ECe ≥ 2 dS/m). This highlights the importance "
    "of monitoring soil conditions before choosing land uses or crops."
)
     
    st.subheader("Data Coverage")

    st.write(f"**Classified coverage: {coverage_percentage:.1f}%**")
    st.progress(coverage_percentage / 100)

    st.caption(
        f"{uncovered_area:,.0f} ha ({100 - coverage_percentage:.1f}%) "
        "of the WRM boundary is not covered by classified polygons. "
        "This includes unmapped areas and gaps."
    )

    # Problem
    st.header("1. Understanding the Problem")

    st.write(
    "Soil salinity can reduce land productivity and limit which crops "
    "can grow successfully. Understanding where salinity occurs is "
    "an important first step towards better land management."
)

    st.divider()

    # Evidence
    st.header("2. What the Regional Data Shows")
    st.subheader("Regional Soil Salinity Analysis")

    gis_chart = gis_data[
        ["CATEGORY", "CLIPPED_HECTARES"]
    ].copy()

    gis_chart = gis_chart.sort_values(
        "CLIPPED_HECTARES",
        ascending=False
    )

    st.bar_chart(
        gis_chart,
        x="CATEGORY",
        y="CLIPPED_HECTARES"
    )

    st.download_button(
    label="Download Regional Salinity Data",
    data=gis_data.to_csv(index=False),
    file_name="saltwise_regional_salinity.csv",
    mime="text/csv"
    )

    st.divider()

# Action
    st.divider()
    st.header("3. Explore Land Conditions & Possible Actions")

    st.write(
    "Use the field overview and registry below to explore individual "
    "demonstration records, identify fields that may need attention, "
    "and consider possible land management pathways."
)

    # Key performance indicators

    
    
    total_fields = len(df)
    average_ece = df["ece"].mean()
    review_fields = int(df["needs_review"].sum())

    high_salinity = int(
        (df["salinity_level"] == "Very strongly saline").sum()
    )

    col1, col2, col3, col4 = st.columns(4)

    col1.metric("Registered Fields", total_fields)
    col2.metric("Average Soil ECe", f"{average_ece:.1f} dS/m")
    col3.metric("Fields Needing Review", review_fields)
    col4.metric("Very High Salinity", high_salinity)

    st.divider()

    # Salinity distribution
    st.subheader("Soil Salinity Overview")

    salinity_counts = (
        df["salinity_level"]
        .value_counts()
        .rename_axis("Salinity Level")
        .reset_index(name="Number of Fields")
    )

    st.bar_chart(
        salinity_counts,
        x="Salinity Level",
        y="Number of Fields"
    )

    st.divider()

    # Field registry
    st.subheader("Field Registry")

    salinity_options = ["All"] + sorted(df["salinity_level"].dropna().unique().tolist())

    selected_salinity = st.selectbox(
    "Filter fields by salinity level",
    salinity_options
)

    filtered_df = df.copy()

    if selected_salinity != "All":
        filtered_df = filtered_df[
        filtered_df["salinity_level"] == selected_salinity
    ]

    st.dataframe(
    filtered_df[
        [
            "field_id",
            "location",
            "crop",
            "ece",
            "ecw",
            "drainage",
            "salinity_level",
            "needs_review"
        ]
    ],
    use_container_width=True,
    hide_index=True
)

    st.caption(
    f"Showing {len(filtered_df)} of {len(df)} demonstration fields."
)

    st.caption(
        "ECe and ECw are expressed in dS/m. "
        "Salinity categories are broad screening classifications."
    )

    with st.expander("Methodology & Limitations"):
        st.write("""
        **Data source:** Soil salinity GIS data from the Abu Dhabi regional
        soil salinity dataset, clipped to the WRM district-based boundary.

        **Classification:** Salinity categories are based on ECe (saturated
        paste electrical conductivity), measured in dS/m.

        **Coverage:** Classified polygons cover approximately 56.9% of the
        WRM boundary. The remaining area includes unmapped areas and gaps.

        **Limitations:**
        - WRM is a district-based boundary and is not confirmed to represent
          the exact current Al Dhafra administrative boundary.
        - GIS results represent mapped soil data, not real-time measurements.
        - All individual field records and measurements in this dashboard
          are fictional demonstration data.
        - Management pathways are exploratory recommendations, not
          validated agricultural prescriptions.
        """)