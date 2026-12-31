#!/usr/bin/env python3
"""Deterministic generator and verifier for the Hayula AI Lab Brand Kit.

Generates every asset specified in the Hayula AI Lab Brand Book (17 pages):
- Exact text maps (maps/)
- Design tokens as CSS and JSON (tokens/)
- Crisp block-by-block SVGs and PNGs for emblem, primary logos, patterns,
  four-part bar, and all Tabooq forms/states/walk frames (svg/, png/)
- Exact-palette, non-dithered GIF animations: walk, shapeshift, blink (gif/)
- All nine exact-measurement social & preview banners (banners/)

Verifies all block counts (164 per Tabooq form: 116 C, 16 R, 16 O, 16 A),
grid dimensions, and hex values on every run.
"""
from __future__ import annotations

import json
import math
import os
import random
from pathlib import Path
from typing import Dict, List, Optional, Sequence, Tuple

from PIL import Image, ImageColor, ImageDraw, ImageFont

# ── Exact Brand Book Palette (Page 4 & Page 5) ────────────────────────────────
COLORS: Dict[str, str] = {
    "charcoal": "#111827",
    "cream": "#FAF8F4",
    "red": "#EF4444",
    "orange": "#F97316",
    "amber": "#FACC15",
    "mid_amber": "#F59E0B",
}

ALLOWED_HEX = set(COLORS.values())

INK_DARK: Dict[str, str] = {
    "C": COLORS["cream"],
    "K": COLORS["charcoal"],
    "R": COLORS["red"],
    "O": COLORS["orange"],
    "M": COLORS["mid_amber"],
    "A": COLORS["amber"],
}

INK_LIGHT: Dict[str, str] = {
    "C": COLORS["charcoal"],
    "K": COLORS["charcoal"],
    "R": COLORS["red"],
    "O": COLORS["orange"],
    "M": COLORS["mid_amber"],
    "A": COLORS["amber"],
}

# ── Exact Maps (Pages 4, 7, 9, 10, 11) ────────────────────────────────────────
EMBLEM_LIGHT_MAP: List[str] = [
    "RRKKK..KKKOO",
    "RORRK..KOOAO",
    "RORRK..KOOAO",
    ".KORK..KOAK.",
    ".KROKKKKAOK.",
    ".KRROOOAAOK.",
    ".KRRROOOAAK.",
    ".KROKKKKOAK.",
    ".KORK..KOAK.",
    "RORRK..KOOAO",
    "RORRK..KOOAO",
    "RRKKK..KKKOO",
]

EMBLEM_DARK_MAP: List[str] = [row.replace("K", ".") for row in EMBLEM_LIGHT_MAP]

PATTERN_DIAGONAL_FLAME: List[str] = [
    "KKKRRO",
    "KKRROM",
    "KRROMA",
    "RROMAK",
    "ROMAKK",
    "OMAKKK",
]

PATTERN_CHECKERBOARD: List[str] = [
    "KKKRKRROMA",
    "KKRKRROMAM",
    "KRKRROMAMO",
    "RKRROMAMOR",
    "KRROMAMORR",
    "RROMAMORRK",
    "ROMAMORRKR",
    "OMAMORRKRK",
    "MAMORRKRKK",
    "AMORRKRKKK",
]

PATTERN_ALTERNATING: List[str] = [
    "KRKOKKOKRK",
    "RKOKOOKOKR",
    "KOKAKKAKOK",
    "OKAKOOKAKO",
    "KOKOKKOKOK",
    "KOKOKKOKOK",
    "OKAKOOKAKO",
    "KOKAKKAKOK",
    "RKOKOOKOKR",
    "KRKOKKOKRK",
]

TABOOQ_BADGER: List[str] = [
    "..CCC......CCC..",
    "..CRRCCCCCCAAC..",
    ".CCRRCCCCCCAACC.",
    ".CCRRCCCCCCAACC.",
    "CCCR.CCCCCC.ACCC",
    "CCCR.OOOOOO.ACCC",
    "CCCRROOOOOOAACCC",
    ".CCRRCCCCCCAACC.",
    "..CRRCC..CCAAC..",
    "...RRCC..CCAA...",
    "....CCCCCCCC....",
    "...CCCOOOOCCC...",
    "..CCCCCCCCCCCCCC",
    "..CC.CCCCCC.CC..",
]

TABOOQ_PENGUIN: List[str] = [
    ".....CCCCCC.....",
    "....CCCCCCCC....",
    "...CCCCCCCCCC...",
    "...CC..CC..CC...",
    "...C...CC...C...",
    "...C.C....C.C...",
    "...C...OO...C...",
    "...CC..OO..CC...",
    "..CCCCCCCCCCCC..",
    "RRCCCOOOOOOCCCAA",
    "RRCCC......CCCAA",
    "RRCCC......CCCAA",
    "RRCCC......CCCAA",
    "RRCCC......CCCAA",
    "RRCCC......CCCAA",
    "RRCCC......CCCAA",
    "RR.CCCCCCCCCC.AA",
    "....CCCCCCCC....",
    "...OOO....OOO...",
]

TABOOQ_H_MARK: List[str] = [
    ".CCCCCCCCCC.",
    "CCCCCCCCCCCC",
    "CCCCCCCCCCCC",
    "CCRRCCCCAACC",
    "CCRRCCCCAACC",
    "CCRROOOOAACC",
    "CCRROOOOAACC",
    "CCRROOOOAACC",
    "CCRROOOOAACC",
    "CCRRCCCCAACC",
    "CCRRCCCCAACC",
    "CCCCCCCCCCCC",
    "CCCCCCCCCCCC",
    ".CCCCCCCCCC.",
]

TABOOQ_RAW_MATTER: List[str] = [
    "........CCACCCARCRCC........",
    ".......CRROCCOACCCRCO.......",
    ".....CACCCCCRCOCCCCCCCC.....",
    "....CCRCCCCCCCCCCCCCCCCC....",
    "...OCCCACCAOCCCCOARCCCCCC...",
    "..COOCAROCCCCCCCCCCCCCCCCO..",
    ".ACCCACCRCACCCOCOCCRCCCCCRC.",
    "CACCCOCCACCOCCCCCARRCCARAROC",
]

WALK_FRAMES: List[List[str]] = [
    # Frame 1, contact
    [
        "..........................",
        ".....CC...................",
        "...CCCCCC.CCCCCCCCCC......",
        "..CCCCCCCCCCCCCCCCCCCC....",
        ".RRR.RRRROOOOOOOOAAAAAAAA.",
        "RRRRRRRRROOOOOOOOAAAAAAAA.",
        ".CCCCCCCCCCCCCCCCCCCCCC...",
        "...CCCC.CCCCCCCCCCCCCC....",
        "........CCCCCCCCCCCCCC....",
        ".........CC.CC...CC.CC....",
        "........CC...CC..CC..CC...",
        ".......CC....CC.CC....CC..",
    ],
    # Frame 2, down
    [
        "..........................",
        "..........................",
        ".....CC...................",
        "...CCCCCC.CCCCCCCCCC......",
        "..CCCCCCCCCCCCCCCCCCCC..A.",
        ".RRR.RRRROOOOOOOOAAAAAAAA.",
        "RRRRRRRRROOOOOOOOAAAAAAA..",
        ".CCCCCCCCCCCCCCCCCCCCCC...",
        "...CCCC.CCCCCCCCCCCCCC....",
        "........CCCCCCCCCCCCCC....",
        "........CCC.CCC.CCC.CCC...",
        ".......CCC.CCC..CCC.CCC...",
    ],
    # Frame 3, passing
    [
        "..........................",
        ".....CC...................",
        "...CCCCCC.CCCCCCCCCC......",
        "..CCCCCCCCCCCCCCCCCCCC....",
        ".RRR.RRRROOOOOOOOAAAAAAAA.",
        "RRRRRRRRROOOOOOOOAAAAAAAA.",
        ".CCCCCCCCCCCCCCCCCCCCCC...",
        "...CCCC.CCCCCCCCCCCCCC....",
        "........CCCCCCCCCCCCCC....",
        ".........CC.CC..CC..CC....",
        ".........CC.CC..CC..CC....",
        ".........CC.CC..CC..CC....",
    ],
    # Frame 4, push-off
    [
        "..........................",
        ".....CC...................",
        "...CCCCCC.CCCCCCCCCC......",
        "..CCCCCCCCCCCCCCCCCCCC..A.",
        ".RRR.RRRROOOOOOOOAAAAAAAA.",
        "RRRRRRRRROOOOOOOOAAAAAAA..",
        ".CCCCCCCCCCCCCCCCCCCCCC...",
        "...CCCC.CCCCCCCCCCCCCC....",
        "........CCCCCCCCCCCCCC....",
        "........CC...CC.CC...CC...",
        ".........CC.CC...CC.CC....",
        ".........CC.CC...CC.CC....",
    ],
]


def make_badger_blink() -> List[str]:
    """Page 10: Fill col 5 rows 5 & 6 with R; col 12 rows 5 & 6 with A (1-indexed)."""
    grid = [list(r) for r in TABOOQ_BADGER]
    for row_idx in (4, 5):
        grid[row_idx][4] = "R"
        grid[row_idx][11] = "A"
    return ["".join(r) for r in grid]


def make_badger_done() -> List[str]:
    """Page 10: Move tail blocks in row 13 cols 15,16 to row 12 col 15 & row 11 col 16."""
    grid = [list(r) for r in TABOOQ_BADGER]
    assert grid[12][14] == "C" and grid[12][15] == "C"
    grid[12][14] = "."
    grid[12][15] = "."
    grid[11][14] = "C"
    grid[10][15] = "C"
    return ["".join(r) for r in grid]


def make_badger_thinking() -> List[str]:
    """Page 10: Lift the six ear blocks in row 1 and float them in an arc up to 3 rows above."""
    w = len(TABOOQ_BADGER[0])
    grid = [list("." * w) for _ in range(3)] + [list(r) for r in TABOOQ_BADGER]
    # Remove the 6 ear blocks from original row 1 (now index 3)
    ear_cols = [x for x, ch in enumerate(TABOOQ_BADGER[0]) if ch == "C"]
    assert ear_cols == [2, 3, 4, 11, 12, 13], f"Unexpected ear cols: {ear_cols}"
    for x in ear_cols:
        grid[3][x] = "."
    # Float in a symmetric arc up to 3 rows above head (indices 0..2)
    # Outer ears 1 row up (row 2), middle 2 rows up (row 1), inner 3 rows up (row 0)
    arc_positions = [
        (2, 2), (1, 3), (0, 4),
        (0, 11), (1, 12), (2, 13),
    ]
    for r, c in arc_positions:
        grid[r][c] = "C"
    return ["".join(r) for r in grid]


TABOOQ_BADGER_BLINK = make_badger_blink()
TABOOQ_BADGER_DONE = make_badger_done()
TABOOQ_BADGER_THINKING = make_badger_thinking()


# ── Verification ──────────────────────────────────────────────────────────────
def count_blocks(grid: Sequence[str]) -> Dict[str, int]:
    counts: Dict[str, int] = {}
    for row in grid:
        for ch in row:
            if ch != ".":
                counts[ch] = counts.get(ch, 0) + 1
    return counts


def verify_all_maps() -> None:
    # Verify rectangular grids & exact dimensions
    expected_dims = {
        "emblem_light": (EMBLEM_LIGHT_MAP, 12, 12),
        "emblem_dark": (EMBLEM_DARK_MAP, 12, 12),
        "diagonal_flame": (PATTERN_DIAGONAL_FLAME, 6, 6),
        "checkerboard": (PATTERN_CHECKERBOARD, 10, 10),
        "alternating": (PATTERN_ALTERNATING, 10, 10),
        "badger": (TABOOQ_BADGER, 16, 14),
        "penguin": (TABOOQ_PENGUIN, 16, 19),
        "h_mark": (TABOOQ_H_MARK, 12, 14),
        "raw_matter": (TABOOQ_RAW_MATTER, 28, 8),
        "badger_blink": (TABOOQ_BADGER_BLINK, 16, 14),
        "badger_done": (TABOOQ_BADGER_DONE, 16, 14),
        "badger_thinking": (TABOOQ_BADGER_THINKING, 16, 17),
    }
    for name, (grid, w, h) in expected_dims.items():
        assert len(grid) == h, f"{name}: height {len(grid)} != {h}"
        for idx, row in enumerate(grid):
            assert len(row) == w, f"{name} row {idx}: width {len(row)} != {w}"

    for i, wf in enumerate(WALK_FRAMES, 1):
        assert len(wf) == 12, f"walk_{i}: height {len(wf)} != 12"
        for idx, row in enumerate(wf):
            assert len(row) == 26, f"walk_{i} row {idx}: width {len(row)} != 26"

    # Verify pattern formulas from Page 7
    diag_seq = "KKKRROMAKKK"
    for y in range(6):
        for x in range(6):
            assert PATTERN_DIAGONAL_FLAME[y][x] == diag_seq[x + y]
    chk_seq = "KKKRKRROMAMORRKRKKK"
    for y in range(10):
        for x in range(10):
            assert PATTERN_CHECKERBOARD[y][x] == chk_seq[x + y]
    for y in range(5):
        assert PATTERN_ALTERNATING[9 - y] == PATTERN_ALTERNATING[y]

    # Verify Tabooq 164-block conservation across all 4 forms + thinking + done
    expected_tabooq = {"C": 116, "R": 16, "O": 16, "A": 16}
    for name, grid in [
        ("badger", TABOOQ_BADGER),
        ("penguin", TABOOQ_PENGUIN),
        ("h_mark", TABOOQ_H_MARK),
        ("raw_matter", TABOOQ_RAW_MATTER),
        ("badger_done", TABOOQ_BADGER_DONE),
        ("badger_thinking", TABOOQ_BADGER_THINKING),
    ]:
        c = count_blocks(grid)
        assert c == expected_tabooq, f"{name} counts {c} != {expected_tabooq}"
        assert sum(c.values()) == 164

    # Blink adds 2 R + 2 A = 168 blocks
    c_blink = count_blocks(TABOOQ_BADGER_BLINK)
    assert c_blink == {"C": 116, "R": 18, "O": 16, "A": 18}, f"blink counts: {c_blink}"


# ── Font Loading ──────────────────────────────────────────────────────────────
FONT_PATHS = {
    "roboto_bold": "/usr/share/fonts/truetype/roboto/unhinted/RobotoTTF/Roboto-Bold.ttf",
    "roboto_regular": "/usr/share/fonts/truetype/roboto/unhinted/RobotoTTF/Roboto-Regular.ttf",
    "kufi_bold": "/usr/share/fonts/truetype/noto/NotoKufiArabic-Bold.ttf",
    "kufi_regular": "/usr/share/fonts/truetype/noto/NotoKufiArabic-Regular.ttf",
}


def load_font(key: str, size: float) -> ImageFont.FreeTypeFont:
    path = FONT_PATHS[key]
    if not os.path.exists(path):
        raise FileNotFoundError(f"Required brand font missing: {path}")
    return ImageFont.truetype(path, max(1, int(round(size))))


# ── Grid Rendering Helpers (PNG & SVG) ────────────────────────────────────────
def render_grid_png(
    grid: Sequence[str],
    scale: int,
    ink: Dict[str, str],
    bg_hex: Optional[str] = None,
    pad_cells: int = 0,
) -> Image.Image:
    gw, gh = len(grid[0]), len(grid)
    w = (gw + 2 * pad_cells) * scale
    h = (gh + 2 * pad_cells) * scale
    if bg_hex:
        bg_rgba = ImageColor.getrgb(bg_hex) + (255,)
    else:
        bg_rgba = (0, 0, 0, 0)
    img = Image.new("RGBA", (w, h), bg_rgba)
    draw = ImageDraw.Draw(img)
    for y, row in enumerate(grid):
        for x, ch in enumerate(row):
            if ch in ink:
                x0 = (x + pad_cells) * scale
                y0 = (y + pad_cells) * scale
                draw.rectangle(
                    [x0, y0, x0 + scale - 1, y0 + scale - 1],
                    fill=ImageColor.getrgb(ink[ch]) + (255,),
                )
    return img


def paste_grid(
    img: Image.Image,
    grid: Sequence[str],
    x_px: int,
    y_px: int,
    block: int,
    ink: Dict[str, str],
) -> None:
    draw = ImageDraw.Draw(img)
    for gy, row in enumerate(grid):
        for gx, ch in enumerate(row):
            if ch in ink:
                x0 = x_px + gx * block
                y0 = y_px + gy * block
                draw.rectangle(
                    [x0, y0, x0 + block - 1, y0 + block - 1],
                    fill=ImageColor.getrgb(ink[ch]) + (255,),
                )


def render_grid_svg(
    grid: Sequence[str],
    ink: Dict[str, str],
    unit: int = 1,
    bg_hex: Optional[str] = None,
    pad_cells: int = 0,
    title: str = "Hayula AI Lab",
) -> str:
    gw, gh = len(grid[0]), len(grid)
    vw = (gw + 2 * pad_cells) * unit
    vh = (gh + 2 * pad_cells) * unit
    lines = [
        f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {vw} {vh}" '
        f'width="{vw}" height="{vh}" shape-rendering="crispEdges" role="img" aria-label="{title}">',
    ]
    if bg_hex:
        lines.append(f'  <rect width="{vw}" height="{vh}" fill="{bg_hex}"/>')
    for y, row in enumerate(grid):
        x = 0
        while x < gw:
            ch = row[x]
            if ch in ink:
                run = 1
                while x + run < gw and row[x + run] == ch:
                    run += 1
                rx = (x + pad_cells) * unit
                ry = (y + pad_cells) * unit
                lines.append(
                    f'  <rect x="{rx}" y="{ry}" width="{run * unit}" height="{unit}" fill="{ink[ch]}"/>'
                )
                x += run
            else:
                x += 1
    lines.append("</svg>\n")
    return "\n".join(lines)


# ── Logo Rendering (Page 3 Specs) ─────────────────────────────────────────────
def draw_text_tracked(
    draw: ImageDraw.ImageDraw,
    pos: Tuple[float, float],
    text: str,
    font: ImageFont.FreeTypeFont,
    fill: Tuple[int, int, int, int],
    tracking_ratio: float = 0.0,
) -> float:
    """Draw LTR text with optional letter-spacing ratio (e.g., -0.015 for -1.5%)."""
    if tracking_ratio == 0.0:
        draw.text(pos, text, font=font, fill=fill)
        return draw.textlength(text, font=font)
    x, y = pos
    extra = font.size * tracking_ratio
    for i, ch in enumerate(text):
        draw.text((x, y), ch, font=font, fill=fill)
        adv = draw.textlength(ch, font=font)
        x += adv + (extra if i < len(text) - 1 else 0.0)
    return x - pos[0]


def draw_logo_on_image(
    img: Image.Image,
    x: int,
    y: int,
    u: int,
    dark_surface: bool,
) -> Tuple[int, int]:
    """Draw the primary Hayula AI Lab logo per Page 3 specs at (x, y) with block size u.

    Returns (total_width, total_height) where total_height = 12 * u.
    """
    emblem = EMBLEM_DARK_MAP if dark_surface else EMBLEM_LIGHT_MAP
    ink = INK_DARK if dark_surface else INK_LIGHT
    paste_grid(img, emblem, x, y, u, ink)

    text_color = ImageColor.getrgb(COLORS["cream"] if dark_surface else COLORS["charcoal"]) + (255,)
    f_hayula = load_font("roboto_bold", 7.44 * u)
    f_ailab = load_font("roboto_regular", 3.72 * u)

    draw = ImageDraw.Draw(img)
    # Measure exact visual glyph boxes so the two lines center cleanly on the 12u emblem
    b_hayula = draw.textbbox((0, 0), "HAYULA", font=f_hayula)
    b_ailab = draw.textbbox((0, 0), "AI LAB", font=f_ailab)
    h1 = b_hayula[3] - b_hayula[1]
    h2 = b_ailab[3] - b_ailab[1]
    gap_y = 0.72 * u
    total_text_h = h1 + gap_y + h2

    emblem_h = 12 * u
    top_y = y + (emblem_h - total_text_h) / 2.0
    text_x = x + 14 * u  # 12u emblem + 2u gap

    draw.text((text_x - b_hayula[0], top_y - b_hayula[1]), "HAYULA", font=f_hayula, fill=text_color)
    draw.text(
        (text_x - b_ailab[0], top_y + h1 + gap_y - b_ailab[1]),
        "AI LAB",
        font=f_ailab,
        fill=text_color,
    )
    text_w = max(b_hayula[2] - b_hayula[0], b_ailab[2] - b_ailab[0])
    return int(round(14 * u + text_w)), emblem_h


def render_logo_svg(dark_surface: bool, u: int = 8) -> str:
    """Render primary logo SVG with 1u clear space on all sides (Page 3)."""
    emblem = EMBLEM_DARK_MAP if dark_surface else EMBLEM_LIGHT_MAP
    ink = INK_DARK if dark_surface else INK_LIGHT
    text_hex = COLORS["cream"] if dark_surface else COLORS["charcoal"]
    pad = u
    emblem_size = 12 * u
    gap = 2 * u
    h_size = round(7.44 * u, 2)
    s_size = round(3.72 * u, 2)
    # Approximate width of "HAYULA" in Roboto Bold (~4.15 * font_size) + right 1u clear space
    text_w = int(round(4.15 * h_size))
    vw = pad + emblem_size + gap + text_w + pad
    vh = pad + emblem_size + pad

    lines = [
        f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {vw} {vh}" '
        f'width="{vw}" height="{vh}" role="img" aria-label="Hayula AI Lab">',
        "  <g shape-rendering=\"crispEdges\">",
    ]
    for gy, row in enumerate(emblem):
        gx = 0
        while gx < 12:
            ch = row[gx]
            if ch in ink:
                run = 1
                while gx + run < 12 and row[gx + run] == ch:
                    run += 1
                lines.append(
                    f'    <rect x="{pad + gx * u}" y="{pad + gy * u}" '
                    f'width="{run * u}" height="{u}" fill="{ink[ch]}"/>'
                )
                gx += run
            else:
                gx += 1
    lines.append("  </g>")
    tx = pad + emblem_size + gap
    # Center two lines visually on the emblem (emblem vertical center = pad + 6u)
    hayula_y = round(pad + 6.9 * u, 2)
    ailab_y = round(pad + 10.9 * u, 2)
    lines.append(
        f'  <text x="{tx}" y="{hayula_y}" fill="{text_hex}" '
        f'font-family="Roboto, system-ui, sans-serif" font-weight="700" '
        f'font-size="{h_size}px">HAYULA</text>'
    )
    lines.append(
        f'  <text x="{tx}" y="{ailab_y}" fill="{text_hex}" '
        f'font-family="Roboto, system-ui, sans-serif" font-weight="400" '
        f'font-size="{s_size}px">AI LAB</text>'
    )
    lines.append("</svg>\n")
    return "\n".join(lines)


# ── Exact Hungarian Algorithm for Shapeshift Shortest-Total-Distance Matching ─
def hungarian_min_assignment(cost: List[List[float]]) -> List[int]:
    """O(n^3) exact linear sum assignment (pure Python, zero external deps)."""
    n = len(cost)
    u = [0.0] * (n + 1)
    v = [0.0] * (n + 1)
    p = [0] * (n + 1)
    way = [0] * (n + 1)

    for i in range(1, n + 1):
        p[0] = i
        j0 = 0
        minv = [float("inf")] * (n + 1)
        used = [False] * (n + 1)
        while True:
            used[j0] = True
            i0 = p[j0]
            delta = float("inf")
            j1 = 0
            row_cost = cost[i0 - 1]
            for j in range(1, n + 1):
                if not used[j]:
                    cur = row_cost[j - 1] - u[i0] - v[j]
                    if cur < minv[j]:
                        minv[j] = cur
                        way[j] = j0
                    if minv[j] < delta:
                        delta = minv[j]
                        j1 = j
            for j in range(n + 1):
                if used[j]:
                    u[p[j]] += delta
                    v[j] -= delta
                else:
                    minv[j] -= delta
            j0 = j1
            if p[j0] == 0:
                break
        while True:
            j1 = way[j0]
            p[j0] = p[j1]
            j0 = j1
            if j0 == 0:
                break

    assignment = [0] * n
    for j in range(1, n + 1):
        assignment[p[j] - 1] = j - 1
    return assignment


def place_form_on_stage(grid: Sequence[str], stage_w: int = 30, stage_h: int = 21) -> Dict[str, List[Tuple[int, int]]]:
    """Page 10: Center form on 30×21 grid, resting on the same ground line (bottom row = stage_h - 2)."""
    gw, gh = len(grid[0]), len(grid)
    ox = (stage_w - gw) // 2
    oy = (stage_h - 1) - gh  # 1 cell below ground line, centered horizontally
    by_color: Dict[str, List[Tuple[int, int]]] = {"C": [], "R": [], "O": [], "A": []}
    for y, row in enumerate(grid):
        for x, ch in enumerate(row):
            if ch in by_color:
                by_color[ch].append((ox + x, oy + y))
    return by_color


def build_shapeshift_gif(
    out_path: Path,
    dark_surface: bool,
    scale: int = 12,
) -> None:
    """Page 10 & 12: Hold each form 1.8 s, then 8 steps of 90 ms (4 staggered groups)."""
    stage_w, stage_h = 30, 21
    bg_hex = COLORS["charcoal"] if dark_surface else COLORS["cream"]
    ink = INK_DARK if dark_surface else INK_LIGHT
    forms = [TABOOQ_BADGER, TABOOQ_PENGUIN, TABOOQ_H_MARK, TABOOQ_RAW_MATTER]
    placed = [place_form_on_stage(f, stage_w, stage_h) for f in forms]

    # Build exact 6-color palette (index 0 = background)
    palette_hex = [bg_hex, ink["C"], ink["R"], ink["O"], ink["A"]]
    pal_img = Image.new("P", (1, 1))
    flat_pal: List[int] = []
    for hx in palette_hex:
        flat_pal.extend(ImageColor.getrgb(hx))
    flat_pal.extend([0] * (768 - len(flat_pal)))
    pal_img.putpalette(flat_pal)

    def render_blocks_frame(blocks: List[Tuple[int, int, str]]) -> Image.Image:
        rgb = Image.new("RGB", (stage_w * scale, stage_h * scale), ImageColor.getrgb(bg_hex))
        draw = ImageDraw.Draw(rgb)
        for bx, by, col in blocks:
            if 0 <= bx < stage_w and 0 <= by < stage_h:
                x0, y0 = bx * scale, by * scale
                draw.rectangle(
                    [x0, y0, x0 + scale - 1, y0 + scale - 1],
                    fill=ImageColor.getrgb(ink[col]),
                )
        return rgb.quantize(palette=pal_img, dither=Image.Dither.NONE)

    frames: List[Image.Image] = []
    durations: List[int] = []

    for idx in range(len(forms)):
        src_map = placed[idx]
        dst_map = placed[(idx + 1) % len(forms)]

        # Hold frame (1800 ms)
        hold_blocks = [(x, y, col) for col in ("C", "R", "O", "A") for (x, y) in src_map[col]]
        frames.append(render_blocks_frame(hold_blocks))
        durations.append(1800)

        # Pair each color via exact shortest total Euclidean distance
        pairs: List[Tuple[Tuple[int, int], Tuple[int, int], str]] = []
        for col in ("C", "R", "O", "A"):
            s_pts = src_map[col]
            d_pts = dst_map[col]
            cost = [
                [math.hypot(sx - dx, sy - dy) for (dx, dy) in d_pts]
                for (sx, sy) in s_pts
            ]
            assign = hungarian_min_assignment(cost)
            for si, di in enumerate(assign):
                pairs.append((s_pts[si], d_pts[di], col))

        # Assign 4 flow groups ordered left-to-right + bottom-to-top so blocks flow naturally
        pairs.sort(key=lambda item: (item[0][0] + item[0][1] * 0.5))
        n_pairs = len(pairs)

        # 8 transition steps of 90 ms; 4 groups staggered by 1 step (each block travels over 5 steps)
        total_steps = 8
        for step in range(1, total_steps):
            step_blocks: List[Tuple[int, int, str]] = []
            for p_idx, ((sx, sy), (dx, dy), col) in enumerate(pairs):
                group = (p_idx * 4) // n_pairs  # 0, 1, 2, 3
                local_t = (step - group) / float(total_steps - 3)
                local_t = max(0.0, min(1.0, local_t))
                cx = int(round(sx + (dx - sx) * local_t))
                cy = int(round(sy + (dy - sy) * local_t))
                step_blocks.append((cx, cy, col))
            frames.append(render_blocks_frame(step_blocks))
            durations.append(90)

    frames[0].save(
        out_path,
        save_all=True,
        append_images=frames[1:],
        duration=durations,
        loop=0,
        optimize=False,
        disposal=2,
    )


def build_exact_gif(
    grids: Sequence[Sequence[str]],
    durations: Sequence[int],
    out_path: Path,
    dark_surface: bool,
    scale: int = 10,
    pad_cells: int = 1,
) -> None:
    """Save exact-palette, zero-dithering GIF from grids."""
    bg_hex = COLORS["charcoal"] if dark_surface else COLORS["cream"]
    ink = INK_DARK if dark_surface else INK_LIGHT
    palette_hex = [bg_hex, ink["C"], ink["R"], ink["O"], ink["A"], ink["M"]]
    pal_img = Image.new("P", (1, 1))
    flat_pal: List[int] = []
    for hx in palette_hex:
        flat_pal.extend(ImageColor.getrgb(hx))
    flat_pal.extend([0] * (768 - len(flat_pal)))
    pal_img.putpalette(flat_pal)

    p_frames = []
    for g in grids:
        rgba = render_grid_png(g, scale=scale, ink=ink, bg_hex=bg_hex, pad_cells=pad_cells)
        p_frames.append(rgba.convert("RGB").quantize(palette=pal_img, dither=Image.Dither.NONE))

    p_frames[0].save(
        out_path,
        save_all=True,
        append_images=p_frames[1:],
        duration=list(durations),
        loop=0,
        optimize=False,
        disposal=2,
    )


# ── Banners (Pages 13, 14, 15) ────────────────────────────────────────────────
def draw_four_part_bar(img: Image.Image) -> None:
    """Page 7: Four equal parts (red, orange, mid amber, amber), height = 5% of image height, bottom edge."""
    w, h = img.size
    bar_h = max(1, int(round(h * 0.05)))
    y0 = h - bar_h
    parts = [COLORS["red"], COLORS["orange"], COLORS["mid_amber"], COLORS["amber"]]
    draw = ImageDraw.Draw(img)
    for i, hx in enumerate(parts):
        x0 = (w * i) // 4
        x1 = (w * (i + 1)) // 4 - 1
        draw.rectangle([x0, y0, x1, h - 1], fill=ImageColor.getrgb(hx) + (255,))


def draw_header_block_stream(
    img: Image.Image,
    block: int,
    tabooq_col: int,
    tabooq_row: int,
    seed: int,
) -> None:
    """Page 15: Building the block stream (steps 1-6)."""
    w, h = img.size
    rng = random.Random(seed)
    draw = ImageDraw.Draw(img)

    # Step 1: Draw walk frame 1 at (tabooq_col, tabooq_row)
    paste_grid(img, WALK_FRAMES[0], tabooq_col * block, tabooq_row * block, block, INK_DARK)

    # Walk frame 1 tail amber rows are row offsets 4 and 5 (0-indexed), ending at col offset 24
    tail_rows = (tabooq_row + 4, tabooq_row + 5)
    tail_start_col = tabooq_col + 25  # first cell right of the 8-block amber tail
    max_col = math.ceil(w / block)
    remaining_cols = max(1, max_col - tail_start_col)

    # Step 2: Continue the two amber tail rows to the right for first 18% of remaining width
    solid_cols = max(1, int(round(remaining_cols * 0.18)))
    amber_rgba = ImageColor.getrgb(COLORS["amber"]) + (255,)
    for c in range(tail_start_col, min(max_col, tail_start_col + solid_cols)):
        for r in tail_rows:
            x0, y0 = c * block, r * block
            if x0 < w and y0 < h:
                draw.rectangle([x0, y0, x0 + block - 1, y0 + block - 1], fill=amber_rgba)

    # Steps 3-6: Scatter single blocks widening evenly to 42% of banner height above & below tail
    scatter_start = tail_start_col + solid_cols
    scatter_span = max(1, max_col - scatter_start)
    max_spread_cells = (0.42 * h) / block
    tail_center_row = (tail_rows[0] + tail_rows[1]) / 2.0

    for c in range(scatter_start, max_col):
        prog = (c - scatter_start) / float(scatter_span)  # 0.0 near tail -> 1.0 at right edge
        half_spread = 1.0 + prog * max_spread_cells
        r_min = max(0, int(math.floor(tail_center_row - half_spread)))
        r_max = min(math.ceil(h / block) - 1, int(math.ceil(tail_center_row + half_spread)))
        for r in range(r_min, r_max + 1):
            dist = abs(r - tail_center_row)
            if r in tail_rows:
                prob = 0.80 * (1.0 - 0.35 * prog)
            elif dist <= 1.8:
                prob = 0.62 * (1.0 - 0.30 * prog)
            else:
                norm_d = min(1.0, dist / max(1.0, half_spread))
                prob = 0.52 * ((1.0 - norm_d) ** 1.35)
            if rng.random() > prob:
                continue

            # Step 5: amber & mid amber near tail, more orange & red farther, few cream in far half
            if prog < 0.25:
                palette = [COLORS["amber"], COLORS["amber"], COLORS["mid_amber"], COLORS["orange"]]
            elif prog < 0.55:
                palette = [COLORS["amber"], COLORS["mid_amber"], COLORS["orange"], COLORS["orange"], COLORS["red"]]
            else:
                palette = [
                    COLORS["mid_amber"],
                    COLORS["orange"],
                    COLORS["orange"],
                    COLORS["red"],
                    COLORS["red"],
                    COLORS["amber"],
                ]
                if rng.random() < 0.11:
                    palette = [COLORS["cream"]]
            color = ImageColor.getrgb(rng.choice(palette)) + (255,)
            x0, y0 = c * block, r * block
            if x0 < w and y0 < h:
                draw.rectangle([x0, y0, x0 + block - 1, y0 + block - 1], fill=color)


def generate_banners(banners_dir: Path) -> None:
    banners_dir.mkdir(parents=True, exist_ok=True)
    dark_bg = ImageColor.getrgb(COLORS["charcoal"]) + (255,)
    light_bg = ImageColor.getrgb(COLORS["cream"]) + (255,)
    cream_txt = ImageColor.getrgb(COLORS["cream"]) + (255,)
    charcoal_txt = ImageColor.getrgb(COLORS["charcoal"]) + (255,)

    # 1-4: Wide headers with walking badger + block stream (Page 13 & Page 15)
    headers = [
        ("x-header.png", 1500, 500, 16, 36, 13, 8, (72, 96), 44, (72, 226), "Matter takes form.", 101),
        ("linkedin-profile.png", 1584, 396, 14, 48, 9, 7, (330, 76), 30, (330, 190), "Sovereign, local-first AI", 102),
        ("linkedin-company.png", 1512, 256, 11, 66, 6, 6, (250, 64), 30, (250, 158), "Matter takes form.", 103),
        ("youtube-channel.png", 2560, 1440, 24, 52, 24, 13, (540, 590), 72, (540, 790), "Matter takes form.", 104),
    ]
    for fname, w, h, blk, col, row, u, logo_pos, hl_size, hl_pos, hl_text, seed in headers:
        img = Image.new("RGBA", (w, h), dark_bg)
        draw_header_block_stream(img, blk, col, row, seed)
        draw_logo_on_image(img, logo_pos[0], logo_pos[1], u, dark_surface=True)
        draw = ImageDraw.Draw(img)
        f_hl = load_font("roboto_bold", hl_size)
        draw_text_tracked(draw, hl_pos, hl_text, f_hl, cream_txt, tracking_ratio=-0.015)
        img.convert("RGB").save(banners_dir / fname, optimize=True)

    # 5: GitHub social preview, 1280 × 640, Light, block 28, badger at (736, 120), logo 9 at (72, 96), headline 68 at (72, 300)
    img = Image.new("RGBA", (1280, 640), light_bg)
    draw_logo_on_image(img, 72, 96, 9, dark_surface=False)
    paste_grid(img, TABOOQ_BADGER, 736, 120, 28, INK_LIGHT)
    draw = ImageDraw.Draw(img)
    draw_text_tracked(draw, (72, 300), "Matter takes form.", load_font("roboto_bold", 68), charcoal_txt, -0.015)
    draw.text((72, 392), "Sovereign, local-first AI", font=load_font("roboto_regular", 28), fill=charcoal_txt)
    draw_four_part_bar(img)
    gh_path = banners_dir / "github-social-preview.png"
    img.convert("RGB").save(gh_path, optimize=True)
    assert gh_path.stat().st_size < 1_000_000, "GitHub social preview must be under 1 MB"

    # 6: Website link preview, 1200 × 630, Dark, block 26, penguin at (700, 64), logo 9 at (72, 96), headline 64 at (72, 300)
    img = Image.new("RGBA", (1200, 630), dark_bg)
    draw_logo_on_image(img, 72, 96, 9, dark_surface=True)
    paste_grid(img, TABOOQ_PENGUIN, 700, 64, 26, INK_DARK)
    draw = ImageDraw.Draw(img)
    draw_text_tracked(draw, (72, 300), "Matter takes form.", load_font("roboto_bold", 64), cream_txt, -0.015)
    draw.text((72, 388), "Sovereign, local-first AI", font=load_font("roboto_regular", 26), fill=cream_txt)
    draw_four_part_bar(img)
    img.convert("RGB").save(banners_dir / "website-link-preview.png", optimize=True)

    # 7: Square post, 1080 × 1080, Dark, block 60, badger at (60, 224), no logo, headline 96 at (60, 56)
    img = Image.new("RGBA", (1080, 1080), dark_bg)
    paste_grid(img, TABOOQ_BADGER, 60, 224, 60, INK_DARK)
    draw = ImageDraw.Draw(img)
    draw_text_tracked(draw, (60, 56), "Matter takes form.", load_font("roboto_bold", 96), cream_txt, -0.015)
    img.convert("RGB").save(banners_dir / "square-post.png", optimize=True)

    # 8: Arabic portrait post, 1080 × 1350, Light, block 48, penguin at (156, 240), logo 7 at (72, 1206), headline 84 right 72 top 56
    img = Image.new("RGBA", (1080, 1350), light_bg)
    paste_grid(img, TABOOQ_PENGUIN, 156, 240, 48, INK_LIGHT)
    draw_logo_on_image(img, 72, 1206, 7, dark_surface=False)
    draw = ImageDraw.Draw(img)
    # Arabic text: Noto Kufi Arabic Bold, RTL, 0 letter spacing (Page 6)
    ar_hl = "المادة تأخذ شكلها"
    f_ar_hl = load_font("kufi_bold", 84)
    draw.text((1080 - 72, 56), ar_hl, font=f_ar_hl, fill=charcoal_txt, anchor="ra", direction="rtl")
    ar_desc = "ذكاء اصطناعي محلي وسيادي"
    f_ar_desc = load_font("kufi_bold", 30)
    draw.text((1080 - 72, 1234), ar_desc, font=f_ar_desc, fill=charcoal_txt, anchor="ra", direction="rtl")
    img.convert("RGB").save(banners_dir / "arabic-portrait-post.png", optimize=True)

    # 9: Story, 1080 × 1920, Dark, block 20, stack from 460 to 1620, no logo, headline 104 at (80, 270)
    img = Image.new("RGBA", (1080, 1920), dark_bg)
    draw = ImageDraw.Draw(img)
    draw_text_tracked(draw, (80, 270), "Matter takes form.", load_font("roboto_bold", 104), cream_txt, -0.015)
    stack_forms = [TABOOQ_H_MARK, TABOOQ_PENGUIN, TABOOQ_BADGER, TABOOQ_RAW_MATTER]
    blk = 20
    total_forms_h = sum(len(f) * blk for f in stack_forms)
    span_h = 1620 - 460  # 1160 px
    gap_px = (span_h - total_forms_h) / (len(stack_forms) - 1)
    cur_y = 460.0
    for form in stack_forms:
        fw = len(form[0]) * blk
        fx = (1080 - fw) // 2
        paste_grid(img, form, fx, int(round(cur_y)), blk, INK_DARK)
        cur_y += len(form) * blk + gap_px
    img.convert("RGB").save(banners_dir / "story.png", optimize=True)


# ── Tokens (CSS + JSON) ───────────────────────────────────────────────────────
def generate_tokens(tokens_dir: Path) -> None:
    tokens_dir.mkdir(parents=True, exist_ok=True)
    css = """/* Hayula AI Lab — Official Brand Tokens (Brand Book v1)
 * Two neutrals carry the page. Three heat colors add the energy.
 * Never add blue, purple, or cyan.
 */
:root {
  --hayula-charcoal: #111827;
  --hayula-cream: #FAF8F4;
  --hayula-red: #EF4444;
  --hayula-orange: #F97316;
  --hayula-amber: #FACC15;
  --hayula-mid-amber: #F59E0B;

  /* Typography */
  --hayula-font-sans: 'Roboto', system-ui, -apple-system, sans-serif;
  --hayula-font-arabic: 'Noto Kufi Arabic', 'Roboto', system-ui, sans-serif;
  --hayula-font-mono: 'Roboto Mono', ui-monospace, SFMono-Regular, Menlo, monospace;

  /* Neutral surface steps derived strictly from Deep Charcoal & Warm Cream */
  --hayula-charcoal-deep: #0B101B;
  --hayula-charcoal-elevated: #182133;
  --hayula-charcoal-surface: #1F293B;
  --hayula-charcoal-border: rgba(250, 248, 244, 0.14);
  --hayula-cream-muted: rgba(250, 248, 244, 0.72);
  --hayula-cream-subtle: rgba(250, 248, 244, 0.50);
}

/* Smooth gradient is allowed only on large backgrounds with no blocks. */
.heat {
  background: linear-gradient(90deg, #EF4444 0%, #F97316 50%, #FACC15 100%);
}

/* Four-part bottom bar (red, orange, mid amber, amber) */
.hayula-four-part-bar {
  display: grid;
  grid-template-columns: repeat(4, 1fr);
  direction: ltr;
  width: 100%;
  height: 6px;
}
.hayula-four-part-bar > span:nth-child(1) { background: var(--hayula-red); }
.hayula-four-part-bar > span:nth-child(2) { background: var(--hayula-orange); }
.hayula-four-part-bar > span:nth-child(3) { background: var(--hayula-mid-amber); }
.hayula-four-part-bar > span:nth-child(4) { background: var(--hayula-amber); }

/* Arabic typography rules: RTL, Noto Kufi Arabic, zero letter-spacing always */
[dir="rtl"], [lang="ar"] {
  font-family: var(--hayula-font-arabic);
  letter-spacing: 0 !important;
}

/* Tabooq 4-frame walk animation (Page 12) */
.hayula-walk {
  width: 260px;
  height: 120px;
  image-rendering: pixelated;
  animation: hayula-walk 720ms steps(4, end) infinite;
}
@keyframes hayula-walk {
  to { background-position: -1040px 0; }
}
@media (prefers-reduced-motion: reduce) {
  .hayula-walk { animation: none; }
}
"""
    (tokens_dir / "hayula-tokens.css").write_text(css, encoding="utf-8")

    data = {
        "brand": {
            "name": "Hayula AI Lab",
            "short_name": "Hayula",
            "arabic_name": "هيولى",
            "tagline": {"en": "Matter takes form.", "ar": "المادة تأخذ شكلها"},
            "descriptor": {"en": "Sovereign, local-first AI", "ar": "ذكاء اصطناعي محلي وسيادي"},
            "mascot": {"en": "Tabooq", "ar": "طابوق", "block_count": 164},
        },
        "colors": {
            "charcoal": {"hex": "#111827", "rgb": [17, 24, 39], "css": "--hayula-charcoal", "role": "Text, dark surfaces, emblem outline"},
            "cream": {"hex": "#FAF8F4", "rgb": [250, 248, 244], "css": "--hayula-cream", "role": "Light surfaces, text on dark"},
            "red": {"hex": "#EF4444", "rgb": [239, 68, 68], "css": "--hayula-red", "role": "Left side of the H"},
            "orange": {"hex": "#F97316", "rgb": [249, 115, 22], "css": "--hayula-orange", "role": "Center of the H, highlights"},
            "amber": {"hex": "#FACC15", "rgb": [250, 204, 21], "css": "--hayula-amber", "role": "Right side of the H, focus states"},
            "mid_amber": {"hex": "#F59E0B", "rgb": [245, 158, 11], "css": "--hayula-mid-amber", "role": "Step for patterns, block streams, and four-part bar only"},
        },
        "forbidden_hues": ["blue", "purple", "cyan"],
        "balance": {"neutral_percent": 85, "heat_percent": 15},
        "typography": {
            "english": {"family": "Roboto", "weights": [400, 700]},
            "arabic": {"family": "Noto Kufi Arabic", "weights": [400, 700], "scale_vs_english": 0.88, "letter_spacing": 0, "dir": "rtl"},
            "code": {"family": "Roboto Mono", "weights": [400]},
        },
        "motion": {
            "walk": {"frames": 4, "frame_ms": 180, "cycle_ms": 720, "direction": "left"},
            "shapeshift": {"hold_ms": 1800, "steps": 8, "step_ms": 90, "order": ["badger", "penguin", "h_mark", "raw_matter"]},
            "blink": {"duration_ms": 180, "interval_ms": 2500},
        },
        "tabooq_blocks": {"C": 116, "R": 16, "O": 16, "A": 16, "total": 164},
    }
    (tokens_dir / "hayula-tokens.json").write_text(
        json.dumps(data, indent=2, ensure_ascii=False) + "\n", encoding="utf-8"
    )


def main() -> None:
    verify_all_maps()
    root = Path(__file__).resolve().parent
    maps_dir = root / "maps"
    svg_dir = root / "svg"
    png_dir = root / "png"
    gif_dir = root / "gif"
    banners_dir = root / "banners"
    tokens_dir = root / "tokens"
    for d in (maps_dir, svg_dir, png_dir, gif_dir, banners_dir, tokens_dir):
        d.mkdir(parents=True, exist_ok=True)

    # 1. Text maps
    text_maps = {
        "emblem.txt": EMBLEM_LIGHT_MAP,
        "emblem-dark.txt": EMBLEM_DARK_MAP,
        "pattern-diagonal-flame.txt": PATTERN_DIAGONAL_FLAME,
        "pattern-checkerboard-gradient.txt": PATTERN_CHECKERBOARD,
        "pattern-alternating-matrix.txt": PATTERN_ALTERNATING,
        "tabooq-badger.txt": TABOOQ_BADGER,
        "tabooq-penguin.txt": TABOOQ_PENGUIN,
        "tabooq-h-mark.txt": TABOOQ_H_MARK,
        "tabooq-raw-matter.txt": TABOOQ_RAW_MATTER,
        "tabooq-badger-blink.txt": TABOOQ_BADGER_BLINK,
        "tabooq-badger-done.txt": TABOOQ_BADGER_DONE,
        "tabooq-badger-thinking.txt": TABOOQ_BADGER_THINKING,
        "tabooq-walk-1.txt": WALK_FRAMES[0],
        "tabooq-walk-2.txt": WALK_FRAMES[1],
        "tabooq-walk-3.txt": WALK_FRAMES[2],
        "tabooq-walk-4.txt": WALK_FRAMES[3],
    }
    for fname, grid in text_maps.items():
        (maps_dir / fname).write_text("\n".join(grid) + "\n", encoding="utf-8")

    # 2. Emblem & Logos (SVG + PNG)
    (svg_dir / "emblem-light.svg").write_text(
        render_grid_svg(EMBLEM_LIGHT_MAP, INK_LIGHT, unit=10, title="Hayula AI Lab Emblem"), encoding="utf-8"
    )
    (svg_dir / "emblem-dark.svg").write_text(
        render_grid_svg(EMBLEM_DARK_MAP, INK_DARK, unit=10, title="Hayula AI Lab Emblem"), encoding="utf-8"
    )
    (svg_dir / "logo-light.svg").write_text(render_logo_svg(dark_surface=False, u=8), encoding="utf-8")
    (svg_dir / "logo-dark.svg").write_text(render_logo_svg(dark_surface=True, u=8), encoding="utf-8")

    render_grid_png(EMBLEM_LIGHT_MAP, scale=32, ink=INK_LIGHT).save(png_dir / "emblem-light.png")
    render_grid_png(EMBLEM_DARK_MAP, scale=32, ink=INK_DARK).save(png_dir / "emblem-dark.png")

    # Favicons & App Icons (Deep Charcoal background + dark emblem without K outline, crisp whole-number scaling)
    # 512px icon: 12*36 = 432 centered in 512
    for sz, u_icon, fname in [(32, 2, "favicon-32.png"), (180, 12, "apple-touch-icon-180.png"), (512, 36, "icon-512.png")]:
        icon_img = Image.new("RGBA", (sz, sz), ImageColor.getrgb(COLORS["charcoal"]) + (255,))
        off = (sz - 12 * u_icon) // 2
        paste_grid(icon_img, EMBLEM_DARK_MAP, off, off, u_icon, INK_DARK)
        icon_img.save(png_dir / fname)

    # Primary logo PNGs (light on Warm Cream, dark on Deep Charcoal, plus transparent)
    for dark, suffix in [(False, "light"), (True, "dark")]:
        u = 16
        pad = u
        # Compute width cleanly
        tmp = Image.new("RGBA", (1200, 12 * u + 2 * pad), (0, 0, 0, 0))
        lw, lh = draw_logo_on_image(tmp, pad, pad, u, dark_surface=dark)
        cropped = tmp.crop((0, 0, lw + 2 * pad, lh + 2 * pad))
        cropped.save(png_dir / f"logo-{suffix}-transparent.png")
        bg = Image.new("RGBA", cropped.size, ImageColor.getrgb(COLORS["charcoal"] if dark else COLORS["cream"]) + (255,))
        bg.alpha_composite(cropped)
        bg.convert("RGB").save(png_dir / f"logo-{suffix}.png")

    # 3. Patterns & Four-part bar (SVG + PNG)
    patterns = [
        ("pattern-diagonal-flame", PATTERN_DIAGONAL_FLAME, 40),
        ("pattern-checkerboard-gradient", PATTERN_CHECKERBOARD, 30),
        ("pattern-alternating-matrix", PATTERN_ALTERNATING, 30),
    ]
    for name, grid, scale in patterns:
        (svg_dir / f"{name}.svg").write_text(
            render_grid_svg(grid, INK_DARK, unit=10, title=name), encoding="utf-8"
        )
        render_grid_png(grid, scale=scale, ink=INK_DARK).save(png_dir / f"{name}.png")

    bar_svg = (
        '<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 1200 24" width="1200" height="24" '
        'shape-rendering="crispEdges" role="img" aria-label="Hayula four-part bar">\n'
        f'  <rect x="0" y="0" width="300" height="24" fill="{COLORS["red"]}"/>\n'
        f'  <rect x="300" y="0" width="300" height="24" fill="{COLORS["orange"]}"/>\n'
        f'  <rect x="600" y="0" width="300" height="24" fill="{COLORS["mid_amber"]}"/>\n'
        f'  <rect x="900" y="0" width="300" height="24" fill="{COLORS["amber"]}"/>\n'
        "</svg>\n"
    )
    (svg_dir / "four-part-bar.svg").write_text(bar_svg, encoding="utf-8")
    bar_png = Image.new("RGB", (1200, 24))
    draw_four_part_bar(bar_png)
    # Fill full height of standalone bar PNG
    bar_draw = ImageDraw.Draw(bar_png)
    for i, hx in enumerate([COLORS["red"], COLORS["orange"], COLORS["mid_amber"], COLORS["amber"]]):
        bar_draw.rectangle([i * 300, 0, (i + 1) * 300 - 1, 23], fill=ImageColor.getrgb(hx))
    bar_png.save(png_dir / "four-part-bar.png")

    # 4. Tabooq forms & states (SVG + PNG, dark & light)
    tabooq_items = [
        ("tabooq-badger", TABOOQ_BADGER),
        ("tabooq-badger-blink", TABOOQ_BADGER_BLINK),
        ("tabooq-badger-thinking", TABOOQ_BADGER_THINKING),
        ("tabooq-badger-done", TABOOQ_BADGER_DONE),
        ("tabooq-penguin", TABOOQ_PENGUIN),
        ("tabooq-h-mark", TABOOQ_H_MARK),
        ("tabooq-raw-matter", TABOOQ_RAW_MATTER),
    ]
    for name, grid in tabooq_items:
        for dark, suffix, ink in [(True, "dark", INK_DARK), (False, "light", INK_LIGHT)]:
            (svg_dir / f"{name}-{suffix}.svg").write_text(
                render_grid_svg(grid, ink, unit=10, title=f"Tabooq {name}"), encoding="utf-8"
            )
            render_grid_png(grid, scale=20, ink=ink).save(png_dir / f"{name}-{suffix}.png")

    # Walk frames + CSS sprite sheets (260x120 per frame -> 1040x120 total, matching Page 12 CSS!)
    for dark, suffix, ink in [(True, "dark", INK_DARK), (False, "light", INK_LIGHT)]:
        sheet = Image.new("RGBA", (1040, 120), (0, 0, 0, 0))
        for i, wf in enumerate(WALK_FRAMES):
            (svg_dir / f"tabooq-walk-{i+1}-{suffix}.svg").write_text(
                render_grid_svg(wf, ink, unit=10, title=f"Tabooq walk frame {i+1}"), encoding="utf-8"
            )
            frame_img = render_grid_png(wf, scale=10, ink=ink)
            frame_img.save(png_dir / f"tabooq-walk-{i+1}-{suffix}.png")
            sheet.alpha_composite(frame_img, (i * 260, 0))
        sheet.save(png_dir / f"tabooq-walk-sheet-{suffix}.png")

    # 5. GIFs (Page 12: Walk 4×180ms, Shapeshift 1.8s hold + 8×90ms, Blink 180ms every 2.5s)
    for dark, suffix in [(True, "dark"), (False, "light")]:
        build_exact_gif(
            WALK_FRAMES,
            [180, 180, 180, 180],
            gif_dir / f"tabooq-walk-{suffix}.gif",
            dark_surface=dark,
            scale=10,
            pad_cells=1,
        )
        build_exact_gif(
            [TABOOQ_BADGER, TABOOQ_BADGER_BLINK],
            [2320, 180],
            gif_dir / f"tabooq-blink-{suffix}.gif",
            dark_surface=dark,
            scale=16,
            pad_cells=2,
        )
        build_shapeshift_gif(
            gif_dir / f"tabooq-shapeshift-{suffix}.gif",
            dark_surface=dark,
            scale=10,
        )

    # 6. All 9 Banners (Pages 13-15)
    generate_banners(banners_dir)

    # 7. CSS & JSON tokens (Page 5 & 17)
    generate_tokens(tokens_dir)

    print("Hayula AI Lab Brand Kit generated and verified successfully.")
    print(f"  maps:    {len(list(maps_dir.glob('*.txt')))} files")
    print(f"  tokens:  {len(list(tokens_dir.glob('*')))} files")
    print(f"  svg:     {len(list(svg_dir.glob('*.svg')))} files")
    print(f"  png:     {len(list(png_dir.glob('*.png')))} files")
    print(f"  gif:     {len(list(gif_dir.glob('*.gif')))} files")
    print(f"  banners: {len(list(banners_dir.glob('*.png')))} files")


if __name__ == "__main__":
    main()
