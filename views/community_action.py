import io
from datetime import datetime

import pandas as pd
import streamlit as st
import streamlit.components.v1 as components
from PIL import Image, ImageOps

from views import theme
from views.badge_export import collectible, png_button
from views.badges import badge_svg


def mission(key, title, description, how, fact, quiz=None):
    data = dict(key=key, title=title, description=description, how=how,
                fact=fact)
    if quiz:
        data["quiz"] = quiz
    return data


MISSIONS = [
    mission("water", "Water Watch",
            "Notice and report unnecessary water wastage.",
            ["Look for leaking pipes, overflowing tanks or sprinklers running at midday.",
             "Note where it is and roughly when you saw it.",
             "Share it through the report form on the Record tab."],
            "In dry regions, water that evaporates from irrigated land can "
            "leave dissolved salts behind in the soil."),
    mission("green", "Green Neighbourhood",
            "Observe and document local vegetation.",
            ["Take a short walk and look at trees, shrubs and farm plots nearby.",
             "Notice any plants that look dry, yellowing or damaged.",
             "Record what you saw and where."],
            "Changes in plant health can sometimes indicate issues with water "
            "availability, soil conditions or other environmental factors."),
    mission("clean", "Clean Surroundings",
            "Identify and report illegal dumping locations.",
            ["Look for waste left in open land, roadsides or empty plots.",
             "Describe the location clearly so others could find it.",
             "Do not touch or move hazardous waste. Observe and report only."],
            "Dumped waste can change the soil and affect the plants growing "
            "around it."),
    mission("soil", "Soil Awareness",
            "Learn about soil salinity and environmental awareness.",
            ["Learn what soil salinity is and why it matters for land use.",
             "Look for white, crusty salt patches on the ground.",
             "Share what you learn with a friend, family member or neighbour."],
            "Soil salinity means too many soluble salts have built up in the soil.",
            {"question": "Why is salty soil a problem for plants?",
             "options": ["It makes it harder for plants to take up water",
                         "It makes the sun brighter",
                         "It stops rain from falling"],
             "answer": "It makes it harder for plants to take up water"}),
]
REPORT_TYPES = ["Water wastage", "Illegal dumping", "Visible soil degradation",
                "Damaged vegetation", "Other environmental concern"]
WHEN_OPTIONS = ["Today", "Yesterday", "Earlier this week", "Not sure"]
RANKS = [(80, "Soil Champion"), (50, "Land Guardian"), (20, "Sprout"),
         (0, "Seedling")]
POINTS_PER_MISSION, POINTS_PER_REPORT = 20, 10
PHOTO_TYPES = ["jpg", "jpeg", "png"]
MAX_PHOTO_MB, MAX_PHOTO_SIDE = 5, 1200

BADGE_DESIGNS = {
    "water": {"title": "WATER SAVER", "subtitle": "Little drops matter",
              "unlock": "Record a Water wastage observation."},
    "green": {"title": "GREEN OBSERVER", "subtitle": "Growing a greener world",
              "unlock": "Record a Damaged vegetation observation."},
    "clean": {"title": "COMMUNITY STEWARD", "subtitle": "Keeping our land lovely",
              "unlock": "Record an Illegal dumping observation."},
    "soil": {"title": "SOIL EXPLORER", "subtitle": "Curious about our Earth",
             "unlock": "Answer the Soil Awareness quiz correctly, or record a "
                       "Visible soil degradation observation."},
}
REPORT_BADGES = {"Water wastage": "water", "Damaged vegetation": "green",
                 "Illegal dumping": "clean", "Visible soil degradation": "soil"}


def draw_badge(key, unlocked=True):
    design = BADGE_DESIGNS[key]
    svg = badge_svg(key, design["title"], design["subtitle"], unlocked)
    return collectible(key, svg) if unlocked else svg


def setup_session():
    st.session_state.setdefault("reports", [])
    st.session_state.setdefault("celebrated", False)
    st.session_state.setdefault("badges", set())


def unlock_badge(key):
    if key in st.session_state["badges"]:
        return False
    st.session_state["badges"].add(key)
    st.toast(f"Badge unlocked: {BADGE_DESIGNS[key]['title'].title()}! "
             "See the My Achievements tab.")
    st.balloons()
    return True


def count_explored():
    return sum(bool(st.session_state.get(f"explored_{m['key']}"))
               for m in MISSIONS)


def get_points():
    return (count_explored() * POINTS_PER_MISSION
            + len(st.session_state["reports"]) * POINTS_PER_REPORT)


def get_rank(points):
    return next(name for minimum, name in RANKS if points >= minimum)


def points_to_next_rank(points):
    for minimum, name in reversed(RANKS):
        if minimum > points:
            return minimum - points, name
    return None


def process_photo(uploaded_file):
    """Re-saves as JPEG, which also removes metadata such as GPS."""
    if uploaded_file.size > MAX_PHOTO_MB * 1024 * 1024:
        return None, f"The photo is larger than {MAX_PHOTO_MB} MB."
    try:
        image = Image.open(io.BytesIO(uploaded_file.getvalue()))
        image = ImageOps.exif_transpose(image).convert("RGB")
        image.thumbnail((MAX_PHOTO_SIDE, MAX_PHOTO_SIDE))
        buffer = io.BytesIO()
        image.save(buffer, format="JPEG", quality=85)
        return buffer.getvalue(), None
    except Exception:
        return None, "The file could not be read as an image."


def show_progress_panel():
    points, explored = get_points(), count_explored()
    next_rank = points_to_next_rank(points)
    note = (f"{next_rank[0]} points to {next_rank[1]}" if next_rank
            else "Top rank reached")
    theme.cards([
        ("Your rank", get_rank(points), note),
        ("Session points", points, "20 per mission, 10 per observation"),
        ("Missions explored", f"{explored} / {len(MISSIONS)}", "This session"),
        ("Badges", f"{len(st.session_state['badges'])} / {len(BADGE_DESIGNS)}",
         "Earned by taking action"),
    ])
    steps = ""
    for minimum, name in reversed(RANKS):
        reached = points >= minimum
        background = theme.FOREST if reached else "#EDE6D6"
        colour = "#F7F3EA" if reached else theme.INK
        steps += (f'<div style="flex:1 1 130px;padding:10px 14px;'
                  f'background:{background};color:{colour};">'
                  f'<b>{name}</b><br><small>{minimum} points</small></div>')
    theme.html('<div style="display:flex;flex-wrap:wrap;gap:4px;'
               f'margin-bottom:12px;">{steps}</div>')


def show_quiz(quiz, key):
    st.markdown("**Quick check**")
    choice = st.radio(quiz["question"], quiz["options"], index=None,
                      key=f"quiz_{key}")
    if choice is None:
        return
    if choice == quiz["answer"]:
        st.success("Correct! Salt in the soil makes water harder for roots "
                   "to absorb.")
        unlock_badge(key)
    else:
        st.warning("Not quite. Have another go!")


def show_missions():
    theme.section("Take part", "Sustainability Missions")
    st.write("Pick a mission, read how to take part, then mark it as explored. "
             "Each mission also has a badge to earn.")
    columns = st.columns(2)
    for i, m in enumerate(MISSIONS):
        with columns[i % 2], st.container(border=True):
            done = st.session_state.get(f"explored_{m['key']}", False)
            status = "Explored" if done else f"+{POINTS_PER_MISSION} points"
            theme.html(f'<div class="eyebrow">Mission {i + 1} · {status}</div>')
            st.markdown(f"### {m['title']}")
            st.write(m["description"])
            with st.expander("How to take part"):
                for number, step in enumerate(m["how"], 1):
                    st.markdown(f"{number}. {step}")
                st.info(f"**Did you know?** {m['fact']}")
                if "quiz" in m:
                    show_quiz(m["quiz"], m["key"])
            st.toggle("Mark as explored", key=f"explored_{m['key']}")
            design = BADGE_DESIGNS[m["key"]]
            if m["key"] in st.session_state["badges"]:
                st.caption(f"Badge unlocked: {design['title'].title()}")
            else:
                st.caption(f"Badge to earn: {design['title'].title()}. "
                           f"{design['unlock']}")


def show_report_form():
    theme.section("Community observations", "Record an Observation")
    st.write("Spotted something in your surroundings? Add it here. A photo is "
             "optional but can help show what you saw.")
    with st.form("community_report_form", clear_on_submit=True):
        left, right = st.columns(2)
        report_type = left.selectbox("What did you notice?", REPORT_TYPES)
        when = right.selectbox("When did you notice it? (optional)",
                               WHEN_OPTIONS)
        location = st.text_input("Location",
                                 placeholder="e.g. Near Madinat Zayed")
        description = st.text_area(
            "Describe what you observed",
            placeholder="Tell us briefly what you noticed...")
        photo = st.file_uploader(
            "Upload a photo (optional)", type=PHOTO_TYPES,
            help=f"JPG, JPEG or PNG, up to {MAX_PHOTO_MB} MB. One per report.")
        st.caption("Avoid uploading photos containing identifiable people, "
                   "vehicle registration plates or other personal information.")
        submitted = st.form_submit_button("Record observation", type="primary")

    if not submitted:
        return
    if not (location.strip() and description.strip()):
        st.error("Please provide both a location and a description.")
        return
    photo_bytes, photo_error = (process_photo(photo) if photo else (None, None))
    st.session_state["reports"].append({
        "Recorded at": datetime.now().strftime("%d %b %Y, %H:%M"),
        "Concern": report_type, "Location": location.strip(), "Noticed": when,
        "Photo": "Yes" if photo_bytes else "—",
        "Description": description.strip(), "_photo": photo_bytes})
    st.success("Your demonstration report has been recorded for this session. "
               "It has not been sent to an authority or permanently saved. "
               f"+{POINTS_PER_REPORT} points!")
    if photo_error:
        st.warning(f"{photo_error} Your report was recorded without a photo.")
    if photo_bytes:
        st.image(photo_bytes, caption="Photo preview (session only)", width=300)
    st.toast("Observation recorded")
    if report_type in REPORT_BADGES:
        unlock_badge(REPORT_BADGES[report_type])


def clear_log():
    st.session_state["reports"] = []
    st.session_state["log_cleared"] = True


def show_session_log():
    theme.section("This session", "My Session Log")
    if st.session_state.pop("log_cleared", False):
        st.success("Session log cleared. Report points and photos have been "
                   "removed. Badges you have earned are kept.")
    reports = st.session_state["reports"]
    if not reports:
        st.info("Nothing recorded yet. Your observations will appear here.")
        return
    with_photos = [r for r in reports if r["_photo"]]
    theme.cards([
        ("Observations", len(reports), "Recorded this session"),
        ("With photos", len(with_photos), "Session only"),
        ("Latest", reports[-1]["Concern"], reports[-1]["Location"]),
    ])
    st.dataframe(pd.DataFrame(reports).drop(columns=["_photo"]),
                 use_container_width=True, hide_index=True)
    if with_photos:
        st.markdown("**Photos from this session**")
        columns = st.columns(3)
        for i, r in enumerate(with_photos):
            columns[i % 3].image(r["_photo"],
                                 caption=f"{r['Concern']}: {r['Location']}")
    st.button("Clear session log", key="clear_community_log",
              on_click=clear_log)


def show_achievements():
    theme.section("Your collection", "My Achievements")
    earned = st.session_state["badges"]
    st.write(f"You've unlocked {len(earned)} of {len(BADGE_DESIGNS)} badges. "
             "Locked badges show how to earn them.")
    st.progress(len(earned) / len(BADGE_DESIGNS))
    columns = st.columns(2)
    for i, (key, design) in enumerate(BADGE_DESIGNS.items()):
        with columns[i % 2], st.container(border=True):
            unlocked = key in earned
            st.image(draw_badge(key, unlocked), use_container_width=True)
            st.markdown(f"**{design['title'].title()}**")
            st.caption(design["subtitle"] if unlocked else design["unlock"])
            if unlocked:
                components.html(png_button(
                    draw_badge(key), f"SALTWISE_{key}_badge.png",
                    f"Download {design['title'].title()} badge"), height=52)
    st.caption("Badges are for this session only and are not stored permanently.")


def show_disclaimer():
    st.caption("Illustrative design only:\n"
               "- Reports and photos are not transmitted to authorities.\n"
               "- Mission progress, points, badges, reports and photos are "
               "session-based and not permanently stored.\n"
               "- A real version would need report verification, privacy "
               "safeguards and coordination with relevant authorities.")


def show_community_action():
    setup_session()
    theme.apply()
    theme.hero("Community Action", "Small observations, local care",
               "Turn environmental awareness into local action. Explore "
               "sustainability missions and record observations from your "
               "surroundings in Al Dhafra.")
    st.info("This is a demonstration interface. Submissions are not sent to an "
            "authority or permanently stored.")
    # Filled last, so points and badges include this run's actions
    panel = st.container()
    if count_explored() < len(MISSIONS):
        st.session_state["celebrated"] = False
    elif not st.session_state["celebrated"]:
        st.balloons()
        st.session_state["celebrated"] = True

    tabs = st.tabs(["Missions", "Record", "My log", "My Achievements"])
    pages = [show_missions, show_report_form, show_session_log,
             show_achievements]
    for tab, page in zip(tabs, pages):
        with tab:
            page()
    with panel:
        show_progress_panel()
    st.divider()
    show_disclaimer()