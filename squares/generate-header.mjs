#!/usr/bin/env node
/**
 * Neev-style contribution-square profile header (achraf_github.jpg mosaic).
 * npm run build:header --prefix squares
 */
import fs from "node:fs/promises";
import path from "node:path";
import { fileURLToPath } from "node:url";
import sharp from "sharp";

const __dirname = path.dirname(fileURLToPath(import.meta.url));
const ROOT = path.resolve(__dirname, "..");
const OUT_DARK = path.join(ROOT, "assets", "header-hero-dark.svg");
const OUT_LIGHT = path.join(ROOT, "assets", "header-hero-light.svg");
const PHOTO_LOCAL = path.join(ROOT, "assets", "achraf_github.jpg");
const AVATAR_URL = "https://avatars.githubusercontent.com/u/150291453?v=4";

const CYCLE = "16s";
const NAME = "ACHRAF";

const PROFILE = {
  title: "Data & AI Engineer · Applied ML · GenAI Systems",
  location: "Morocco",
  login: "achrafS133",
};

const themes = {
  dark: {
    bg: "#120d0c",
    card: "#1a1312",
    border: "#382826",
    text: "#f4ecea",
    muted: "#a89490",
    accent: "#ff7070",
    levels: ["#261c1b", "#552329", "#883140", "#c94858", "#ff6b6b"],
  },
  light: {
    bg: "#faf5f0",
    card: "#fffbf8",
    border: "#e7dbd3",
    text: "#291e1c",
    muted: "#6f5e59",
    accent: "#c94858",
    levels: ["#efe6e0", "#e8b4ba", "#da7c88", "#c94858", "#a53040"],
  },
};

const FONT = {
  A: ["01110", "10001", "10001", "11111", "10001", "10001", "10001"],
  C: ["01111", "10000", "10000", "10000", "10000", "10000", "01111"],
  H: ["10001", "10001", "10001", "11111", "10001", "10001", "10001"],
  R: ["11110", "10001", "10001", "11110", "10100", "10010", "10001"],
  F: ["11111", "10000", "10000", "11110", "10000", "10000", "10000"],
};

const PHOTO_CELLS = 40;
const PHOTO_CELL = 10;
const PHOTO_GAP = 2;
const PHOTO_STEP = PHOTO_CELL + PHOTO_GAP;

const NAME_CELL = 14;
const NAME_GAP = 2;
const NAME_STEP = NAME_CELL + NAME_GAP;

function esc(s) {
  return String(s).replace(/&/g, "&amp;").replace(/</g, "&lt;").replace(/"/g, "&quot;");
}

function seeded(i) {
  const x = Math.sin(i * 127.1 + 311.7) * 43758.5453123;
  return x - Math.floor(x);
}

function nameGrid() {
  const letterW = 5;
  const gap = 1;
  const rows = 7;
  const totalCols = NAME.length * (letterW + gap) - gap;
  const grid = Array(rows * totalCols).fill(0);
  let colOff = 0;
  for (const ch of NAME) {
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

async function photoBuffer() {
  try {
    return await fs.readFile(PHOTO_LOCAL);
  } catch {
    const res = await fetch(AVATAR_URL, { headers: { "User-Agent": "achraf-header/1.0" } });
    if (!res.ok) throw new Error(`Avatar ${res.status}`);
    return Buffer.from(await res.arrayBuffer());
  }
}

async function photoLevels() {
  const buf = await photoBuffer();
  const { data, info } = await sharp(buf)
    .resize(PHOTO_CELLS, PHOTO_CELLS, { fit: "cover", position: "attention" })
    .normalize()
    .linear(1.35, -0.12)
    .modulate({ saturation: 1.12 })
    .raw()
    .toBuffer({ resolveWithObject: true });
  const levels = [];
  for (let i = 0; i < PHOTO_CELLS * PHOTO_CELLS; i++) {
    const r = data[i * info.channels];
    const g = data[i * info.channels + 1];
    const b = data[i * info.channels + 2];
    const lum = (0.299 * r + 0.587 * g + 0.114 * b) / 255;
    let lv = Math.round(lum * 4.6 + 0.35);
    if (lum > 0.06 && lv < 1) lv = 1;
    levels.push(Math.min(4, Math.max(0, lv)));
  }
  return levels;
}

function buildSvg(theme, photoLevels) {
  const w = 860;
  const h = 252;
  const photoW = PHOTO_CELLS * PHOTO_STEP - PHOTO_GAP;
  const px = 32;
  const py = 40;

  let photoRects = "";
  let pi = 0;
  for (let y = 0; y < PHOTO_CELLS; y++) {
    for (let x = 0; x < PHOTO_CELLS; x++) {
      const lv = photoLevels[y * PHOTO_CELLS + x];
      const target = theme.levels[lv];
      const mid = theme.levels[Math.min(4, lv + 1)];
      const begin = (x + y) * 0.009;
      photoRects += `<rect x="${px + x * PHOTO_STEP}" y="${py + y * PHOTO_STEP}" width="${PHOTO_CELL}" height="${PHOTO_CELL}" rx="2" fill="${target}">
        <animate attributeName="fill" values="${theme.levels[0]};${mid};${target};${target};${target};${mid}" keyTimes="0;0.12;0.28;0.88;0.96;1" dur="${CYCLE}" begin="${begin}s" repeatCount="indefinite"/>
        <animate attributeName="opacity" values="0.55;1;1;1;0.9" keyTimes="0;0.2;0.35;0.9;1" dur="${CYCLE}" begin="${begin}s" repeatCount="indefinite"/>
      </rect>`;
      pi++;
    }
  }

  const { grid, cols, rows } = nameGrid();
  const nx = px + photoW + 40;
  const ny = py + 4;

  const onOrder = [];
  for (let r = 0; r < rows; r++) {
    for (let c = 0; c < cols; c++) {
      if (grid[r * cols + c]) onOrder.push(r * cols + c);
    }
  }
  const onRank = new Map(onOrder.map((i, n) => [i, n]));

  let nameRects = "";
  let idx = 0;
  for (let r = 0; r < rows; r++) {
    for (let c = 0; c < cols; c++) {
      const on = grid[r * cols + c];
      const x = nx + c * NAME_STEP;
      const y = ny + r * NAME_STEP;
      const bg = theme.levels[1 + Math.floor(seeded(1000 + idx) * 2)];
      const sparkle = theme.levels[2 + Math.floor(seeded(2000 + idx) * 2)];

      if (on) {
        const rank = onRank.get(idx) ?? 0;
        const begin = 0.42 + rank * 0.045;
        nameRects += `<rect x="${x}" y="${y}" width="${NAME_CELL}" height="${NAME_CELL}" rx="3" fill="${bg}">
          <animate attributeName="fill" values="${bg};${sparkle};${theme.levels[4]};${theme.levels[4]};${bg}" keyTimes="0;0.2;0.38;0.8;0.96" dur="${CYCLE}" begin="${begin}s" repeatCount="indefinite"/>
          <animate attributeName="opacity" values="0.3;0.8;1;1;0.35" keyTimes="0;0.25;0.4;0.8;0.96" dur="${CYCLE}" begin="${begin}s" repeatCount="indefinite"/>
        </rect>`;
      } else {
        nameRects += `<rect x="${x}" y="${y}" width="${NAME_CELL}" height="${NAME_CELL}" rx="3" fill="${theme.levels[0]}" opacity="0.55">
          <animate attributeName="fill" values="${theme.levels[0]};${bg};${bg};${theme.levels[0]}" keyTimes="0;0.2;0.78;0.96" dur="${CYCLE}" begin="${0.1 + seeded(idx) * 0.3}s" repeatCount="indefinite"/>
        </rect>`;
      }
      idx++;
    }
  }

  const tagY = ny + rows * NAME_STEP + 32;
  return `<?xml version="1.0" encoding="UTF-8"?>
<svg xmlns="http://www.w3.org/2000/svg" width="${w}" height="${h}" viewBox="0 0 ${w} ${h}" role="img" aria-label="ACHRAF contribution grid header">
<rect width="100%" height="100%" rx="16" fill="${theme.bg}"/>
<rect x="1.5" y="1.5" width="${w - 3}" height="${h - 3}" rx="14.5" fill="${theme.card}" stroke="${theme.border}" stroke-width="1.5"/>
<text font-family="ui-monospace,Consolas,monospace" font-size="11" font-weight="600" fill="${theme.accent}" x="32" y="24">■</text>
<text font-family="ui-monospace,Consolas,monospace" font-size="11" font-weight="600" fill="${theme.muted}" x="46" y="24">${esc(PROFILE.login)} · header</text>
<g>${photoRects}</g>
<g>${nameRects}</g>
<text font-family="ui-monospace,Consolas,monospace" font-size="13" font-weight="600" fill="${theme.text}" x="${nx}" y="${tagY}">${esc(PROFILE.title)}</text>
<text font-family="ui-monospace,Consolas,monospace" font-size="12" fill="${theme.muted}" x="${nx}" y="${tagY + 22}"><tspan fill="${theme.accent}">■</tspan> ${esc(PROFILE.location)}</text>
</svg>`;
}

async function main() {
  const levels = await photoLevels();
  await fs.writeFile(OUT_DARK, buildSvg(themes.dark, levels), "utf8");
  await fs.writeFile(OUT_LIGHT, buildSvg(themes.light, levels), "utf8");
  console.log("Wrote", OUT_DARK, OUT_LIGHT);
}

main().catch((e) => {
  console.error(e);
  process.exit(1);
});