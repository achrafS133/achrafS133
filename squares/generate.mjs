#!/usr/bin/env node
/**
 * Generate contribution-square animated SVG cards for achrafS133 profile README.
 * Node 22+. Run: npm run build --prefix squares
 */
import fs from "node:fs/promises";
import path from "node:path";
import { fileURLToPath } from "node:url";
import sharp from "sharp";
import { loadGitHubData } from "./lib/api.mjs";
import { CYCLE, themes } from "./lib/theme.mjs";
import { profile } from "./profile.mjs";

const __dirname = path.dirname(fileURLToPath(import.meta.url));
const ROOT = path.resolve(__dirname, "..");
const OUT = path.join(ROOT, "cards");
const ICON_BASE = "https://raw.githubusercontent.com/walkxcode/dashboard-icons/main/png";
const iconCache = new Map();

const CELL = 10;
const GAP = 2;
const STEP = CELL + GAP;

const FONT = {
  A: ["01110", "10001", "10001", "11111", "10001", "10001", "10001"],
  C: ["01111", "10000", "10000", "10000", "10000", "10000", "01111"],
  H: ["10001", "10001", "10001", "11111", "10001", "10001", "10001"],
  R: ["11110", "10001", "10001", "11110", "10100", "10010", "10001"],
  F: ["11111", "10000", "10000", "11110", "10000", "10000", "10000"],
};

function levelFromCount(n) {
  if (n <= 0) return 0;
  if (n <= 2) return 1;
  if (n <= 6) return 2;
  if (n <= 12) return 3;
  return 4;
}

function esc(s) {
  return String(s).replace(/&/g, "&amp;").replace(/</g, "&lt;").replace(/"/g, "&quot;");
}

function wrapSvg(theme, w, h, inner, title) {
  return `<?xml version="1.0" encoding="UTF-8"?>
<svg xmlns="http://www.w3.org/2000/svg" width="${w}" height="${h}" viewBox="0 0 ${w} ${h}" role="img" aria-label="${esc(title)}">
<style>
  .lbl { font: 600 12px ui-monospace, SFMono-Regular, Menlo, Consolas, monospace; fill: ${theme.muted}; }
  .txt { font: 600 13px ui-monospace, SFMono-Regular, Menlo, Consolas, monospace; fill: ${theme.text}; }
</style>
<rect width="100%" height="100%" rx="12" fill="${theme.bg}"/>
<rect x="1" y="1" width="${w - 2}" height="${h - 2}" rx="11" fill="${theme.card}" stroke="${theme.border}" stroke-width="1"/>
${inner}
</svg>`;
}

/** Pulse whole card: build in, hold, fade for loop rhythm shared by groups */
function groupLoop(id, begin, dur = "0.35s") {
  return `<animate attributeName="opacity" values="0;1;1;0;0" keyTimes="0;0.08;0.72;0.88;1" dur="${CYCLE}" begin="${begin}" repeatCount="indefinite"/>
<animateTransform attributeName="transform" type="translate" values="0 6;0 0;0 0;0 -4;0 6" keyTimes="0;0.08;0.72;0.88;1" dur="${CYCLE}" begin="${begin}" repeatCount="indefinite"/>`;
}

async function stackIconDataUri(slug) {
  if (!slug) return null;
  if (iconCache.has(slug)) return iconCache.get(slug);
  try {
    const res = await fetch(`${ICON_BASE}/${slug}.png`, {
      headers: { "User-Agent": "achraf-squares-readme/1.0" },
    });
    if (!res.ok) return null;
    const b64 = Buffer.from(await res.arrayBuffer()).toString("base64");
    const uri = `data:image/png;base64,${b64}`;
    iconCache.set(slug, uri);
    return uri;
  } catch {
    return null;
  }
}

async function photoGrid() {
  const size = 40;
  try {
    const res = await fetch(profile.avatarUrl, {
      headers: { "User-Agent": "achraf-squares-readme/1.0" },
    });
    const buf = Buffer.from(await res.arrayBuffer());
    const { data, info } = await sharp(buf)
      .resize(size, size, { fit: "cover" })
      .raw()
      .toBuffer({ resolveWithObject: true });
    const levels = [];
    for (let i = 0; i < size * size; i++) {
      const r = data[i * info.channels];
      const g = data[i * info.channels + 1];
      const b = data[i * info.channels + 2];
      const lum = (0.299 * r + 0.587 * g + 0.114 * b) / 255;
      levels.push(Math.min(4, Math.floor(lum * 5)));
    }
    return levels;
  } catch {
    return Array.from({ length: size * size }, (_, i) => (i * 7) % 5);
  }
}

function nameMask() {
  const word = profile.name.toUpperCase();
  const rows = 7;
  const letterW = 5;
  const gap = 1;
  const totalCols = word.length * (letterW + gap) - gap;
  const grid = Array(rows * totalCols).fill(0);
  let colOff = 0;
  for (const ch of word) {
    const glyph = FONT[ch] || FONT.A;
    for (let r = 0; r < rows; r++) {
      for (let c = 0; c < letterW; c++) {
        grid[r * totalCols + colOff + c] = glyph[r][c] === "1" ? 1 : 0;
      }
    }
    colOff += letterW + gap;
  }
  return { grid, cols: totalCols, rows };
}

function buildHeader(theme, photoLevels) {
  const w = 720;
  const h = 200;
  const photoSize = 40;
  let rects = "";
  for (let y = 0; y < photoSize; y++) {
    for (let x = 0; x < photoSize; x++) {
      const lv = photoLevels[y * photoSize + x];
      const delay = (x + y) * 0.015;
      rects += `<rect x="${24 + x * STEP}" y="${28 + y * STEP}" width="${CELL}" height="${CELL}" rx="2" fill="${theme.levels[0]}">
        <animate attributeName="fill" values="${theme.levels.join(";")};${theme.levels[lv]}" keyTimes="0;0.15;1" dur="${CYCLE}" begin="${delay}s" repeatCount="indefinite"/>
      </rect>`;
    }
  }
  const { grid, cols, rows } = nameMask();
  const ox = 24 + photoSize * STEP + 24;
  const oy = 28;
  let ni = 0;
  for (let r = 0; r < rows; r++) {
    for (let c = 0; c < cols; c++) {
      const on = grid[r * cols + c];
      const rand = Math.floor(Math.random() * 4) + 1;
      const delay = 1.2 + ni * 0.04;
      const target = on ? 4 : rand;
      rects += `<rect x="${ox + c * STEP}" y="${oy + r * STEP}" width="${CELL}" height="${CELL}" rx="2" fill="${theme.levels[rand]}">
        <animate attributeName="fill" values="${theme.levels[rand]};${theme.levels[target]};${theme.levels[target]};${theme.levels[rand]}" keyTimes="0;0.25;0.75;1" dur="${CYCLE}" begin="${delay}s" repeatCount="indefinite"/>
      </rect>`;
      ni++;
    }
  }
  const inner = `<g id="hdr">${groupLoop("hdr", "0s")}
<text class="lbl" x="24" y="18">achrafS133 · header</text>
${rects}
<text class="txt" x="${ox}" y="${oy + rows * STEP + 18}">${esc(profile.fullName)}</text>
<text class="lbl" x="${ox}" y="${oy + rows * STEP + 38}">${esc(profile.title)}</text>
<text class="lbl" x="${ox}" y="${oy + rows * STEP + 56}">${esc(profile.location)}</text>
</g>`;
  return wrapSvg(theme, w, h, inner, "Header card");
}

function buildAbout(theme) {
  const w = 720;
  const lines = profile.about;
  const h = 48 + lines.length * 28 + 20;
  let y = 44;
  const commitSvg = lines
    .map((msg, i) => {
      const b = 0.6 + i * 0.9;
      const block = `<text class="txt" x="88" y="${y}" opacity="0">
        <animate attributeName="opacity" values="0;1;1;0;0" keyTimes="0;0.12;0.75;0.9;1" dur="${CYCLE}" begin="${b}s" repeatCount="indefinite"/>
        ${esc(msg)}
      </text>`;
      y += 28;
      return block;
    })
    .join("\n");
  const trunkH = 28 * lines.length;
  const inner = `<g>${groupLoop("ab", "0.2s")}
<text class="lbl" x="24" y="18">git log --oneline</text>
<line x1="48" y1="40" x2="48" y2="${40 + trunkH}" stroke="${theme.border}" stroke-width="3" stroke-linecap="round"
  stroke-dasharray="${trunkH}" stroke-dashoffset="${trunkH}">
  <animate attributeName="stroke-dashoffset" values="${trunkH};0;0;${trunkH}" keyTimes="0;0.2;0.78;1" dur="${CYCLE}" repeatCount="indefinite"/>
</line>
${lines
  .map((_, i) => {
    const cy = 44 + i * 28;
    return `<circle cx="48" cy="${cy - 4}" r="5" fill="${theme.accent}" opacity="0">
      <animate attributeName="opacity" values="0;1;1;0;0" keyTimes="0;0.14;0.75;0.9;1" dur="${CYCLE}" begin="${0.55 + i * 0.85}s" repeatCount="indefinite"/>
    </circle>`;
  })
  .join("")}
${commitSvg}
</g>`;
  return wrapSvg(theme, w, h, inner, "About git log card");
}

async function buildStack(theme) {
  const w = 720;
  const h = 220;
  const items = profile.stack;
  const cols = 8;
  const bw = 78;
  const bh = 78;
  let blocks = "";
  for (let i = 0; i < items.length; i++) {
    const t = items[i];
    const col = i % cols;
    const row = Math.floor(i / cols);
    const x = 16 + col * (bw + 6);
    const y = 36 + row * (bh + 10);
    const iconUri = await stackIconDataUri(t.icon);
    const iconImg = iconUri
      ? `<image href="${iconUri}" x="21" y="14" width="36" height="36" preserveAspectRatio="xMidYMid meet"/>`
      : `<text x="39" y="42" text-anchor="middle" font="700 13px monospace" fill="#fff">${esc(t.label.slice(0, 2))}</text>`;
    blocks += `<g transform="translate(${x},${y})" opacity="0">
      <animate attributeName="opacity" values="0;0;1;1;0;0" keyTimes="0;0.08;0.16;0.76;0.9;1" dur="${CYCLE}" begin="${0.25 + i * 0.12}s" repeatCount="indefinite"/>
      <animateTransform attributeName="transform" type="scale" additive="sum" values="0.55 1;1 1;1 1;0.55 1" keyTimes="0;0.16;0.76;1" dur="${CYCLE}" begin="${0.25 + i * 0.12}s" repeatCount="indefinite"/>
      <rect width="${bw}" height="${bh}" rx="10" fill="${t.color}" opacity="0.95"/>
      ${iconImg}
      <text x="39" y="68" text-anchor="middle" font="600 9px monospace" fill="#fff">${esc(t.label)}</text>
    </g>`;
  }
  return wrapSvg(
    theme,
    w,
    h,
    `<g>${groupLoop("st", "0s")}<text class="lbl" x="20" y="18">stack · data &amp; ai</text>${blocks}</g>`,
    "Stack card",
  );
}

function buildStats(theme, stats) {
  const w = 720;
  const h = 200;
  const metrics = [
    { k: "commits", v: stats.commits, label: "contrib" },
    { k: "prs", v: stats.prs, label: "PRs" },
    { k: "issues", v: stats.issues, label: "issues" },
    { k: "stars", v: stats.stars, label: "stars" },
    { k: "repos", v: stats.repos, label: "repos" },
  ];
  const maxV = Math.max(...metrics.map((m) => m.v), 1);
  let svg = "";
  metrics.forEach((m, i) => {
    const blocks = Math.min(12, Math.max(2, Math.round((m.v / maxV) * 12)));
    const bx = 24 + i * 132;
    for (let b = 0; b < blocks; b++) {
      const by = 160 - b * STEP;
      svg += `<rect x="${bx}" y="${by + 20}" width="${CELL}" height="${CELL}" rx="2" fill="${theme.levels[4]}" opacity="0">
        <animate attributeName="opacity" values="0;1;1;0;0" keyTimes="0;0.15;0.75;0.9;1" dur="${CYCLE}" begin="${0.3 + i * 0.2 + b * 0.08}s" repeatCount="indefinite"/>
        <animate attributeName="y" values="${by + 40};${by}" dur="0.25s" begin="${0.3 + i * 0.2 + b * 0.08}s" repeatCount="indefinite" fill="freeze"/>
      </rect>`;
    }
    svg += `<text class="lbl" x="${bx}" y="182">${esc(m.label)}</text>
      <text class="txt" x="${bx}" y="24">${m.v}</text>`;
  });
  return wrapSvg(
    theme,
    w,
    h,
    `<g>${groupLoop("stats", "0s")}<text class="lbl" x="24" y="18">github stats</text>${svg}</g>`,
    "Stats card",
  );
}

function buildLanguages(theme, languages) {
  const w = 720;
  const h = 120;
  const squares = [];
  let idx = 0;
  for (const lang of languages) {
    for (let p = 0; p < lang.pct; p++) {
      squares.push(lang.color);
    }
  }
  while (squares.length < 100) squares.push(theme.levels[0]);
  squares.length = 100;
  let rects = "";
  for (let i = 0; i < 100; i++) {
    const col = i % 50;
    const row = Math.floor(i / 50);
    const x = 20 + col * (CELL - 1);
    const y = 32 + row * (CELL - 1);
    const c = squares[i];
    rects += `<rect x="${x}" y="${y}" width="8" height="8" rx="1" fill="${theme.levels[0]}">
      <animate attributeName="fill" values="${theme.levels[0]};${c};${c};${theme.levels[0]}" keyTimes="0;0.2;0.75;1" dur="${CYCLE}" begin="${i * 0.025}s" repeatCount="indefinite"/>
    </rect>`;
  }
  const legend = languages
    .map(
      (l, i) =>
        `<text class="lbl" x="20" y="${108}" transform="translate(${i * 110},0)">${esc(l.name)} ${l.pct}%</text>`,
    )
    .join("");
  return wrapSvg(
    theme,
    w,
    h,
    `<g>${groupLoop("lang", "0s")}<text class="lbl" x="20" y="18">languages · 100 squares</text>${rects}${legend}</g>`,
    "Languages card",
  );
}

function longestStreakRange(weeks) {
  const days = weeks.flatMap((w) => w.contributionDays);
  let bestLen = 0;
  let bestEnd = 0;
  let cur = 0;
  for (let i = 0; i < days.length; i++) {
    if ((days[i]?.contributionCount ?? 0) > 0) {
      cur++;
      if (cur >= bestLen) {
        bestLen = cur;
        bestEnd = i;
      }
    } else {
      cur = 0;
    }
  }
  if (!bestLen) bestLen = 14;
  return { start: bestEnd - bestLen + 1, len: bestLen };
}

function buildStreak(theme, weeks) {
  const w = 720;
  const h = 140;
  const { start: streakStart, len: streakLen } = longestStreakRange(weeks);
  let rects = "";
  let di = 0;
  for (let wi = 0; wi < weeks.length && wi < 53; wi++) {
    for (let d = 0; d < 7; d++) {
      const day = weeks[wi].contributionDays[d];
      const lv = levelFromCount(day?.contributionCount ?? 0);
      const x = 20 + wi * (CELL - 2);
      const y = 36 + d * (CELL - 2);
      const highlight = di >= streakStart && di <= streakStart + streakLen - 1 && lv > 0;
      rects += `<rect x="${x}" y="${y}" width="7" height="7" rx="1" fill="${theme.levels[lv]}" opacity="0.35">
        <animate attributeName="opacity" values="0.2;${highlight ? 1 : 0.5};${highlight ? 1 : 0.35};0.2" keyTimes="0;0.25;0.75;1" dur="${CYCLE}" begin="${di * 0.02}s" repeatCount="indefinite"/>
        <animate attributeName="fill" values="${theme.levels[lv]};${highlight ? theme.accent : theme.levels[lv]}" dur="0.2s" begin="${di * 0.02}s" repeatCount="indefinite" fill="freeze"/>
      </rect>`;
      di++;
    }
  }
  return wrapSvg(
    theme,
    w,
    h,
    `<g>${groupLoop("str", "0s")}<text class="lbl" x="20" y="18">contribution streak · longest ${streakLen}d</text>${rects}</g>`,
    "Streak card",
  );
}

function buildProjects(theme) {
  const w = 720;
  const h = 220;
  const cards = profile.projects
    .map((p, i) => {
      const col = i % 2;
      const row = Math.floor(i / 2);
      const x = 20 + col * 340;
      const y = 36 + row * 88;
      return `<a href="${esc(p.repo)}" target="_blank" rel="noopener">
        <g opacity="0">
          <animate attributeName="opacity" values="0;1;1;0;0" keyTimes="0;0.15;0.75;0.9;1" dur="${CYCLE}" begin="${0.5 + i * 0.45}s" repeatCount="indefinite"/>
          <rect x="${x}" y="${y}" width="320" height="72" rx="10" fill="${theme.bg}" stroke="${theme.border}"/>
          ${Array.from({ length: 8 }, (_, k) => `<rect x="${x + 8 + k * 12}" y="${y + 8}" width="8" height="8" rx="1" fill="${theme.levels[3 + (k % 2)]}" opacity="0.9"/>`).join("")}
          <text class="txt" x="${x + 12}" y="${y + 36}">${esc(p.name)}</text>
          <text class="lbl" x="${x + 12}" y="${y + 56}">${esc(p.blurb)}</text>
        </g>
      </a>`;
    })
    .join("");
  return wrapSvg(
    theme,
    w,
    h,
    `<g>${groupLoop("pr", "0s")}<text class="lbl" x="20" y="18">projects</text>${cards}</g>`,
    "Projects card",
  );
}

function buildLinks(theme) {
  const w = 720;
  const h = 100;
  const links = [
    ["GitHub", profile.links.github],
    ["LinkedIn", profile.links.linkedin],
    ["Instagram", profile.links.instagram],
    ["Email", profile.links.email],
  ];
  let btn = "";
  links.forEach(([label, href], i) => {
    const x = 16 + i * 172;
    btn += `<a href="${esc(href)}">
      <g opacity="0">
        <animate attributeName="opacity" values="0;1;1;0;0" keyTimes="0;0.12;0.78;0.92;1" dur="${CYCLE}" begin="${0.3 + i * 0.25}s" repeatCount="indefinite"/>
        <rect x="${x}" y="36" width="156" height="40" rx="8" fill="${theme.bg}" stroke="${theme.link}" stroke-width="2"/>
        ${Array.from({ length: 10 }, (_, k) => `<rect x="${x + 6 + k * 14}" y="42" width="6" height="6" rx="1" fill="${theme.levels[2 + (k % 3)]}"/>`).join("")}
        <text class="txt" x="${x + 78}" y="62" text-anchor="middle">${esc(label)}</text>
      </g>
    </a>`;
  });
  return wrapSvg(
    theme,
    w,
    h,
    `<g>${groupLoop("lnk", "0s")}<text class="lbl" x="20" y="18">links</text>${btn}</g>`,
    "Links card",
  );
}

function buildFooter(theme) {
  const w = 720;
  const h = 100;
  const barW = 400;
  let squares = "";
  for (let i = 0; i < 25; i++) {
    squares += `<rect x="${24 + i * 16}" y="56" width="10" height="10" rx="2" fill="${theme.levels[0]}">
      <animate attributeName="fill" values="${theme.levels[0]};${theme.levels[3]};${theme.levels[4]}" keyTimes="0;0.5;1" dur="2s" begin="${i * 0.06}s" repeatCount="indefinite"/>
    </rect>`;
  }
  const inner = `<g>${groupLoop("ft", "0s")}
<text class="lbl" x="24" y="18">deploy</text>
<text class="txt" x="24" y="40" opacity="0">
  <animate attributeName="opacity" values="0;1;1;0;0" keyTimes="0;0.1;0.55;0.7;1" dur="${CYCLE}" repeatCount="indefinite"/>
  $ git push origin main
</text>
${squares}
<text class="txt" x="24" y="88" fill="${theme.accent}" opacity="0">
  <animate attributeName="opacity" values="0;0;1;1;0;0" keyTimes="0;0.55;0.65;0.8;0.92;1" dur="${CYCLE}" repeatCount="indefinite"/>
  Everything up-to-date
</text>
</g>`;
  return wrapSvg(theme, w, h, inner, "Footer card");
}

function cardPicture(name, alt, height) {
  return `<picture>
  <source media="(prefers-color-scheme: dark)" srcset="cards/dark/${name}.svg">
  <source media="(prefers-color-scheme: light)" srcset="cards/light/${name}.svg">
  <img src="cards/dark/${name}.svg" width="720" height="${height}" alt="${esc(alt)}">
</picture>`;
}

function buildReadme() {
  return `<motionPlaceholder>

<div align="center">

# ${profile.fullName}

**${profile.title}** · ${profile.location}

${esc(profile.bio)}

${cardPicture("links", "Contact links", 100)}

</div>

---

## Header

<div align="center">
${cardPicture("header", "Photo grid and name animation", 200)}
</div>

---

## About

<div align="center">
${cardPicture("about", "Git log about section", 48 + profile.about.length * 28 + 20)}
</div>

---

## Stack

<div align="center">
${cardPicture("stack", "Technology stack blocks", 220)}
</div>

---

## Stats

<div align="center">
${cardPicture("stats", "GitHub statistics towers", 200)}
</div>

---

## Languages

<div align="center">
${cardPicture("languages", "Language distribution squares", 120)}
</div>

---

## Streak

<div align="center">
${cardPicture("streak", "Contribution streak heatmap", 140)}
</div>

---

## Projects

<div align="center">
${cardPicture("projects", "Featured repositories", 220)}
</div>

---

## Footer

<div align="center">
${cardPicture("footer", "Git push deploy animation", 100)}
</div>

---

<sub>Cards are animated SVG (SMIL). Stats refresh when <code>squares/generate.mjs</code> runs in CI with <code>GITHUB_TOKEN</code>.</sub>
`;
}

async function main() {
  const writeReadme = process.argv.includes("--write-readme");
  const photoLevels = await photoGrid();
  const gh = await loadGitHubData(profile.login);

  const builders = {
    header: (t) => buildHeader(t, photoLevels),
    about: buildAbout,
    stack: (t) => buildStack(t),
    stats: (t) => buildStats(t, gh.stats),
    languages: (t) => buildLanguages(t, gh.languages),
    streak: (t) => buildStreak(t, gh.weeks),
    projects: buildProjects,
    links: buildLinks,
    footer: buildFooter,
  };

  for (const mode of ["dark", "light"]) {
    const theme = themes[mode];
    const dir = path.join(OUT, mode);
    await fs.mkdir(dir, { recursive: true });
    for (const [name, fn] of Object.entries(builders)) {
      const svg = await fn(theme);
      await fs.writeFile(path.join(dir, `${name}.svg`), svg, "utf8");
      console.log(`wrote cards/${mode}/${name}.svg`);
    }
  }

  if (writeReadme) {
    const md = buildReadme().replace("<motionPlaceholder>\n\n", "");
    await fs.writeFile(path.join(ROOT, "README.md"), md, "utf8");
    console.log("wrote README.md");
  }

  console.log("Stats used:", gh.stats);
}

main().catch((e) => {
  console.error(e);
  process.exit(1);
});