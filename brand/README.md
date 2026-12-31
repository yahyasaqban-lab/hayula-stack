# Hayula AI Lab Brand Kit

**Matter takes form.** · **المادة تأخذ شكلها**  
*Sovereign, local-first AI* · *ذكاء اصطناعي محلي وسيادي*

This directory contains the complete, programmatically verified brand kit generated directly from the **Hayula AI Lab Brand Book** — block by block, with zero hand-traced approximations.

## Contents

| Path | Description |
| :--- | :--- |
| `maps/` | Exact plain-text block maps for the 12×12 emblem, 3 patterns, all 4 Tabooq (`طابوق`) forms, badger states (`blink`, `thinking`, `done`), and the 4-frame walk cycle |
| `tokens/` | Official CSS custom properties (`hayula-tokens.css`) and JSON specification (`hayula-tokens.json`) |
| `svg/` | Crisp (`shape-rendering="crispEdges"`) vector SVGs for the emblem, primary logos (light & dark), patterns, four-part bar, and all Tabooq forms/states |
| `png/` | Whole-number scaled PNGs, favicons (`32`, `180`, `512`), and 4-frame CSS sprite sheets (`tabooq-walk-sheet-dark.png`, `tabooq-walk-sheet-light.png`) |
| `gif/` | Exact-palette, non-dithered animated GIFs: walk (4×180 ms), shapeshift (1.8 s hold + 8×90 ms), and blink (180 ms every 2.5 s) |
| `banners/` | All nine platform banners at exact Brand Book pixel measurements (`x-header`, `linkedin-profile`, `linkedin-company`, `youtube-channel`, `github-social-preview`, `website-link-preview`, `square-post`, `arabic-portrait-post`, `story`) |
| `blocks.py` | Minimal map-to-PNG renderer from Brand Book page 17 |
| `generate_kit.py` | Full deterministic kit builder and block/hex verifier |

## Palette

Two neutrals carry the page (~85%). Three heat colors add the energy (~15%). **Never add blue, purple, or cyan.**

| Name | Hex | CSS Variable | Role |
| :--- | :--- | :--- | :--- |
| Deep Charcoal | `#111827` | `--hayula-charcoal` | Text, dark surfaces, emblem outline |
| Warm Cream | `#FAF8F4` | `--hayula-cream` | Light surfaces, text on dark |
| Fiery Red | `#EF4444` | `--hayula-red` | Left side of the H |
| Vibrant Orange | `#F97316` | `--hayula-orange` | Center of the H, highlights |
| Golden Amber | `#FACC15` | `--hayula-amber` | Right side of the H, focus states |
| Mid Amber | `#F59E0B` | `--hayula-mid-amber` | Patterns, block streams, and four-part bar only |

## Typography

- **English:** `Roboto` (Bold 700, Regular 400)
- **Arabic:** `Noto Kufi Arabic` (Bold 700, Regular 400), `dir="rtl"`, **0 letter-spacing always**, 88% of English headline size
- **Code / Terminal:** `Roboto Mono` (Regular 400)

## Regenerate & Verify

```bash
python3 brand/generate_kit.py
python3 brand/blocks.py brand/maps/tabooq-badger.txt 40 badger.png
pytest tests/test_brand_kit.py
```
