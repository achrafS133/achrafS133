#!/usr/bin/env node
/**
 * Animated contribution-square profile header (dark + light SVG).
 * Node 22+. npm run build:header --prefix squares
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
const AVATAR = "https://avatars.githubusercontent.com/u/150291453?v=4";
const CYCLE = "14s";
const NAME = "ACHRAF";

const PROFILE = {
  title: "Data & AI Engineer · Applied ML · GenAI Systems",
  location: "Morocco",
  login: "achrafS133",
};

/** Warm red contribution palette (reference-style). */
const themes = {
  dark: {
    bg: "#140f0e",
    card: "#1c1514",
    border: "#3a2c2a",
    text: "#f3ebe9",
    muted: "#a89490",
    accent: "#ff6b6b",
    levels: ["#2a1f1e", "#5c242c", "#8b3040", "#c94555", "#ff6b6b"],
  },
  light: {
    bg: "#f7f2ed",
    card: "#fffaf7",
    border: "#e6dbd4",
    text: "#2a1e1c",
    muted: "#6f5e59",
    accent: "#c94555",
    levels: ["#efe6e1", "#e8b8bc", "#d97a86", "#c94555", "#9e2f3d"],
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
const PHOTO_CELL = 9;
const PHOTO_GAP = 2;
const PHOTO_STEP = PHOTO_CELL + PHOTO_GAP;

const NAME_CELL = 12;
const NAME_GAP = 2;
const NAME_STEP = NAME_CELL + NAME_GAP;

function esc(s) {
  return String(s).replace(/&/g, "&amp;").replace(/</g, "&lt;").replace(/"/g, "&quot;");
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
    const res = await fetch(AVATAR, { headers: { "User-Agent": "achraf-header/1.0" } });
    if (!res.ok) throw new Error(`Avatar fetch ${res.status}`);
    return Buffer.from(await res.arrayBuffer());
  }
}

async function avatarLevels() {
  const buf = await photoBuffer();
  const { data, info } = await sharp(buf)
    .resize(PHOTO_CELLS, PHOTO_CELLS, { fit: "cover" })
    .raw()
    .toBuffer({ resolveWithObject: true });
  const levels = [];
  for (let i = 0; i < PHOTO_CELLS * PHOTO_CELLS; i++) {
    const r = data[i * info.channels];
    const g = data[i * info.channels + 1];
    const b = data[i * info.channels + 2];
    const lum = (0.299 * r + 0.587 * g + 0.114 * b) / 255;
    levels.push(Math.min(4, Math.floor(lum * 4.8)));
  }
  return levels;
}

function buildSvg(theme, photoLevels) {
  const w = 820;
  const h = 240;
  const photoW = PHOTO_CELLS * PHOTO_STEP - PHOTO_GAP;
  const px = 28;
  const py = 36;

  let photoRects = "";
  for (let y = 0; y < PHOTO_CELLS; y++) {
    for (let x = 0; x < PHOTO_CELLS; x++) {
      const lv = photoLevels[y * PHOTO_CELLS + x];
      const t = (x + y) * 0.012;
      const r0 = theme.levels[Math.floor(Math.random() * 4) + 1];
      photoRects += `<rect x="${px + x * PHOTO_STEP}" y="${py + y * PHOTO_STEP}" width="${PHOTO_CELL}" height="${PHOTO_CELL}" rx="2" fill="${theme.levels[0]}">
        <animate attributeName="fill" values="${theme.levels[0]};${r0};${theme.levels[lv]};${theme.levels[lv]};${r0};${theme.levels[0]}" keyTimes="0;0.1;0.32;0.75;0.9;1" dur="${CYCLE}" begin="${t}s" repeatCount="indefinite"/>
      </rect>`;
    }
  }

  const { grid, cols, rows } = nameGrid();
  const nx = px + photoW + 36;
  const ny = py + 8;
  let nameRects = "";
  let idx = 0;
  for (let r = 0; r < rows; r++) {
    for (let c = 0; c < cols; c++) {
      const on = grid[r * cols + c];
      const x = nx + c * NAME_STEP;
      const y = ny + r * NAME_STEP;
      const rand = Math.floor(Math.random() * 3) + 1;
      const delay = 0.5 + idx * 0.05;
      const target = on ? 4 : rand;
      const dim = on ? 1 : 0.45;
      nameRects += `<rect x="${x}" y="${y}" width="${NAME_CELL}" height="${NAME_CELL}" rx="2.5" fill="${theme.levels[rand]}" opacity="${dim}">
        <animate attributeName="fill" values="${theme.levels[rand]};${theme.levels[target]};${theme.levels[target]};${theme.levels[rand]}" keyTimes="0;0.24;0.76;1" dur="${CYCLE}" begin="${delay}s" repeatCount="indefinite"/>
        <animate attributeName="opacity" values="0.25;${dim};${dim};0.25" keyTimes="0;0.24;0.76;1" dur="${CYCLE}" begin="${delay}s" repeatCount="indefinite"/>
      </rect>`;
      idx++;
    }
  }

  const tagY = ny + rows * NAME_STEP + 28;
  const inner = `
<rect width="100%" height="100%" rx="16" fill="${theme.bg}"/>
<rect x="1.5" y="1.5" width="${w - 3}" height="${h - 3}" rx="14.5" fill="${theme.card}" stroke="${theme.border}" stroke-width="1.5"/>
<text font-family="ui-monospace,Consolas,monospace" font-size="11" font-weight="600" fill="${theme.muted}" x="28" y="22">■ ${esc(PROFILE.login)} · header</text>
<g opacity="0.92">
  ${photoRects}
</g>
<g>
  ${nameRects}
</g>
<text font-family="ui-monospace,Consolas,monospace" font-size="13" font-weight="600" fill="${theme.text}" x="${nx}" y="${tagY}">${esc(PROFILE.title)}</text>
<text font-family="ui-monospace,Consolas,monospace" font-size="12" fill="${theme.muted}" x="${nx}" y="${tagY + 22}">📍 ${esc(PROFILE.location)}</text>`;

  return `<?xml version="1.0" encoding="UTF-8"?>
<svg xmlns="http://www.w3.org/2000/svg" width="${w}" height="${h}" viewBox="0 0 ${w} ${h}" role="img" aria-label="Achraf contribution grid header">
${inner}
</svg>`;
}

async function main() {
  const photoLevels = await avatarLevels();
  await fs.writeFile(OUT_DARK, buildSvg(themes.dark, photoLevels), "utf8");
  await fs.writeFile(OUT_LIGHT, buildSvg(themes.light, photoLevels), "utf8");
  console.log("Wrote", OUT_DARK, OUT_LIGHT);
}

main().catch((e) => {
  console.error(e);
  process.exit(1);
});