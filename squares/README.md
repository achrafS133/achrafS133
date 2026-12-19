# Contribution-square profile cards

Animated SVG cards for the GitHub profile README (no JavaScript — SMIL only).

## Requirements

- Node.js **22+**
- `assets/portrait.jpg` for the 40×40 header grid

## Commands

```bash
npm ci
npm run build          # regenerate cards/dark/*.svg + cards/light/*.svg
npm run build:readme   # also rewrite ../README.md
```

Set `GITHUB_TOKEN` or `ACCESS_TOKEN` when building to refresh stats, languages, and contribution calendar.

Edit copy in `profile.mjs`, then rebuild.