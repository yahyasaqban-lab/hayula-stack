#!/usr/bin/env python3
"""Render any Hayula brand text map into a pixel-sharp PNG.

Usage (exact Page 17 CLI):
    python blocks.py badger.txt 40 badger.png
    python blocks.py badger.txt 40 badger-light.png --light
"""
from PIL import Image, ImageColor
import sys


def main() -> None:
    if len(sys.argv) < 4:
        print("Usage: python blocks.py <map.txt> <scale> <out.png> [--light]")
        sys.exit(1)

    light = "--light" in sys.argv[4:]
    ink = {
        "C": "#111827" if light else "#FAF8F4",
        "K": "#111827",
        "R": "#EF4444",
        "O": "#F97316",
        "M": "#F59E0B",
        "A": "#FACC15",
    }
    rows = open(sys.argv[1], encoding="utf-8").read().split()
    scale = int(sys.argv[2])
    img = Image.new("RGBA", (len(rows[0]), len(rows)))
    dots = [
        (x, y, c)
        for y, row in enumerate(rows)
        for x, c in enumerate(row)
        if c in ink
    ]
    for x, y, c in dots:
        img.putpixel((x, y), ImageColor.getrgb(ink[c]) + (255,))
    img.resize((img.width * scale, img.height * scale), Image.NEAREST).save(sys.argv[3])


if __name__ == "__main__":
    main()
