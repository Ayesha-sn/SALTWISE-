

import io

import streamlit as st
import pandas as pd
from datetime import datetime
from PIL import Image, ImageOps


# ------------------------------------------------------------------
# 1. DATA: missions, ranks and report options
# ------------------------------------------------------------------

MISSIONS = [
    {
        "key": "water",
        "icon": "💧",
        "title": "Water Watch",
        "description": "Notice and report unnecessary water wastage.",
        "how": [
            "Look for leaking pipes, overflowing tanks or sprinklers running at midday.",
            "Note where it is and roughly when you saw it.",
            "Share it through the report form on the Record tab.",
        ],
        "fact": (
            "In dry regions, water that evaporates from irrigated land "
            "can leave dissolved salts behind in the soil."
        ),
    },
    {
        "key": "green",
        "icon": "🌿",
        "title": "Green Neighbourhood",
        "description": "Observe and document local vegetation.",
        "how": [
            "Take a short walk and look at trees, shrubs and farm plots nearby.",
            "Notice any plants that look dry, yellowing or damaged.",
            "Record what you saw and where.",
        ],
        "fact": (
            "Changes in plant health can sometimes indicate issues with "
            "water availability, soil conditions or other environmental factors."
        ),
    },
    {
        "key": "clean",
        "icon": "♻️",
        "title": "Clean Surroundings",
        "description": "Identify and report illegal dumping locations.",
        "how": [
            "Look for waste left in open land, roadsides or empty plots.",
            "Describe the location clearly so others could find it.",
            "Do not touch or move hazardous waste. Observe and report only.",
        ],
        "fact": (
            "Dumped waste can change the soil and affect the plants "
            "growing around it."
        ),
    },
    {
        "key": "soil",
        "icon": "🌱",
        "title": "Soil Awareness",
        "description": "Learn about soil salinity and environmental awareness.",
        "how": [
            "Learn what soil salinity is and why it matters for land use.",
            "Look for white, crusty salt patches on the ground.",
            "Share what you learn with a friend, family member or neighbour.",
        ],
        "fact": (
            "Soil salinity means too many soluble salts have built up in the soil."
        ),
        "quiz": {
            "question": "Why is salty soil a problem for plants?",
            "options": [
                "It makes it harder for plants to take up water",
                "It makes the sun brighter",
                "It stops rain from falling",
            ],
            "answer": "It makes it harder for plants to take up water",
        },
    },
]

REPORT_TYPES = [
    "Water wastage",
    "Illegal dumping",
    "Visible soil degradation",
    "Damaged vegetation",
    "Other environmental concern",
]

WHEN_OPTIONS = [
    "Today",
    "Yesterday",
    "Earlier this week",
    "Not sure",
]

# Minimum points required for each rank
RANKS = [
    (80, "🏆 Soil Champion"),
    (50, "🌳 Land Guardian"),
    (20, "🌿 Sprout"),
    (0, "🌱 Seedling"),
]

POINTS_PER_MISSION = 20
POINTS_PER_REPORT = 10

# Photo settings
PHOTO_TYPES = ["jpg", "jpeg", "png"]
MAX_PHOTO_MB = 5
MAX_PHOTO_SIDE = 1200  # pixels, keeps session memory small


# ------------------------------------------------------------------
# 2. SESSION SETUP AND PROGRESS HELPERS
# ------------------------------------------------------------------

def setup_session():
    """Initialise session variables when the page is first opened."""

    if "reports" not in st.session_state:
        st.session_state["reports"] = []

    if "celebrated" not in st.session_state:
        st.session_state["celebrated"] = False


def count_explored():
    """Count the missions marked as explored."""

    return sum(
        1
        for mission in MISSIONS
        if st.session_state.get(
            f"explored_{mission['key']}", False
        )
    )


def get_points():
    """Calculate total points earned during the current session."""

    explored = count_explored()
    reports = len(st.session_state["reports"])

    return (
        explored * POINTS_PER_MISSION
        + reports * POINTS_PER_REPORT
    )


def get_rank(points):
    """Return the rank corresponding to the current points."""

    for minimum, name in RANKS:
        if points >= minimum:
            return name

    return "🌱 Seedling"


def points_to_next_rank(points):
    """Return points needed and next rank, or None at the top rank."""

    for minimum, name in reversed(RANKS):
        if minimum > points:
            return minimum - points, name

    return None


# ------------------------------------------------------------------
# 3. PHOTO HELPER
# ------------------------------------------------------------------

def process_photo(uploaded_file):
    """
    Check and clean an uploaded photo.

    Returns (image_bytes, error_message). If something goes wrong,
    image_bytes is None and error_message explains why.

    The image is re-saved as a JPEG, which also removes hidden
    metadata such as GPS coordinates that phone photos often contain.
    """

    if uploaded_file.size > MAX_PHOTO_MB * 1024 * 1024:
        return None, f"The photo is larger than {MAX_PHOTO_MB} MB."

    try:
        image = Image.open(io.BytesIO(uploaded_file.getvalue()))

        # Fix sideways phone photos, then convert to plain RGB
        image = ImageOps.exif_transpose(image).convert("RGB")

        # Shrink large images to keep the session light
        image.thumbnail((MAX_PHOTO_SIDE, MAX_PHOTO_SIDE))

        buffer = io.BytesIO()
        image.save(buffer, format="JPEG", quality=85)

        return buffer.getvalue(), None

    except Exception:
        return None, "The file could not be read as an image."


# ------------------------------------------------------------------
# 4. PROGRESS PANEL
# ------------------------------------------------------------------

def show_progress_panel():

    explored = count_explored()
    total = len(MISSIONS)
    points = get_points()

    col1, col2, col3 = st.columns(3)

    col1.metric(
        "Your rank",
        get_rank(points),
    )

    col2.metric(
        "Missions explored",
        f"{explored} / {total}",
    )

    col3.metric(
        "Session points",
        points,
    )

    st.progress(explored / total)

    next_rank = points_to_next_rank(points)

    if next_rank:
        needed, name = next_rank

        st.caption(
            f"{needed} more points to reach {name}"
        )
    else:
        st.caption(
            "You have reached the top rank for this session! 🎉"
        )

    st.caption(
        "Earn 20 points for each mission explored and 10 points "
        "for each observation recorded. Points are for this session only."
    )


# ------------------------------------------------------------------
# 5. SOIL AWARENESS QUIZ
# ------------------------------------------------------------------

def show_quiz(quiz, key):
    """Display a multiple-choice question with instant feedback."""

    st.markdown("**🧠 Quick check**")

    choice = st.radio(
        quiz["question"],
        quiz["options"],
        index=None,
        key=f"quiz_{key}",
    )

    if choice is None:
        return

    if choice == quiz["answer"]:
        st.success(
            "Correct! Salt in the soil makes water harder for roots to absorb."
        )
    else:
        st.warning(
            "Not quite. Have another go!"
        )


# ------------------------------------------------------------------
# 6. SUSTAINABILITY MISSION CARDS
# ------------------------------------------------------------------

def show_missions():

    st.subheader("🎯 Sustainability Missions")

    st.write(
        "Pick a mission, read how to take part, then mark it as explored."
    )

    # Display two mission cards per row
    columns = st.columns(2)

    for i, mission in enumerate(MISSIONS):

        with columns[i % 2]:

            with st.container(border=True):

                st.markdown(
                    f"### {mission['icon']} {mission['title']}"
                )

                st.caption(
                    f"Mission {i + 1}"
                )

                st.write(
                    mission["description"]
                )

                with st.expander("How to take part"):

                    for step in mission["how"]:
                        st.markdown(f"- {step}")

                    st.info(
                        f"💡 **Did you know?** {mission['fact']}"
                    )

                    if "quiz" in mission:
                        show_quiz(
                            mission["quiz"],
                            mission["key"],
                        )

                explored = st.checkbox(
                    "Mark as explored",
                    key=f"explored_{mission['key']}",
                )

                if explored:
                    st.success(
                        f"Explored! +{POINTS_PER_MISSION} points"
                    )


# ------------------------------------------------------------------
# 7. COMMUNITY OBSERVATION FORM (with optional photo)
# ------------------------------------------------------------------

def show_report_form():

    st.subheader("📍 Record an Observation")

    st.write(
        "Spotted something in your surroundings? Add it here. "
        "A photo is optional but can help show what you saw."
    )

    with st.form(
        "community_report_form",
        clear_on_submit=True,
    ):

        report_type = st.selectbox(
            "What did you notice?",
            REPORT_TYPES,
        )

        location = st.text_input(
            "Location",
            placeholder="e.g. Near Madinat Zayed",
        )

        when = st.selectbox(
            "When did you notice it? (optional)",
            WHEN_OPTIONS,
        )

        description = st.text_area(
            "Describe what you observed",
            placeholder="Tell us briefly what you noticed...",
        )

        photo = st.file_uploader(
            "Upload a photo (optional)",
            type=PHOTO_TYPES,
            accept_multiple_files=False,
            help=f"JPG, JPEG or PNG, up to {MAX_PHOTO_MB} MB. One photo per report.",
        )

        st.caption(
            "📷 Avoid uploading photos containing identifiable people, "
            "vehicle registration plates or other personal information."
        )

        submitted = st.form_submit_button(
            "Record observation"
        )

    if submitted:

        if location.strip() and description.strip():

            photo_bytes = None
            photo_error = None

            # The photo is optional, so only check it if one was uploaded
            if photo is not None:
                photo_bytes, photo_error = process_photo(photo)

            st.session_state["reports"].append(
                {
                    "Recorded at": datetime.now().strftime(
                        "%d %b %Y, %H:%M"
                    ),
                    "Concern": report_type,
                    "Location": location.strip(),
                    "Noticed": when,
                    "Photo": "📷 Yes" if photo_bytes else "—",
                    "Description": description.strip(),
                    # Stored for display only, hidden from the table
                    "_photo": photo_bytes,
                }
            )

            st.success(
                "Your demonstration report has been recorded for this session. "
                "It has not been sent to an authority or permanently saved. "
                f"+{POINTS_PER_REPORT} points!"
            )

            if photo_error:
                st.warning(
                    f"{photo_error} Your report was recorded without a photo."
                )

            if photo_bytes:
                st.image(
                    photo_bytes,
                    caption="Photo preview (session only)",
                    width=300,
                )

            st.toast(
                "Observation recorded 🌍"
            )

        else:

            st.error(
                "Please provide both a location and a description."
            )


# ------------------------------------------------------------------
# 8. SESSION LOG
# ------------------------------------------------------------------

def show_session_log():

    st.subheader("📋 My Session Log")

    reports = st.session_state["reports"]

    if not reports:

        st.info(
            "Nothing recorded yet. Your observations will appear here."
        )

        return

    # Build the table without the raw photo data
    table = pd.DataFrame(reports).drop(columns=["_photo"])

    st.dataframe(
        table,
        use_container_width=True,
        hide_index=True,
    )

    # Photo gallery: three photos per row
    with_photos = [r for r in reports if r["_photo"]]

    if with_photos:

        st.markdown("**📷 Photos from this session**")

        columns = st.columns(3)

        for i, report in enumerate(with_photos):

            with columns[i % 3]:

                st.image(
                    report["_photo"],
                    caption=f"{report['Concern']}: {report['Location']}",
                )

    if st.button(
        "Clear session log",
        key="clear_community_log",
    ):

        st.session_state["reports"] = []

        st.success(
            "Session log cleared. Report points and photos have been removed."
        )

        st.rerun()


# ------------------------------------------------------------------
# 9. DISCLAIMER
# ------------------------------------------------------------------

def show_disclaimer():

    st.caption(
        "Illustrative design only:\n"
        "- Reports and photos are not transmitted to authorities.\n"
        "- Mission progress, points, reports and photos are session-based "
        "and not permanently stored.\n"
        "- A real version would need report verification, privacy safeguards "
        "and coordination with relevant authorities."
    )


# ------------------------------------------------------------------
# 10. MAIN COMMUNITY ACTION PAGE
# ------------------------------------------------------------------

def show_community_action():

    setup_session()

    st.title("🤝 Community Action")

    st.write(
        "Turn environmental awareness into local action. Explore sustainability "
        "missions and record observations from your surroundings in Al Dhafra."
    )

    st.info(
        "This is a demonstration interface. Submissions are not sent to an "
        "authority or permanently stored."
    )

    # Progress and points
    show_progress_panel()

    # Celebrate when all missions have been explored
    if (
        count_explored() == len(MISSIONS)
        and not st.session_state["celebrated"]
    ):

        st.balloons()
        st.session_state["celebrated"] = True

    elif count_explored() < len(MISSIONS):

        st.session_state["celebrated"] = False

    st.divider()

    # Main page tabs
    tab_missions, tab_report, tab_log = st.tabs(
        [
            "🎯 Missions",
            "📍 Record",
            "📋 My log",
        ]
    )

    with tab_missions:
        show_missions()

    with tab_report:
        show_report_form()

    with tab_log:
        show_session_log()

    st.divider()

    # Transparency and implementation limitations
    show_disclaimer()