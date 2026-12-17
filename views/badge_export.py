"""Glossy finish and PNG download for the badges drawn in views/badges.py."""

import base64
import json

# Original background colours -> SALTWISE colours, per badge
COLOURS = {"water": "#3F7C78", "green": "#5F7F5B",
           "clean": "#AD6044", "soil": "#2F4A36"}


def collectible(key, svg):
    """Add depth, shadow and gloss without changing the badge artwork."""
    for old in ("#CF6566", "#5FAFB5"):
        svg = svg.replace(old, COLOURS[key])

    head, rest = svg.split("</defs>", 1)
    marker = '<circle cx="300" cy="300" r="222"'
    cut = rest.index(marker)
    base, front = rest[:cut], rest[cut:].replace("</svg>", "")
    dark = base.replace(COLOURS[key], "#1E2B22")

    defs = (
        f'<clipPath id="clip-{key}">{base}</clipPath>'
        f'<radialGradient id="depth-{key}" cx="0.4" cy="0.3" r="0.75">'
        '<stop offset="0" stop-color="#fff" stop-opacity="0.28"/>'
        '<stop offset="0.6" stop-color="#fff" stop-opacity="0"/>'
        '<stop offset="1" stop-color="#000" stop-opacity="0.28"/>'
        '</radialGradient>'
        f'<linearGradient id="gloss-{key}" x1="0" y1="0" x2="0" y2="1">'
        '<stop offset="0" stop-color="#fff" stop-opacity="0.45"/>'
        '<stop offset="1" stop-color="#fff" stop-opacity="0"/>'
        '</linearGradient>'
        f'<filter id="soft-{key}" x="-20%" y="-20%" width="140%" height="140%">'
        '<feGaussianBlur stdDeviation="7"/></filter>'
    )

    return (
        f"{head}{defs}</defs>"
        # shrink slightly to leave room for the shadow
        '<g transform="translate(300 292) scale(0.93) translate(-300 -300)">'
        f'<g transform="translate(0 20)" opacity="0.3" filter="url(#soft-{key})">{dark}</g>'
        f'<g transform="translate(0 10)">{dark}</g>'
        f"{base}"
        f'<rect width="600" height="600" fill="url(#depth-{key})" clip-path="url(#clip-{key})"/>'
        '<circle cx="300" cy="300" r="232" fill="none" stroke="#FBE8B5" stroke-width="7"/>'
        f"{front}"
        f'<ellipse cx="300" cy="145" rx="172" ry="88" fill="url(#gloss-{key})" opacity="0.6"/>'
        "</g></svg>"
    )


def png_button(svg, filename, label, size=1600):
    """HTML for a button that saves the badge as a transparent square PNG."""
    data = base64.b64encode(
        svg.replace('width="600" height="600"',
                    f'width="{size}" height="{size}"', 1).encode("utf-8")
    ).decode("ascii")

    return f"""
<div style="text-align:center">
<button id="b" style="background:#2F4A36;color:#F7F3EA;border:0;
border-radius:6px;padding:11px 18px;font:600 15px sans-serif;cursor:pointer">
{label}</button></div>
<script>
document.getElementById("b").onclick = function () {{
  const img = new Image();
  img.onload = function () {{
    const c = document.createElement("canvas");
    c.width = c.height = {size};
    c.getContext("2d").drawImage(img, 0, 0, {size}, {size});
    c.toBlob(function (blob) {{
      const a = document.createElement("a");
      a.href = URL.createObjectURL(blob);
      a.download = {json.dumps(filename)};
      document.body.appendChild(a);
      a.click();
      a.remove();
    }}, "image/png");
  }};
  img.src = "data:image/svg+xml;base64,{data}";
}};
</script>"""