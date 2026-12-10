
import streamlit as st


def show_management_pathways(df):

    st.title("🌿 Management Pathways")

    st.write(
        "Explore possible management directions based on "
        "the condition of individual fields."
    )

    st.info(
        "These pathways are conceptual options for exploration, "
        "not automatic agricultural recommendations."
    )

    st.divider()

    # Select a field
    selected_field = st.selectbox(
        "Select a field to explore",
        df["field_id"].tolist()
    )

    field = df[df["field_id"] == selected_field].iloc[0]

    # Display field condition
    st.subheader(
        f"{field['field_id']} — {field['location']}"
    )

    col1, col2, col3 = st.columns(3)

    col1.metric("Soil ECe", f"{field['ece']} dS/m")
    col2.metric("Water ECw", f"{field['ecw']} dS/m")
    col3.metric("Drainage", field["drainage"])

    st.divider()

    st.subheader("Explore the three pathways")

    pathway = st.radio(
        "Choose a management pathway",
        ["Rehabilitate", "Adapt", "Restore"],
        horizontal=True
    )

    st.divider()

    if pathway == "Rehabilitate":

        st.subheader("🌱 Rehabilitate")

        st.write(
            "Explore whether the existing agricultural land "
            "could be improved through suitable soil and "
            "water management."
        )

        st.markdown("**Factors to investigate:**")

        st.markdown(
            "- Soil salinity distribution and depth"
            "\n- Irrigation water quality"
            "\n- Drainage capacity and water movement"
            "\n- Soil structure and infiltration"
        )

        if field["drainage"] == "Poor":
            st.warning(
                "This demonstration field has poor drainage. "
                "Investigate drainage constraints before "
                "considering rehabilitation."
            )

        if field["ece"] >= 8:
            st.warning(
                "The ECe value is in the higher screening "
                "ranges. Further soil assessment is important."
            )

    elif pathway == "Adapt":

        st.subheader("🌾 Adapt")

        st.write(
            "Explore alternative agricultural crops or land uses "
            "that may be more suitable for the field's conditions."
        )

        st.markdown("**Factors to investigate:**")

        st.markdown(
            "- Salt tolerance of potential crops"
            "\n- Local climate and water availability"
            "\n- Economic feasibility"
            "\n- Soil and irrigation suitability"
        )

        st.info(
            "Salt-tolerant crops and halophytes could be "
            "investigated as potential options. Suitability "
            "must be verified for the specific location."
        )

    elif pathway == "Restore":

        st.subheader("🌳 Restore")

        st.write(
            "Explore ecological restoration where agricultural "
            "use may not be viable or environmentally appropriate."
        )

        st.markdown("**Factors to investigate:**")

        st.markdown(
            "- Native vegetation suitability"
            "\n- Soil and groundwater conditions"
            "\n- Local biodiversity"
            "\n- Long-term ecosystem monitoring"
        )

        st.info(
            "Restoration planning should consider native species "
            "and local ecological conditions."
        )

    st.divider()

    st.caption(
        "All field measurements are fictional demonstration data. "
        "A pathway selection represents exploration, not a "
        "confirmed management decision."
    )
