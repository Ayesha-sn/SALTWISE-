
# ==========================================================
# SALTWISE — MANAGEMENT PATHWAYS
# ==========================================================

from html import escape

import streamlit as st



# ----------------------------------------------------------
# 1. PATHWAY DEFINITIONS
# ----------------------------------------------------------

PATHWAYS = {
    "Rehabilitate": {
        "colour": "#2F6B4F",
        "purpose": (
            "Explore whether existing agricultural land could be "
            "improved through suitable soil and water management."
        ),
        "question": "Can the current land use be supported?",
        "checklist": [
            "Soil salinity by depth",
            "Drainage conditions",
            "Irrigation water quality",
        ],
    },

    "Adapt": {
        "colour": "#A66A12",
        "purpose": (
            "Explore alternative crops or land uses that may better "
            "suit the field's conditions."
        ),
        "question": "Could a different use suit these conditions?",
        "checklist": [
            "Salt-tolerant crop suitability",
            "Water availability",
            "Economic feasibility",
        ],
    },

    "Restore": {
        "colour": "#2D6A87",
        "purpose": (
            "Explore ecological restoration where agriculture may "
            "not be viable or environmentally appropriate."
        ),
        "question": "Would ecological restoration be more appropriate?",
        "checklist": [
            "Native vegetation suitability",
            "Groundwater conditions",
            "Local biodiversity",
        ],
    },
}


# ----------------------------------------------------------
# 2. FIELD-SPECIFIC INVESTIGATION PROMPTS
# ----------------------------------------------------------

def field_prompts(field, pathway):
    """
    Generate investigation prompts from field conditions.
    These prompts do not select or recommend a pathway.
    """

    ece = field["ece"]
    ecw = field["ecw"]

    poor_drainage = (
        str(field["drainage"]).strip().lower() == "poor"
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
    if ece >= 8:
        prompts.append(
            f"Soil ECe is {ece:.1f} dS/m, within the higher screening "
            "ranges. Further soil assessment at multiple depths is important."
        )

    # Irrigation water observations
    if ecw > 3:
        prompts.append(
            f"Water ECw is {ecw:.1f} dS/m. Investigate irrigation water "
            "quality and its suitability for the intended land use."
        )

    elif ecw >= 0.7:
        prompts.append(
            f"Water ECw is {ecw:.1f} dS/m. Check whether this water "
            "is suitable for the intended plants and soil."
        )

    return prompts


# ----------------------------------------------------------
# 3. VISUAL SOIL SALINITY REFERENCE SCALE
# ----------------------------------------------------------

SALINITY_SCALE = [
    (2, "Non-saline", "#4C9A6A"),
    (4, "Very slight", "#A8C66C"),
    (8, "Slight", "#E9C46A"),
    (16, "Moderate", "#F4A261"),
    (40, "Strong", "#E76F51"),
    (float("inf"), "Very strong", "#A4343A"),
]


def render_html(markup):
    """Render a small HTML component inside Streamlit."""
    st.markdown(markup, unsafe_allow_html=True)


def show_salinity_scale(ece):
    """Display a visual ECe reference scale."""

    active_index = next(
        (
            index
            for index, band in enumerate(SALINITY_SCALE)
            if ece < band[0]
        ),
        len(SALINITY_SCALE) - 1,
    )

    scale_cells = []

    for index, (_, label, colour) in enumerate(SALINITY_SCALE):

        is_active = index == active_index

        bar_height = "22px" if is_active else "10px"
        font_weight = "700" if is_active else "400"
        opacity = "1" if is_active else "0.45"

        cell = (
            '<div style="flex:1;text-align:center;">'
            '<div style="height:22px;display:flex;'
            'align-items:flex-end;">'
            f'<div style="width:100%;height:{bar_height};'
            f'background:{colour};opacity:{opacity};'
            'border-radius:4px;"></div></div>'
            f'<div style="font-size:12px;'
            f'font-weight:{font_weight};">{label}</div>'
            '</div>'
        )

        scale_cells.append(cell)

    render_html(
        '<div style="display:flex;gap:4px;margin:4px 0 14px;">'
        + "".join(scale_cells)
        + "</div>"
    )


# ----------------------------------------------------------
# 4. PATHWAY COMPARISON CARDS
# ----------------------------------------------------------

def show_pathway_cards(selected_pathway):
    """Display all three pathways and highlight the selected one."""

    cards = []

    for name, info in PATHWAYS.items():

        colour = info["colour"]
        is_selected = name == selected_pathway

        background = colour if is_selected else "#FFFFFF"
        text_colour = "#FFFFFF" if is_selected else "#27332E"

        card = (
            '<div style="flex:1 1 200px;padding:20px;'
            'border-radius:16px;'
            f'background:{background};color:{text_colour};'
            'border:1px solid #DDDAD0;'
            f'border-top:6px solid {colour};">'
            f'<div style="font-size:21px;font-weight:700;">'
            f'{escape(name)}</div>'
            f'<div style="margin:8px 0 14px;">'
            f'{escape(info["purpose"])}</div>'
            '<div style="font-size:14px;font-style:italic;">'
            f'{escape(info["question"])}</div>'
            '</div>'
        )

        cards.append(card)

    render_html(
        '<div style="display:flex;flex-wrap:wrap;gap:14px;'
        'margin:6px 0 20px;">'
        + "".join(cards)
        + "</div>"
    )


# ----------------------------------------------------------
# 5. MAIN MANAGEMENT PATHWAYS PAGE
# ----------------------------------------------------------

def show_management_pathways(df):

    # ------------------------------------------------------
    # PAGE HEADER
    # ------------------------------------------------------

    render_html(
        '<div style="padding:30px;border-radius:20px;'
        'color:#FFFFFF;'
        'background:linear-gradient(120deg,#1F3D30,#3F7A5C);'
        'margin-bottom:22px;">'
        '<div style="font-size:34px;font-weight:700;">'
        'Management Pathways</div>'
        '<div style="font-size:17px;">'
        'Three directions to explore, guided by the conditions '
        'of each field.</div>'
        '</div>'
    )

    st.write(
        "Explore possible management directions using the available "
        "field information. Pathway selection is for investigation, "
        "not an automatic recommendation."
    )

    # Stop if there are no field records
    if df.empty:
        st.info("No field records are currently available.")
        return

    # ------------------------------------------------------
    # STEP 1 — SELECT A FIELD
    # ------------------------------------------------------

    st.subheader("01 · Select a field")

    selected_field = st.selectbox(
        "Choose a field to explore",
        df["field_id"].tolist(),
        key="management_selected_field",
    )

    field = df[df["field_id"] == selected_field].iloc[0]

    # ------------------------------------------------------
    # STEP 2 — FIELD CONDITION SUMMARY
    # ------------------------------------------------------

    st.subheader("02 · Understand the field condition")

    with st.container(border=True):

        st.markdown(
            f"**{escape(str(field['field_id']))}** "
            f"| {escape(str(field['location']))}"
        )

        col1, col2, col3 = st.columns(3)

        col1.metric(
            "Soil ECe",
            f"{field['ece']:.1f} dS/m",
        )

        col2.metric(
            "Water ECw",
            f"{field['ecw']:.1f} dS/m",
        )

        col3.metric(
            "Drainage",
            str(field["drainage"]),
        )

        # Visual ECe reference
        st.markdown("**Soil salinity reference scale**")
        show_salinity_scale(field["ece"])

        # Classification and review status
        review_status = (
            "Needs review"
            if field["needs_review"]
            else "No review needed"
        )

        st.caption(
            f"Field classification: {field['salinity_level']} "
            f"| Review status: {review_status}"
        )

    # ------------------------------------------------------
    # STEP 3 — COMPARE AND SELECT A PATHWAY
    # ------------------------------------------------------

    st.subheader("03 · Compare and select a pathway")

    pathway = st.radio(
        "Choose a management pathway",
        list(PATHWAYS.keys()),
        horizontal=True,
        label_visibility="collapsed",
        key="management_selected_pathway",
    )

    info = PATHWAYS[pathway]

    # Show all pathways and highlight the selected one
    show_pathway_cards(pathway)

    # ------------------------------------------------------
    # STEP 4 — FIELD-SPECIFIC INVESTIGATION
    # ------------------------------------------------------

    st.subheader(
        f"04 · Investigate {pathway.lower()} for {selected_field}"
    )

    context_col, checklist_col = st.columns(2)

    # Field-specific observations
    with context_col:

        st.markdown("**What stands out in this field?**")

        prompts = field_prompts(field, pathway)

        if prompts:

            for prompt in prompts:

                render_html(
                    '<div style="border-left:5px solid '
                    f'{info["colour"]};'
                    'background:#FFFFFF;color:#27332E;'
                    'padding:12px 16px;border-radius:8px;'
                    'margin-bottom:10px;">'
                    f'{escape(prompt)}'
                    '</div>'
                )

        else:

            st.info(
                "No additional investigation prompts were triggered "
                "by the current screening conditions. This does not "
                "mean the pathway is suitable."
            )

    # Interactive investigation checklist
    with checklist_col:

        with st.container(border=True):

            st.markdown("**Investigation checklist**")

            st.caption(
                "Tick the items as you review the information."
            )

            completed = 0
            checklist_items = info["checklist"]

            for item in checklist_items:

                checked = st.checkbox(
                    item,
                    key=(
                        f"check_{selected_field}_"
                        f"{pathway}_{item}"
                    ),
                )

                if checked:
                    completed += 1

            total = len(checklist_items)

            st.progress(completed / total)

            st.caption(
                f"{completed} of {total} investigation items completed."
            )

            st.caption(
                "Checklist progress is kept for this session only "
                "and is not saved to the database."
            )

    # ------------------------------------------------------
    # STEP 5 — LIMITATIONS AND DISCLAIMER
    # ------------------------------------------------------

    st.divider()

    st.caption(
        "Exploration only. SALTWISE does not automatically select "
        "a pathway or prescribe a management solution. All decisions "
        "require validation by an agricultural or environmental expert. "
        "Individual field measurements are fictional demonstration data."
    )
