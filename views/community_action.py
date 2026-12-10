
import streamlit as st


def show_community_action():

    st.title("🤝 Community Action")

    st.write(
        "Small observations and everyday actions can contribute "
        "to a healthier environment in Al Dhafra."
    )

    st.info(
        "This is a demonstration reporting interface. "
        "Submissions are not yet sent to an authority or "
        "permanently stored."
    )

    st.divider()

    # Community reporting
    st.subheader("📍 Report an Environmental Concern")

    st.write(
        "Help identify environmental issues by sharing "
        "observations from your surroundings."
    )

    with st.form("community_report_form"):

        report_type = st.selectbox(
            "What would you like to report?",
            [
                "Water wastage",
                "Illegal dumping",
                "Visible soil degradation",
                "Damaged vegetation",
                "Other environmental concern"
            ]
        )

        location = st.text_input(
            "Location",
            placeholder="e.g. Near Madinat Zayed"
        )

        description = st.text_area(
            "Describe what you observed",
            placeholder="Tell us briefly what you noticed..."
        )

        submitted = st.form_submit_button(
            "Submit Report"
        )

        if submitted:

            if location.strip() and description.strip():

                st.success(
                    "Thank you for contributing! "
                    "Your demonstration report has been submitted "
                    "within this prototype."
                )

                st.write("**Report summary**")
                st.write(f"Concern: {report_type}")
                st.write(f"Location: {location}")
                st.write(f"Description: {description}")

            else:

                st.error(
                    "Please provide both a location "
                    "and a description."
                )

    st.divider()

    # Sustainability missions
    st.subheader("🌍 Community Sustainability Missions")

    st.write(
        "Explore small actions that can support "
        "environmental awareness."
    )

    missions = [
        (
            "Water Watch",
            "Notice and report unnecessary water wastage."
        ),
        (
            "Green Neighbourhood",
            "Observe and document the condition of local vegetation."
        ),
        (
            "Clean Surroundings",
            "Identify and report illegal dumping locations."
        ),
        (
            "Soil Awareness",
            "Learn about soil salinity and share useful "
            "environmental information."
        )
    ]

    for title, description in missions:

        with st.container(border=True):

            st.markdown(f"**{title}**")
            st.write(description)

    st.caption(
        "Community participation is a proposed feature. "
        "Real-world reporting would require appropriate "
        "verification, privacy safeguards and coordination "
        "with relevant authorities."
    )
