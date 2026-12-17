"""Farm-inspired styling for the existing SALTWISE sidebar."""

import base64

import streamlit as st

CSS = """<style>
[data-testid="stSidebar"] {background:linear-gradient(#F7F3EA 60%,#E7E8D5); border-right:1px solid #D8CFBB;}
[data-testid="stSidebar"] [role="radiogroup"] {gap:4px;}
[data-testid="stSidebar"] [role="radiogroup"] label {width:100%; margin:0; padding:9px 12px; border-radius:8px; border-left:4px solid transparent; transition:background .2s, transform .2s;}
[data-testid="stSidebar"] [role="radiogroup"] label:hover {background:#E4E8D6; transform:translateX(3px);}
[data-testid="stSidebar"] [role="radiogroup"] label:has(input:checked) {background:#DCE3CB; border-left-color:#2F4A36;}
[data-testid="stSidebar"] [role="radiogroup"] label:focus-within {outline:2px solid #2F4A36;}
.farm {width:100%; display:block; margin-top:8px; border-radius:12px; pointer-events:none;}
</style>"""


def farm_scene():
    blades = ""
    for i in range(34):
        x, h = 6 + i * 8.6, 14 + (i * 7) % 13
        colour = ("#5F7F5B", "#8A9A7B", "#2F4A36")[i % 3]
        blades += (f'<path class="grass" style="animation-delay:{i * .04:.2f}s,'
                   f'{2.6 + (i % 5) * .3:.1f}s" d="M{x} 182q-1 -{h * .6} 4 -{h}'
                   f'q-1 {h * .5} 2 {h}z" fill="{colour}"/>')

    leaves = "".join(
        f'<circle class="leaf" style="animation-delay:{i * .5}s" cx="{x}" '
        f'cy="{y}" r="{r}" fill="{c}"/>'
        for i, (x, y, r, c) in enumerate([
            (192, 78, 27, "#5F7F5B"), (222, 70, 30, "#2F4A36"),
            (247, 88, 24, "#8A9A7B"), (216, 97, 25, "#5F7F5B")]))

    sprouts = "".join(
        f'<g class="sprout" style="animation-delay:{d}s">'
        f'<path d="M{x} 172v-18" stroke="#2F4A36" stroke-width="3"/>'
        f'<path d="M{x} 160q-14 0 -15 -12q13 -1 15 12q2 -15 16 -15q-1 14 -16 15z"'
        f' fill="#8A9A7B"/></g>' for x, d in ((52, .3), (88, .8), (124, 1.3)))

    return f"""<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 300 200">
<style>
.tree,.grass,.sprout,.leaf{{transform-box:fill-box;transform-origin:50% 100%}}
.tree{{animation:grow 2.4s ease-out both}}
.sprout{{animation:grow 1.6s ease-out both}}
.grass{{animation:grow 1.2s ease-out both,sway 4s ease-in-out infinite alternate}}
.leaf{{animation:sway 4.5s ease-in-out infinite alternate}}
@keyframes grow{{from{{transform:scale(0)}}}}
@keyframes sway{{from{{transform:rotate(-4deg)}}to{{transform:rotate(4deg)}}}}
@media(prefers-reduced-motion:reduce){{*{{animation:none!important}}}}
</style>
<rect width="300" height="200" fill="#EFE8D6"/>
<circle cx="56" cy="52" r="22" fill="#D9C07E"/>
<path d="M0 138Q70 96 160 132T300 122V200H0z" fill="#C5CCAE"/>
<path d="M0 162Q90 134 180 158T300 150V200H0z" fill="#A3B18A"/>
<g class="tree"><path d="M214 172q6-34 2-66h9q-3 34 4 66z" fill="#8B6244"/>{leaves}</g>
<rect y="172" width="300" height="28" fill="#8B6244"/>
<path d="M10 184h280M26 193h250" stroke="#74503A" stroke-width="2" stroke-dasharray="18 10"/>
{sprouts}{blades}</svg>"""


def decorate_sidebar():
    """Call after the existing sidebar code."""
    data = base64.b64encode(farm_scene().encode("utf-8")).decode("ascii")
    st.markdown(CSS, unsafe_allow_html=True)
    st.sidebar.markdown(
        f'<img class="farm" alt="" src="data:image/svg+xml;base64,{data}">',
        unsafe_allow_html=True)