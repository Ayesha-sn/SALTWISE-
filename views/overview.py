
import streamlit as st


def show_overview(df):

    st.title("🌱 SALTWISE")
    st.markdown("### From Salty Soil to Smarter Land Use")

    st.caption(
        "A soil salinity intelligence prototype for Al Dhafra"
    )

    st.info(
        "Demonstration dashboard: all field records "
        "and measurements are fictional."
    )

    st.divider()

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

    st.dataframe(
        df[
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
        "ECe and ECw are expressed in dS/m. "
        "Salinity categories are broad screening classifications."
    )
