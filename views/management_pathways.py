
# ==========================================================
# SALTWISE — MANAGEMENT PATHWAYS
# ==========================================================

from html import escape

import streamlit as st

from views import theme as ui  # your theme file. Change "theme" if the file is named differently.
from config import ECE_REVIEW_THRESHOLD

# Reuse the Land Passport rules and helpers so both pages always agree
from .land_passport import (
    ECW_HIGH_THRESHOLD,
    ECW_LOW_THRESHOLD,
    PAGE_CSS as PASSPORT_CSS,
    POOR_DRAINAGE,
    _number,
    _scale_html,
    _show,
    _text,
    class_index,
    is_flagged,
    show_prompt_triggers,
)


# ----------------------------------------------------------
# 1. PATHWAY DEFINITIONS
# Each checklist item is (title, short hint about why it matters).
# ----------------------------------------------------------

PATHWAYS = {
    "Rehabilitate": {
        "colour": "#2F4A36",
        "purpose": (
            "Explore whether existing agricultural land could be "
            "improved through suitable soil and water management."
        ),
        "question": "Can the current land use be supported?",
        "checklist": [
            (
                "Soil salinity by depth",
                "Salinity can differ between the surface and the root "
                "zone, so one reading may not tell the whole story.",
            ),
            (
                "Drainage conditions",
                "Water that cannot move through or away from the soil "
                "can keep salts in the root zone.",
            ),
            (
                "Irrigation water quality",
                "The salinity of irrigation water affects how much salt "
                "is added to the soil over time.",
            ),
        ],
    },

    "Adapt": {
        "colour": "#A8583B",
        "purpose": (
            "Explore alternative crops or land uses that may better "
            "suit the field's conditions."
        ),
        "question": "Could a different use suit these conditions?",
        "checklist": [
            (
                "Salt-tolerant crop suitability",
                "Crops differ widely in how much salinity they can "
                "tolerate.",
            ),
            (
                "Water availability",
                "Alternative crops and land uses can need different "
                "amounts of water.",
            ),
            (
                "Economic feasibility",
                "A change of crop or land use needs to make practical "
                "and financial sense for the land manager.",
            ),
        ],
    },

    "Restore": {
        "colour": "#4D6B73",
        "purpose": (
            "Explore ecological restoration where agriculture may "
            "not be viable or environmentally appropriate."
        ),
        "question": "Would ecological restoration be more appropriate?",
        "checklist": [
            (
                "Native vegetation suitability",
                "Native plants adapted to local conditions may suit land "
                "where farming is difficult.",
            ),
            (
                "Groundwater conditions",
                "Groundwater depth and quality influence both salinity "
                "and what can grow.",
            ),
            (
                "Local biodiversity",
                "Restoration choices should consider the species and "
                "habitats already present.",
            ),
        ],
    },
}


# Page-specific styling that builds on the shared theme
PAGE_CSS = """<style>
.pwrap {display:grid; grid-template-columns:repeat(auto-fit,minmax(220px,1fr)); gap:16px; margin:14px 0 8px;}
.pcard {background:#FFFDF8; border:1px solid #E2DAC8; border-top:6px solid #8A9A7B; border-radius:6px; padding:22px; transition:transform .2s, box-shadow .2s;}
.pcard:hover {transform:translateY(-3px); box-shadow:0 8px 20px rgba(47,74,54,.10);}
.pcard .tag {font-size:12px; letter-spacing:1.5px; text-transform:uppercase; min-height:1.3em; opacity:.85;}
.pcard .pname {font-family:'Fraunces',Georgia,serif; font-size:26px; margin:2px 0 8px;}
.pcard .pq {font-size:14px; font-style:italic; margin-top:14px;}
.pcard.sel {color:#F7F3EA;}
.prompt {background:#FFFDF8; border:1px solid #E2DAC8; border-left:5px solid #8A9A7B; border-radius:0 6px 6px 0; padding:12px 16px; margin-bottom:10px; font-size:16px;}
.hint {font-size:13px; color:#66705F; margin:-4px 0 12px 28px;}
@media (prefers-reduced-motion:reduce) {.pcard {transition:none;}}
</style>"""


# ----------------------------------------------------------
# 2. FIELD-SPECIFIC INVESTIGATION PROMPTS
# ----------------------------------------------------------

def field_prompts(field, pathway):
    """
    Generate investigation prompts from field conditions.
    These prompts do not select or recommend a pathway.

    The thresholds are the same ones the Land Passport uses.
    """

    ece = _number(field["ece"])
    ecw = _number(field["ecw"])

    poor_drainage = (
        str(field["drainage"]).strip().lower() == POOR_DRAINAGE
    )

    prompts = []

    # Drainage-related observations
    if poor_drainage:

        drainage_prompts = {
            "Rehabilitate": (
                "Drainage is recorded as poor. Investigate what is "
                "limiting water movement and whether it can be addressed."
            ),

            "Adapt": (
                "Drainage is recorded as poor. Check whether potential "
                "crops or alternative land uses can tolerate these conditions."
            ),

            "Restore": (
                "Drainage is recorded as poor. Investigate groundwater "
                "depth, waterlogging and local ecological conditions."
            ),
        }

        prompts.append(drainage_prompts[pathway])

    # Soil salinity observations
    if ece is not None and ece >= ECE_REVIEW_THRESHOLD:
        prompts.append(
            f"Soil ECe is {ece:.1f} dS/m, within the higher screening "
            "ranges. Further soil assessment at multiple depths is important."
        )

    # Irrigation water observations
    if ecw is not None:

        if ecw > ECW_HIGH_THRESHOLD:
            prompts.append(
                f"Water ECw is {ecw:.1f} dS/m. Investigate irrigation water "
                "quality and its suitability for the intended land use."
            )

        elif ecw >= ECW_LOW_THRESHOLD:
            prompts.append(
                f"Water ECw is {ecw:.1f} dS/m. Check whether this water "
                "is suitable for the intended plants and soil."
            )

    return prompts


# ----------------------------------------------------------
# 3. SMALL HELPERS
# ----------------------------------------------------------

def _check_key(field_id, pathway, title):
    """Session key for one checklist item (same format as before)."""

    return f"check_{field_id}_{pathway}_{title}"


def _completed(field_id, pathway):
    """How many checklist items are ticked for a field and pathway."""

    items = PATHWAYS[pathway]["checklist"]

    done = sum(
        1 for title, _ in items
        if st.session_state.get(_check_key(field_id, pathway, title), False)
    )

    return done, len(items)


def _reset_checklist(field_id, pathway):
    for title, _ in PATHWAYS[pathway]["checklist"]:
        st.session_state[_check_key(field_id, pathway, title)] = False


def _progress_bars(rows):
    """
    Progress bars in the theme's style. Each row is
    (label, done, total, colour); the bar shows done out of total.
    """

    body = ""

    for label, done, total, colour in rows:
        pct = done / total * 100 if total else 0

        body += (
            f'<div class="row" title="{escape(label)}: {done} of {total}">'
            f'<div>{escape(label)}</div><div class="track">'
            f'<div class="fill" style="width:{pct:.1f}%;'
            f'background:{colour};"></div></div>'
            f'<div>{done} of {total}</div></div>'
        )

    ui.html(f'<div style="margin:8px 0 20px;">{body}</div>')


def _ecw_band(ecw):
    if ecw is None:
        return "Not recorded"
    if ecw > ECW_HIGH_THRESHOLD:
        return f"Above {ECW_HIGH_THRESHOLD:g} dS/m"
    if ecw >= ECW_LOW_THRESHOLD:
        return f"Between {ECW_LOW_THRESHOLD:g} and {ECW_HIGH_THRESHOLD:g} dS/m"
    return f"Below {ECW_LOW_THRESHOLD:g} dS/m"


# ----------------------------------------------------------
# 4. PAGE SECTIONS
# ----------------------------------------------------------

def show_field_condition(field):
    """Key conditions as cards, with the salinity scale."""

    ece = _number(field["ece"])
    ecw = _number(field["ecw"])

    poor_drainage = (
        str(field["drainage"]).strip().lower() == POOR_DRAINAGE
    )

    if ece is None:
        ece_note = "No ECe recorded"
    elif ece >= ECE_REVIEW_THRESHOLD:
        ece_note = f"At or above the {ECE_REVIEW_THRESHOLD:g} dS/m review threshold"
    else:
        ece_note = f"Below the {ECE_REVIEW_THRESHOLD:g} dS/m review threshold"

    ui.cards([
        ("Soil ECe", _show(ece, "dS/m"), ece_note),
        ("Water ECw", _show(ecw, "dS/m"), _ecw_band(ecw)),
        (
            "Drainage",
            _text(field["drainage"]),
            "Flagged by the screening rules" if poor_drainage
            else "Not flagged by the drainage rule",
        ),
    ])

    if ece is not None:
        ui.html(_scale_html(ece))

    review = "Needs review" if is_flagged(field) else "No review needed"

    ui.html(
        '<p class="demo">'
        f"Classification: {escape(_text(field['salinity_level']))}. "
        f"Review status: {review}. The marker shows where the field's ECe "
        "sits on the six-class scale.</p>"
    )


def show_pathway_cards(selected_pathway):
    """Display all three pathways and highlight the selected one."""

    cards = ""

    for name, info in PATHWAYS.items():

        colour = info["colour"]
        is_selected = name == selected_pathway

        css = "pcard sel" if is_selected else "pcard"
        style = (
            f"border-top-color:{colour};"
            + (f"background:{colour};border-color:{colour};" if is_selected else "")
        )
        tag = "Selected" if is_selected else ""

        cards += (
            f'<div class="{css}" style="{style}">'
            f'<div class="tag">{tag}</div>'
            f'<div class="pname">{escape(name)}</div>'
            f'<div>{escape(info["purpose"])}</div>'
            f'<div class="pq">{escape(info["question"])}</div></div>'
        )

    ui.html(f'<div class="pwrap">{cards}</div>')


def show_prompts(field, pathway, colour):
    st.markdown("**What stands out in this field?**")

    prompts = field_prompts(field, pathway)

    if prompts:

        for prompt in prompts:
            ui.html(
                f'<div class="prompt" style="border-left-color:{colour};">'
                f"{escape(prompt)}</div>"
            )

    else:

        ui.html(
            '<div class="prompt">No additional investigation prompts were '
            "triggered by the current screening conditions. This does not "
            "mean the pathway is suitable.</div>"
        )

    show_prompt_triggers(field)


def show_checklist(field_id, pathway, info):
    with st.container(border=True):

        st.markdown("**Investigation checklist**")

        st.caption("Tick the items as you review the information.")

        for title, hint in info["checklist"]:

            st.checkbox(title, key=_check_key(field_id, pathway, title))

            ui.html(f'<div class="hint">{escape(hint)}</div>')

        done, total = _completed(field_id, pathway)

        _progress_bars([(pathway, done, total, info["colour"])])

        st.button(
            "Reset this checklist",
            key=f"reset_{field_id}_{pathway}",
            on_click=_reset_checklist,
            args=(field_id, pathway),
        )

        st.caption(
            "Checklist progress is kept for this session only "
            "and is not saved to the database."
        )


def show_progress_overview(field_id):
    """Checklist progress for this field across all three pathways."""

    ui.section("Progress", f"Investigation progress for {field_id}")

    rows = []

    for name, info in PATHWAYS.items():
        done, total = _completed(field_id, name)
        rows.append((name, done, total, info["colour"]))

    _progress_bars(rows)


def _summary_text(field, pathway, prompts):
    """Plain-text summary of the investigation so far."""

    field_id = field["field_id"]
    done, total = _completed(field_id, pathway)

    lines = [
        "SALTWISE INVESTIGATION SUMMARY (demonstration data)",
        "",
        f"Field: {_text(field_id)} | {_text(field['location'])}",
        f"Pathway explored: {pathway}",
        "",
        f"Soil ECe: {_show(_number(field['ece']), 'dS/m')}",
        f"Water ECw: {_show(_number(field['ecw']), 'dS/m')}",
        f"Drainage: {_text(field['drainage'])}",
        f"Classification: {_text(field['salinity_level'])}",
        f"Review status: {'Needs review' if is_flagged(field) else 'No review needed'}",
        "",
        "Field-specific prompts:",
    ]

    lines += [f"- {p}" for p in prompts] or ["- None triggered"]

    lines += ["", f"Checklist ({done} of {total} completed):"]

    for title, _hint in PATHWAYS[pathway]["checklist"]:
        ticked = st.session_state.get(_check_key(field_id, pathway, title), False)
        lines.append(f"[{'x' if ticked else ' '}] {title}")

    notes = st.session_state.get(f"notes_{field_id}_{pathway}", "").strip()

    lines += [
        "",
        "Notes:",
        notes or "(none)",
        "",
        "Exploration only. This is not a recommendation or a prescribed "
        "management solution. Decisions require validation by an "
        "agricultural or environmental expert. Field measurements are "
        "fictional demonstration data.",
    ]

    return "\n".join(lines)


def show_notes_and_summary(field, pathway):
    ui.section("Notes", "Record your thinking")

    st.text_area(
        "Notes for this field and pathway",
        key=f"notes_{field['field_id']}_{pathway}",
        placeholder="e.g. Ask a soil specialist about sampling at several depths.",
    )

    st.download_button(
        label="Download investigation summary (TXT)",
        data=_summary_text(
            field, pathway, field_prompts(field, pathway)
        ).encode("utf-8"),
        file_name=f"SALTWISE_{field['field_id']}_{pathway.lower()}_investigation.txt",
        mime="text/plain",
    )

    st.caption(
        "Notes and checklist progress are session-based and are not "
        "saved to the database."
    )


# ----------------------------------------------------------
# 5. MAIN MANAGEMENT PATHWAYS PAGE
# ----------------------------------------------------------

def show_management_pathways(df):

    ui.apply()
    ui.html(PASSPORT_CSS)  # shared scale styling
    ui.html(PAGE_CSS)

    st.title("Management Pathways")

    st.write(
        "Three directions to explore, guided by the conditions of each "
        "field. Pathway selection is for investigation, not an automatic "
        "recommendation."
    )

    # Stop if there are no field records
    if df.empty:
        st.info("No field records are currently available.")
        return

    # ------------------------------------------------------
    # STEP 1: SELECT A FIELD
    # ------------------------------------------------------

    ui.section("Step 1", "Select a field")

    selected_field = st.selectbox(
        "Choose a field to explore",
        df["field_id"].tolist(),
        key="management_selected_field",
    )

    field = df[df["field_id"] == selected_field].iloc[0]

    # ------------------------------------------------------
    # STEP 2: FIELD CONDITION SUMMARY
    # ------------------------------------------------------

    ui.section("Step 2", "Understand the field condition")

    ui.html(
        '<p class="demo" style="margin:0 0 6px;">'
        f"<strong>{escape(_text(field['field_id']))}</strong> "
        f"| {escape(_text(field['location']))}</p>"
    )

    show_field_condition(field)

    # ------------------------------------------------------
    # STEP 3: COMPARE AND SELECT A PATHWAY
    # ------------------------------------------------------

    ui.section("Step 3", "Compare and select a pathway")

    pathway = st.radio(
        "Choose a management pathway",
        list(PATHWAYS.keys()),
        horizontal=True,
        label_visibility="collapsed",
        key="management_selected_pathway",
    )

    info = PATHWAYS[pathway]

    show_pathway_cards(pathway)

    # ------------------------------------------------------
    # STEP 4: FIELD-SPECIFIC INVESTIGATION
    # ------------------------------------------------------

    ui.section(
        "Step 4",
        f"Investigate {pathway.lower()} for {selected_field}",
    )

    context_col, checklist_col = st.columns(2)

    with context_col:
        show_prompts(field, pathway, info["colour"])

    with checklist_col:
        show_checklist(selected_field, pathway, info)

    # ------------------------------------------------------
    # PROGRESS, NOTES AND SUMMARY
    # ------------------------------------------------------

    show_progress_overview(selected_field)

    show_notes_and_summary(field, pathway)

    # ------------------------------------------------------
    # LIMITATIONS AND DISCLAIMER
    # ------------------------------------------------------

    st.divider()

    ui.html(
        '<p class="demo">Exploration only. SALTWISE does not automatically '
        "select a pathway or prescribe a management solution. All decisions "
        "require validation by an agricultural or environmental expert. "
        "Individual field measurements are fictional demonstration data.</p>"
    )