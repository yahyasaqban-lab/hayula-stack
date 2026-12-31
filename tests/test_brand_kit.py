"""Verify the Hayula AI Lab Brand Kit against every invariant in the Brand Book."""
from __future__ import annotations

import json
from pathlib import Path

from PIL import Image

BRAND_DIR = Path(__file__).resolve().parent.parent / "brand"

ALLOWED_HEX = {
    "#111827",
    "#FAF8F4",
    "#EF4444",
    "#F97316",
    "#FACC15",
    "#F59E0B",
}


def _count_map(path: Path) -> tuple[int, int, dict[str, int]]:
    rows = path.read_text(encoding="utf-8").strip().splitlines()
    h = len(rows)
    w = len(rows[0])
    counts: dict[str, int] = {}
    for row in rows:
        assert len(row) == w, f"Non-rectangular map {path.name}"
        for ch in row:
            if ch != ".":
                counts[ch] = counts.get(ch, 0) + 1
    return w, h, counts


def test_tabooq_164_block_conservation() -> None:
    expected = {"C": 116, "R": 16, "O": 16, "A": 16}
    specs = {
        "tabooq-badger.txt": (16, 14),
        "tabooq-penguin.txt": (16, 19),
        "tabooq-h-mark.txt": (12, 14),
        "tabooq-raw-matter.txt": (28, 8),
        "tabooq-badger-done.txt": (16, 14),
        "tabooq-badger-thinking.txt": (16, 17),
    }
    for fname, (ew, eh) in specs.items():
        w, h, counts = _count_map(BRAND_DIR / "maps" / fname)
        assert (w, h) == (ew, eh), f"{fname} size {(w, h)} != {(ew, eh)}"
        assert counts == expected, f"{fname} counts {counts} != {expected}"
        assert sum(counts.values()) == 164


def test_badger_blink_adds_four_eye_blocks() -> None:
    w, h, counts = _count_map(BRAND_DIR / "maps" / "tabooq-badger-blink.txt")
    assert (w, h) == (16, 14)
    assert counts == {"C": 116, "R": 18, "O": 16, "A": 18}


def test_emblem_and_patterns_dimensions() -> None:
    for fname, dim in [
        ("emblem.txt", (12, 12)),
        ("emblem-dark.txt", (12, 12)),
        ("pattern-diagonal-flame.txt", (6, 6)),
        ("pattern-checkerboard-gradient.txt", (10, 10)),
        ("pattern-alternating-matrix.txt", (10, 10)),
    ]:
        w, h, _ = _count_map(BRAND_DIR / "maps" / fname)
        assert (w, h) == dim


def test_walk_cycle_dimensions() -> None:
    for i in range(1, 5):
        w, h, _ = _count_map(BRAND_DIR / "maps" / f"tabooq-walk-{i}.txt")
        assert (w, h) == (26, 12)


def test_tokens_json_exact_hexes() -> None:
    data = json.loads((BRAND_DIR / "tokens" / "hayula-tokens.json").read_text(encoding="utf-8"))
    found_hexes = {v["hex"] for v in data["colors"].values()}
    assert found_hexes == ALLOWED_HEX


def test_all_nine_banners_exact_sizes() -> None:
    expected = {
        "x-header.png": (1500, 500),
        "linkedin-profile.png": (1584, 396),
        "linkedin-company.png": (1512, 256),
        "youtube-channel.png": (2560, 1440),
        "github-social-preview.png": (1280, 640),
        "website-link-preview.png": (1200, 630),
        "square-post.png": (1080, 1080),
        "arabic-portrait-post.png": (1080, 1350),
        "story.png": (1080, 1920),
    }
    for fname, size in expected.items():
        path = BRAND_DIR / "banners" / fname
        assert path.exists(), f"Missing banner {fname}"
        with Image.open(path) as im:
            assert im.size == size, f"{fname} size {im.size} != {size}"
    assert (BRAND_DIR / "banners" / "github-social-preview.png").stat().st_size < 1_000_000


def test_gif_animations_exist_and_multi_frame() -> None:
    for fname, min_frames in [
        ("tabooq-walk-dark.gif", 4),
        ("tabooq-walk-light.gif", 4),
        ("tabooq-blink-dark.gif", 2),
        ("tabooq-blink-light.gif", 2),
        ("tabooq-shapeshift-dark.gif", 20),
        ("tabooq-shapeshift-light.gif", 20),
    ]:
        path = BRAND_DIR / "gif" / fname
        assert path.exists()
        with Image.open(path) as im:
            assert getattr(im, "n_frames", 1) >= min_frames
