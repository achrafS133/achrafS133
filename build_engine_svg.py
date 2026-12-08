"""Build neofetch-style dark_mode.svg / light_mode.svg with ASCII portrait."""
from __future__ import annotations

from pathlib import Path

try:
    from PIL import Image
except ImportError:
    Image = None

ROOT = Path(__file__).parent
PORTRAIT = ROOT / "assets" / "portrait.png"
CHARS = "@%#*+=-:. "


def portrait_ascii(width: int = 38, max_lines: int = 28) -> list[str]:
    if Image is None or not PORTRAIT.exists():
        return [
            "        *** achrafS133 engine ***        ",
            "      @@@@@@@@@@@@@@@@@@@@@@@@      ",
            "    @@  data · ml · pipelines  @@    ",
            "      @@@@@@@@@@@@@@@@@@@@@@@@      ",
        ]
    img = Image.open(PORTRAIT).convert("L")
    h = max(int(img.height * (width / img.width) * 0.55), 12)
    img = img.resize((width, h))
    lines: list[str] = []
    for y in range(img.height):
        row = "".join(
            CHARS[p * len(CHARS) // 256] for p in (img.getpixel((x, y)) for x in range(width))
        )
        lines.append(row.rstrip())
    while lines and not lines[-1].strip():
        lines.pop()
    while lines and not lines[0].strip():
        lines.pop(0)
    return lines[:max_lines]


def ascii_tspans(lines: list[str], x: int = 15, y0: int = 30, dy: int = 18) -> str:
    parts = []
    for i, line in enumerate(lines):
        y = y0 + i * dy
        safe = line.replace("&", "&amp;").replace("<", "&lt;")
        parts.append(f'<tspan x="{x}" y="{y}">{safe}</tspan>')
    return "\n".join(parts)


STATS_BLOCK = """
<tspan x="390" y="30">achraf@portfolio</tspan> ———————————————————————————————————————————
<tspan x="390" y="50" class="cc">. </tspan><tspan class="key">Role</tspan>:<tspan class="cc"> .................... </tspan><tspan class="value">Data &amp; AI Engineer · GenAI</tspan>
<tspan x="390" y="70" class="cc">. </tspan><tspan class="key">Location</tspan>:<tspan class="cc"> ................ </tspan><tspan class="value">Morocco</tspan>
<tspan x="390" y="90" class="cc">. </tspan><tspan class="key">Focus</tspan>:<tspan class="cc"> ..................... </tspan><tspan class="value">Pipelines · APIs · CV</tspan>
<tspan x="390" y="110" class="cc">. </tspan><tspan class="key">Stack</tspan>:<tspan class="cc"> .................... </tspan><tspan class="value">Python · TS · FastAPI · Docker</tspan>
<tspan x="390" y="130" class="cc">. </tspan>
<tspan x="390" y="150" class="cc">. </tspan><tspan class="key">LinkedIn</tspan>:<tspan class="cc"> ........................ </tspan><tspan class="value">achraf-er-rahouti</tspan>
<tspan x="390" y="170" class="cc">. </tspan><tspan class="key">GitHub</tspan>:<tspan class="cc"> ............................ </tspan><tspan class="value">achrafS133</tspan>
<tspan x="390" y="190" class="cc">. </tspan><tspan class="key">Instagram</tspan>:<tspan class="cc"> ....................... </tspan><tspan class="value">0_ash_raf_0</tspan>
<tspan x="390" y="210" class="cc">. </tspan><tspan class="key">Email</tspan>:<tspan class="cc"> .............. </tspan><tspan class="value">achraf.errahouti.dev@gmail.com</tspan>
<tspan x="390" y="240">— GitHub engine ——————————————————————————————————————————</tspan>
<tspan x="390" y="260" class="cc">. </tspan><tspan class="key">Repos</tspan>:<tspan class="cc" id="repo_data_dots"> .... </tspan><tspan class="value" id="repo_data">0</tspan> &#123;<tspan class="key">Contributed</tspan>: <tspan class="value" id="contrib_data">0</tspan>&#125; | <tspan class="key">Stars</tspan>:<tspan class="cc" id="star_data_dots"> .......... </tspan><tspan class="value" id="star_data">0</tspan>
<tspan x="390" y="280" class="cc">. </tspan><tspan class="key">Commits</tspan>:<tspan class="cc" id="commit_data_dots"> ................ </tspan><tspan class="value" id="commit_data">0</tspan> | <tspan class="key">Followers</tspan>:<tspan class="cc" id="follower_data_dots"> ........ </tspan><tspan class="value" id="follower_data">0</tspan>
<tspan x="390" y="300" class="cc">. </tspan><tspan class="key">Lines of Code</tspan>:<tspan class="cc" id="loc_data_dots">. </tspan><tspan class="value" id="loc_data">—</tspan> ( <tspan class="addColor" id="loc_add">—</tspan><tspan class="addColor">++</tspan>, <tspan id="loc_del_dots"> </tspan><tspan class="delColor" id="loc_del">—</tspan><tspan class="delColor">--</tspan> )
<tspan x="390" y="320" class="cc">. </tspan><tspan class="key">Updated</tspan>:<tspan class="cc"> .................. </tspan><tspan class="value" id="last_updated">Never</tspan>
"""


def svg(theme: str) -> str:
    if theme == "dark":
        bg, ascii_fill = "#161b22", "#8b949e"
        key, value = "#ffa657", "#a5d6ff"
        cc = "#616e7f"
    else:
        bg, ascii_fill = "#ffffff", "#57606a"
        key, value = "#953800", "#0550ae"
        cc = "#8c959f"

    ascii_lines = portrait_ascii()
    ascii_block = ascii_tspans(ascii_lines)

    return f"""<?xml version='1.0' encoding='UTF-8'?>
<svg xmlns="http://www.w3.org/2000/svg" font-family="Consolas, 'Courier New', monospace" width="985px" height="530px" font-size="16px">
<style>
.key {{fill: {key};}}
.value {{fill: {value};}}
.addColor {{fill: #3fb950;}}
.delColor {{fill: #f85149;}}
.cc {{fill: {cc};}}
text, tspan {{white-space: pre;}}
</style>
<rect width="985px" height="530px" fill="{bg}" rx="15"/>
<text x="15" y="30" fill="{ascii_fill}" class="ascii">
{ascii_block}
</text>
<text x="390" y="30" fill="#c9d1d9">
{STATS_BLOCK}
</text>
</svg>
"""


def main() -> None:
    (ROOT / "dark_mode.svg").write_text(svg("dark"), encoding="utf-8")
    (ROOT / "light_mode.svg").write_text(svg("light"), encoding="utf-8")
    print("Wrote dark_mode.svg and light_mode.svg (neofetch engine layout)")


if __name__ == "__main__":
    main()