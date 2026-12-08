"""Build neofetch-style dark_mode.svg / light_mode.svg (AI stack art + live stats)."""
from __future__ import annotations

from pathlib import Path

try:
    from PIL import Image, ImageEnhance, ImageFilter, ImageOps
except ImportError:
    Image = None  # type: ignore[misc, assignment]
    ImageEnhance = ImageFilter = ImageOps = None  # type: ignore[misc, assignment]

ROOT = Path(__file__).parent
PORTRAIT = ROOT / "assets" / "portrait.png"
# Dark blocks on GitHub's dark panel — light skin reads as denser glyphs.
CHARS = " .'`^\",:;Il!i><~+_-?][}{1)(|/tfjrxnuvczXYUJCLQ0OZmwqpdbkhao*#MW&8%B@$"
ASCII_COLS = 32
ASCII_ROWS = 28
ASCII_X, ASCII_Y = 28, 36
ASCII_DY = 15
ENGINE_ART = ROOT / "assets" / "ai-stack-engine.jpg"
GITHUB_RAW = (
    "https://raw.githubusercontent.com/achrafS133/achrafS133/main/assets/ai-stack-engine.jpg"
)
PANEL_W, PANEL_H = 348, 528
PANEL_X, PANEL_Y = 20, 26
SVG_HEIGHT = 580


def _portrait_source() -> "Image.Image | None":
    if Image is None:
        return None
    for path in (PORTRAIT, ROOT / "assets" / "profile.jpg"):
        if path.exists():
            return Image.open(path).convert("RGB")
    return None


def _prepare_gray(img: "Image.Image", width: int) -> "Image.Image":
    w, h = img.size
    left, top = int(w * 0.14), int(h * 0.06)
    right, bottom = int(w * 0.86), int(h * 0.78)
    img = img.crop((left, top, right, bottom))
    gray = img.convert("L")
    gray = ImageOps.autocontrast(gray, cutoff=2)
    gray = ImageEnhance.Contrast(gray).enhance(1.65)
    gray = ImageEnhance.Brightness(gray).enhance(1.05)
    gray = gray.filter(ImageFilter.UnsharpMask(radius=1.2, percent=90, threshold=3))
    target_h = max(int(gray.height * (width / gray.width) * 0.52), 14)
    return gray.resize((width, target_h), Image.Resampling.LANCZOS)


def _bg_cutoff(gray: "Image.Image") -> int:
    w, h = gray.size
    samples = [
        gray.getpixel((0, 0)),
        gray.getpixel((w - 1, 0)),
        gray.getpixel((0, h - 1)),
        gray.getpixel((w - 1, h - 1)),
        gray.getpixel((w // 2, 0)),
    ]
    return min(72, int(sum(samples) / len(samples)) + 22)


def portrait_ascii(width: int = ASCII_COLS, max_lines: int = ASCII_ROWS) -> list[str]:
    src = _portrait_source()
    if src is None:
        return [
            "      achrafS133 · engine      ",
            "    data · ml · platforms     ",
        ]
    gray = _prepare_gray(src, width)
    cutoff = _bg_cutoff(gray)
    last = len(CHARS) - 1
    lines: list[str] = []
    for y in range(gray.height):
        row: list[str] = []
        for x in range(width):
            p = gray.getpixel((x, y))
            if p <= cutoff:
                row.append(" ")
                continue
            idx = (p - cutoff) * last // max(1, 255 - cutoff)
            row.append(CHARS[min(last, idx)])
        lines.append("".join(row).rstrip())
    while lines and not lines[-1].strip():
        lines.pop()
    while lines and not lines[0].strip():
        lines.pop(0)
    return lines[:max_lines]


def ascii_tspans(lines: list[str], x: int = ASCII_X, y0: int = ASCII_Y, dy: int = ASCII_DY) -> str:
    parts = []
    for i, line in enumerate(lines):
        y = y0 + i * dy
        safe = line.replace("&", "&amp;").replace("<", "&lt;")
        parts.append(f'<tspan x="{x}" y="{y}">{safe}</tspan>')
    return "\n".join(parts)


STATS_BLOCK = """
<tspan x="390" y="28" class="value">achraf@portfolio</tspan><tspan class="cc"> ~ $ </tspan><tspan class="key">neofetch</tspan><tspan class="cc"> —————————————————————————————</tspan>
<tspan x="390" y="48" class="cc">. </tspan><tspan class="key">Host</tspan>:<tspan class="cc"> .......................... </tspan><tspan class="value">ER-RAHOUTI Achraf</tspan>
<tspan x="390" y="68" class="cc">. </tspan><tspan class="key">Role</tspan>:<tspan class="cc"> .................... </tspan><tspan class="value">Data &amp; AI Engineer · GenAI</tspan>
<tspan x="390" y="88" class="cc">. </tspan><tspan class="key">Location</tspan>:<tspan class="cc"> ................ </tspan><tspan class="value">Morocco</tspan>
<tspan x="390" y="108" class="cc">. </tspan><tspan class="key">Education</tspan>:<tspan class="cc"> ............... </tspan><tspan class="value">CS Graduate</tspan>
<tspan x="390" y="128" class="cc">. </tspan><tspan class="key">Uptime</tspan>:<tspan class="cc" id="age_data_dots"> ..................... </tspan><tspan class="value" id="age_data">—</tspan>
<tspan x="390" y="148" class="cc">. </tspan>
<tspan x="390" y="168" class="cc">. </tspan><tspan class="key">Focus</tspan>.<tspan class="key">Data</tspan>:<tspan class="cc"> ............. </tspan><tspan class="value">Lakehouse · Streaming · Graphs</tspan>
<tspan x="390" y="188" class="cc">. </tspan><tspan class="key">Focus</tspan>.<tspan class="key">AI</tspan>:<tspan class="cc"> ............... </tspan><tspan class="value">Agents · RAG · Auditable GenAI</tspan>
<tspan x="390" y="208" class="cc">. </tspan><tspan class="key">Stack</tspan>:<tspan class="cc"> .................... </tspan><tspan class="value">Python · Kafka · PyTorch · Docker</tspan>
<tspan x="390" y="228" class="cc">. </tspan><tspan class="key">IDE</tspan>:<tspan class="cc"> ....................... </tspan><tspan class="value">VS Code · Cursor · Databricks</tspan>
<tspan x="390" y="258" class="accent">— AI STACK ————————————————————————————————————————————</tspan>
<tspan x="390" y="278" class="cc">. </tspan><tspan class="value">LangGraph</tspan><tspan class="cc"> · </tspan><tspan class="value">Neo4j</tspan><tspan class="cc"> · </tspan><tspan class="value">Qdrant</tspan><tspan class="cc"> · </tspan><tspan class="value">Ollama</tspan>
<tspan x="390" y="298" class="cc">. </tspan><tspan class="value">Fabric</tspan><tspan class="cc"> · </tspan><tspan class="value">Airflow</tspan><tspan class="cc"> · </tspan><tspan class="value">FastAPI</tspan><tspan class="cc"> · </tspan><tspan class="value">MLflow</tspan>
<tspan x="390" y="328" class="accent">— GITHUB STATS ———————————————————————————————————————</tspan>
<tspan x="390" y="348" class="cc">. </tspan><tspan class="key">Repos</tspan>:<tspan class="cc" id="repo_data_dots"> .... </tspan><tspan class="value" id="repo_data">…</tspan> &#123;<tspan class="key">Contributed</tspan>: <tspan class="value" id="contrib_data">…</tspan>&#125; | <tspan class="key">Stars</tspan>:<tspan class="cc" id="star_data_dots"> .......... </tspan><tspan class="value" id="star_data">…</tspan>
<tspan x="390" y="368" class="cc">. </tspan><tspan class="key">Contributions</tspan>:<tspan class="cc" id="commit_data_dots"> .......... </tspan><tspan class="value" id="commit_data">…</tspan> | <tspan class="key">Followers</tspan>:<tspan class="cc" id="follower_data_dots"> ........ </tspan><tspan class="value" id="follower_data">…</tspan>
<tspan x="390" y="388" class="cc">. </tspan><tspan class="key">Lines of Code</tspan>:<tspan class="cc" id="loc_data_dots">. </tspan><tspan class="value" id="loc_data">—</tspan> ( <tspan class="addColor" id="loc_add">—</tspan><tspan class="addColor">++</tspan>, <tspan id="loc_del_dots"> </tspan><tspan class="delColor" id="loc_del">—</tspan><tspan class="delColor">--</tspan> )
<tspan x="390" y="408" class="cc">. </tspan><tspan class="key">Last sync</tspan>:<tspan class="cc"> ................ </tspan><tspan class="value" id="last_updated">pending</tspan>
"""


def svg(theme: str) -> str:
    if theme == "dark":
        bg = "#161b22"
        panel_stroke, panel_fill = "#30363d", "#0d1117"
        key, value = "#ffa657", "#a5d6ff"
        cc = "#616e7f"
        accent_fill = "#22d3ee"
        glow = "#a371f7"
    else:
        bg = "#ffffff"
        panel_stroke, panel_fill = "#d0d7de", "#f6f8fa"
        key, value = "#953800", "#0550ae"
        cc = "#8c959f"
        accent_fill = "#0969da"
        glow = "#8250df"

    art_href = GITHUB_RAW if ENGINE_ART.exists() else "assets/portrait.png"
    accent = accent_fill

    return f"""<?xml version='1.0' encoding='UTF-8'?>
<svg xmlns="http://www.w3.org/2000/svg" xmlns:xlink="http://www.w3.org/1999/xlink" font-family="Consolas, 'Courier New', monospace" width="985px" height="{SVG_HEIGHT}px" font-size="15px">
<style>
.key {{fill: {key};}}
.value {{fill: {value};}}
.accent {{fill: {accent_fill};}}
.addColor {{fill: #3fb950;}}
.delColor {{fill: #f85149;}}
.cc {{fill: {cc};}}
text, tspan {{white-space: pre;}}
</style>
<defs>
<clipPath id="engine_art_clip">
<rect x="{PANEL_X}" y="{PANEL_Y}" width="{PANEL_W}" height="{PANEL_H}" rx="14"/>
</clipPath>
</defs>
<rect width="985px" height="{SVG_HEIGHT}px" fill="{bg}" rx="15"/>
<rect x="{PANEL_X}" y="{PANEL_Y}" width="{PANEL_W}" height="{PANEL_H}" rx="14" fill="{panel_fill}"/>
<image href="{art_href}" xlink:href="{art_href}" x="{PANEL_X}" y="{PANEL_Y}" width="{PANEL_W}" height="{PANEL_H}" preserveAspectRatio="xMidYMid slice" clip-path="url(#engine_art_clip)"/>
<rect x="{PANEL_X}" y="{PANEL_Y}" width="{PANEL_W}" height="{PANEL_H}" rx="14" fill="none" stroke="{glow}" stroke-width="2.5" opacity="0.35"/>
<rect x="{PANEL_X}" y="{PANEL_Y}" width="{PANEL_W}" height="{PANEL_H}" rx="14" fill="none" stroke="{accent}" stroke-width="1.75" opacity="0.9"/>
<rect x="{PANEL_X}" y="{PANEL_Y}" width="{PANEL_W}" height="{PANEL_H}" rx="14" fill="none" stroke="{panel_stroke}" stroke-width="1"/>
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