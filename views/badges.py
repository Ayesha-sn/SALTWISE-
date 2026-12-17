"""
Cute collectible badges for SALTWISE, drawn as SVG.

SVG needs no image libraries or system fonts on the server, so the
badges look the same on a laptop and on the deployed app.
"""

import math
from html import escape


# ------------------------------------------------------------------
# 1. PALETTE
# ------------------------------------------------------------------

TEAL = "#5FAFB5"
CORAL = "#CF6566"
CREAM = "#FBE8B5"
CREAM_DARK = "#F0D08C"
BLUE = "#A9D6DB"
PINK = "#F4A7A3"
INK = "#3E4B4B"
LEAF = "#C8E6A0"
LEAF_DARK = "#9FCB7A"
SOIL = "#B9835D"
SOIL_DARK = "#9A6A47"
GREY = "#BFC5C4"
GREY_DARK = "#8F9796"

FONT = "'Trebuchet MS', 'Segoe UI', Arial, Helvetica, sans-serif"

CENTER = 300


# ------------------------------------------------------------------
# 2. SMALL DRAWING HELPERS
# ------------------------------------------------------------------

def _sparkle(x, y, size, fill=CREAM):
    """A four-point twinkle star."""

    return (
        f'<path d="M{x},{y - size} Q{x},{y} {x + size},{y} '
        f'Q{x},{y} {x},{y + size} Q{x},{y} {x - size},{y} '
        f'Q{x},{y} {x},{y - size} Z" fill="{fill}"/>'
    )


def _face(cx, cy, spread=56):
    """A smiling face: eyes, smile and rosy cheeks."""

    half = spread / 2

    return (
        f'<circle cx="{cx - half}" cy="{cy}" r="7" fill="{INK}"/>'
        f'<circle cx="{cx + half}" cy="{cy}" r="7" fill="{INK}"/>'
        f'<path d="M{cx - 10},{cy + 15} Q{cx},{cy + 28} {cx + 10},{cy + 15}" '
        f'stroke="{INK}" stroke-width="4" stroke-linecap="round" fill="none"/>'
        f'<circle cx="{cx - half - 12}" cy="{cy + 14}" r="11" fill="{PINK}" opacity="0.9"/>'
        f'<circle cx="{cx + half + 12}" cy="{cy + 14}" r="11" fill="{PINK}" opacity="0.9"/>'
    )


def _scalloped_background(color, scallops=18, ring_radius=252, bump=46):
    """A circle with a wavy, scalloped edge."""

    bumps = "".join(
        f'<circle cx="{CENTER + ring_radius * math.cos(2 * math.pi * i / scallops):.1f}" '
        f'cy="{CENTER + ring_radius * math.sin(2 * math.pi * i / scallops):.1f}" '
        f'r="{bump}" fill="{color}"/>'
        for i in range(scallops)
    )

    return f'<circle cx="{CENTER}" cy="{CENTER}" r="{ring_radius}" fill="{color}"/>{bumps}'


def _arc_text(path_id, text, radius, bottom, font_size_max=26):
    """
    Text that follows a circle. The top text reads clockwise over the top;
    the bottom text reads left to right along the bottom, with the letters
    upright.
    """

    sweep = 1 if bottom else 0
    left = CENTER - radius
    right = CENTER + radius

    # Shrink long text so it always fits on its arc
    arc_length = math.pi * radius
    size = min(font_size_max, (arc_length * 0.85) / (max(len(text), 1) * 0.72))

    return (
        f'<path id="{path_id}" d="M{left},{CENTER} A{radius},{radius} 0 0 {sweep} {right},{CENTER}" fill="none"/>',
        f'<text font-family="{FONT}" font-weight="800" font-size="{size:.1f}" '
        f'letter-spacing="2" fill="{{text_color}}" text-anchor="middle">'
        f'<textPath href="#{path_id}" xlink:href="#{path_id}" startOffset="50%">'
        f'{escape(text)}</textPath></text>',
    )


# ------------------------------------------------------------------
# 3. THE FOUR CHARACTERS
# ------------------------------------------------------------------

def _art_water():
    drop = "M300,175 C300,175 215,265 215,325 A85,85 0 0 0 385,325 C385,265 300,175 300,175 Z"
    mini = "M0,-30 C0,-30 -20,-8 -20,6 A20,20 0 0 0 20,6 C20,-8 0,-30 0,-30 Z"

    return (
        f'<path d="{drop}" fill="{BLUE}"/>'
        f'<ellipse cx="262" cy="300" rx="9" ry="22" fill="#FFFFFF" opacity="0.55" transform="rotate(22 262 300)"/>'
        + _face(300, 338)
        + f'<g transform="translate(222,232)"><path d="{mini}" fill="{CREAM}"/></g>'
        f'<g transform="translate(392,250) scale(0.8)"><path d="{mini}" fill="{CREAM}"/></g>'
    )


def _art_green():
    return (
        # stem and leaves
        f'<path d="M300,316 V252" stroke="{LEAF_DARK}" stroke-width="8" stroke-linecap="round" fill="none"/>'
        f'<path d="M300,262 C255,262 226,232 224,196 C266,196 300,222 300,262 Z" fill="{LEAF}"/>'
        f'<path d="M300,246 C350,246 382,214 384,174 C338,174 300,204 300,246 Z" fill="{LEAF}"/>'
        f'<path d="M300,262 Q272,240 244,212" stroke="{LEAF_DARK}" stroke-width="3" stroke-linecap="round" fill="none"/>'
        f'<path d="M300,246 Q336,222 366,192" stroke="{LEAF_DARK}" stroke-width="3" stroke-linecap="round" fill="none"/>'
        # pot
        f'<rect x="228" y="312" width="144" height="30" rx="12" fill="{CREAM_DARK}"/>'
        f'<path d="M240,340 H360 L348,414 Q346,426 334,426 H266 Q254,426 252,414 Z" fill="{CREAM}"/>'
        + _face(300, 374, 50)
    )


def _art_clean():
    return (
        # lid and handle
        f'<path d="M276,214 V204 Q276,194 286,194 H314 Q324,194 324,204 V214" '
        f'stroke="{CREAM_DARK}" stroke-width="9" stroke-linejoin="round" fill="none"/>'
        f'<rect x="222" y="214" width="156" height="28" rx="13" fill="{CREAM_DARK}"/>'
        # body
        f'<path d="M238,244 H362 L350,414 Q348,428 334,428 H266 Q252,428 250,414 Z" fill="{CREAM}"/>'
        # little leaf on the bin
        f'<path d="M300,300 C280,296 274,276 284,264 C300,266 308,282 300,300 Z" fill="{LEAF_DARK}"/>'
        + _face(300, 352, 48)
    )


def _art_soil():
    return (
        # sprout
        f'<path d="M300,310 V256" stroke="{LEAF}" stroke-width="8" stroke-linecap="round" fill="none"/>'
        f'<path d="M300,268 C262,268 240,244 238,214 C272,214 300,236 300,268 Z" fill="{LEAF}"/>'
        f'<path d="M300,252 C338,252 362,228 364,198 C330,198 300,220 300,252 Z" fill="{LEAF}"/>'
        # soil mound
        f'<path d="M200,425 C200,345 245,305 300,305 C355,305 400,345 400,425 Z" '
        f'fill="{SOIL}" stroke="{CREAM}" stroke-width="6" stroke-linejoin="round"/>'
        f'<circle cx="238" cy="400" r="7" fill="{SOIL_DARK}"/>'
        f'<circle cx="362" cy="404" r="6" fill="{SOIL_DARK}"/>'
        f'<circle cx="340" cy="338" r="5" fill="{SOIL_DARK}"/>'
        f'<circle cx="262" cy="336" r="4" fill="{SOIL_DARK}"/>'
        + _face(300, 374)
    )


def _art_locked():
    return (
        f'<path d="M258,288 V258 a42,42 0 0 1 84,0 V288" stroke="#FFFFFF" '
        f'stroke-width="16" stroke-linecap="round" fill="none"/>'
        f'<rect x="235" y="282" width="130" height="105" rx="22" fill="#FFFFFF"/>'
        f'<circle cx="300" cy="327" r="14" fill="{GREY_DARK}"/>'
        f'<rect x="293" y="327" width="14" height="34" rx="6" fill="{GREY_DARK}"/>'
    )


# Background colour and drawing for each badge
STYLE = {
    "water": {"color": CORAL, "art": _art_water},
    "green": {"color": TEAL, "art": _art_green},
    "clean": {"color": CORAL, "art": _art_clean},
    "soil": {"color": TEAL, "art": _art_soil},
}


# ------------------------------------------------------------------
# 4. THE BADGE
# ------------------------------------------------------------------

def badge_svg(key, title, subtitle, unlocked=True):
    """
    Return one badge as an SVG string.

    title:     short text shown along the top arc (e.g. "WATER SAVER")
    subtitle:  short text shown along the bottom arc
    unlocked:  False draws a grey locked version
    """

    if unlocked:
        color = STYLE[key]["color"]
        art = STYLE[key]["art"]()
        top_text = title.upper()
        bottom_text = subtitle.upper()
        text_color = CREAM
        line_color = INK
    else:
        color = GREY
        art = _art_locked()
        top_text = "LOCKED"
        bottom_text = "KEEP EXPLORING"
        text_color = "#FFFFFF"
        line_color = GREY_DARK

    top_path, top_label = _arc_text(f"top-{key}", top_text, 194, bottom=False)
    bottom_path, bottom_label = _arc_text(f"bottom-{key}", bottom_text, 214, bottom=True, font_size_max=24)

    top_label = top_label.replace("{text_color}", text_color)
    bottom_label = bottom_label.replace("{text_color}", text_color)

    sparkles = (
        _sparkle(165, 215, 17, CREAM)
        + _sparkle(425, 195, 13, CREAM)
        + _sparkle(430, 400, 15, CREAM)
        + _sparkle(170, 395, 11, CREAM)
    )

    return (
        '<svg xmlns="http://www.w3.org/2000/svg" '
        'xmlns:xlink="http://www.w3.org/1999/xlink" '
        'viewBox="0 0 600 600" width="600" height="600">'
        f"<defs>{top_path}{bottom_path}</defs>"
        + _scalloped_background(color)
        + f'<circle cx="{CENTER}" cy="{CENTER}" r="222" fill="none" stroke="{line_color}" stroke-width="2.5"/>'
        f'<circle cx="{CENTER}" cy="{CENTER}" r="182" fill="#FFFFFF" fill-opacity="0.10" stroke="{line_color}" stroke-width="2.5"/>'
        + top_label
        + bottom_label
        + sparkles
        + art
        + "</svg>"
    )