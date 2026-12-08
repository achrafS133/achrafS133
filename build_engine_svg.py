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
SVG_HEIGHT = 580


def portrait_ascii(width: int = 38, max_lines: int = 30) -> list[str]:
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


def ascii_tspans(lines: list[str], x: int = 15, y0: int = 28, dy: int = 17) -> str:
    parts = []
    for i, line in enumerate(lines):
        y = y0 + i * dy
        safe = line.replace("&", "&amp;").replace("<", "&lt;")
        parts.append(f'<tspan x="{x}" y="{y}">{safe}</tspan>')
    return "\n".join(parts)


STATS_BLOCK = """
<tspan x="390" y="28">achraf@portfolio</tspan> ———————————————————————————————————————————
<tspan x="390" y="48" class="cc">. </tspan><tspan class="key">Host</tspan>:<tspan class="cc"> .......................... </tspan><tspan class="value">ER-RAHOUTI Achraf</tspan>
<tspan x="390" y="68" class="cc">. </tspan><tspan class="key">Role</tspan>:<tspan class="cc"> .................... </tspan><tspan class="value">Data &amp; AI Engineer · GenAI</tspan>
<tspan x="390" y="88" class="cc">. </tspan><tspan class="key">Location</tspan>:<tspan class="cc"> ................ </tspan><tspan class="value">Morocco 🇲🇦</tspan>
<tspan x="390" y="108" class="cc">. </tspan><tspan class="key">Education</tspan>:<tspan class="cc"> ............... </tspan><tspan class="value">CS Graduate</tspan>
<tspan x="390" y="128" class="cc">. </tspan><tspan class="key">Uptime</tspan>:<tspan class="cc" id="age_data_dots"> ..................... </tspan><tspan class="value" id="age_data">—</tspan>
<tspan x="390" y="148" class="cc">. </tspan>
<tspan x="390" y="168" class="cc">. </tspan><tspan class="key">Focus</tspan>.<tspan class="key">Data</tspan>:<tspan class="cc"> ............. </tspan><tspan class="value">Lakehouse · Streaming · Graphs</tspan>
<tspan x="390" y="188" class="cc">. </tspan><tspan class="key">Focus</tspan>.<tspan class="key">AI</tspan>:<tspan class="cc"> ............... </tspan><tspan class="value">CV · Agents · Auditable GenAI</tspan>
<tspan x="390" y="208" class="cc">. </tspan><tspan class="key">Stack</tspan>:<tspan class="cc"> .................... </tspan><tspan class="value">Python · Kafka · PyTorch · Docker</tspan>
<tspan x="390" y="228" class="cc">. </tspan><tspan class="key">IDE</tspan>:<tspan class="cc"> ....................... </tspan><tspan class="value">VS Code · Cursor · Databricks</tspan>
<tspan x="390" y="258">— Contact —————————————————————————————————————————————</tspan>
<tspan x="390" y="278" class="cc">. </tspan><tspan class="key">LinkedIn</tspan>:<tspan class="cc"> ........................ </tspan><tspan class="value">achraf-errahouti-13b819359</tspan>
<tspan x="390" y="298" class="cc">. </tspan><tspan class="key">GitHub</tspan>:<tspan class="cc"> ............................ </tspan><tspan class="value">achrafS133</tspan>
<tspan x="390" y="318" class="cc">. </tspan><tspan class="key">Instagram</tspan>:<tspan class="cc"> ....................... </tspan><tspan class="value">@0_ash_raf_0</tspan>
<tspan x="390" y="338" class="cc">. </tspan><tspan class="key">Email</tspan>:<tspan class="cc"> ................ </tspan><tspan class="value">achraf.errahouti.dev@gmail.com</tspan>
<tspan x="390" y="368">— GitHub Stats —————————————————————————————————————————</tspan>
<tspan x="390" y="388" class="cc">. </tspan><tspan class="key">Repos</tspan>:<tspan class="cc" id="repo_data_dots"> .... </tspan><tspan class="value" id="repo_data">…</tspan> &#123;<tspan class="key">Contributed</tspan>: <tspan class="value" id="contrib_data">…</tspan>&#125; | <tspan class="key">Stars</tspan>:<tspan class="cc" id="star_data_dots"> .......... </tspan><tspan class="value" id="star_data">…</tspan>
<tspan x="390" y="408" class="cc">. </tspan><tspan class="key">Contributions</tspan>:<tspan class="cc" id="commit_data_dots"> .......... </tspan><tspan class="value" id="commit_data">…</tspan> | <tspan class="key">Followers</tspan>:<tspan class="cc" id="follower_data_dots"> ........ </tspan><tspan class="value" id="follower_data">…</tspan>
<tspan x="390" y="428" class="cc">. </tspan><tspan class="key">Lines of Code</tspan>:<tspan class="cc" id="loc_data_dots">. </tspan><tspan class="value" id="loc_data">—</tspan> ( <tspan class="addColor" id="loc_add">—</tspan><tspan class="addColor">++</tspan>, <tspan id="loc_del_dots"> </tspan><tspan class="delColor" id="loc_del">—</tspan><tspan class="delColor">--</tspan> )
<tspan x="390" y="448" class="cc">. </tspan><tspan class="key">Engine refresh</tspan>:<tspan class="cc"> .......... </tspan><tspan class="value" id="last_updated">pending</tspan>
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
<svg xmlns="http://www.w3.org/2000/svg" font-family="Consolas, 'Courier New', monospace" width="985px" height="{SVG_HEIGHT}px" font-size="15px">
<style>
.key {{fill: {key};}}
.value {{fill: {value};}}
.addColor {{fill: #3fb950;}}
.delColor {{fill: #f85149;}}
.cc {{fill: {cc};}}
text, tspan {{white-space: pre;}}
</style>
<rect width="985px" height="{SVG_HEIGHT}px" fill="{bg}" rx="15"/>
<text x="15" y="28" fill="{ascii_fill}" class="ascii">
{ascii_block}
</text>
<text x="390" y="28" fill="#c9d1d9">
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