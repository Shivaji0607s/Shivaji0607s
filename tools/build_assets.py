#!/usr/bin/env python3
import pathlib

ASSETS = pathlib.Path(__file__).resolve().parent.parent / "assets"
svgs = sorted(p.name for p in ASSETS.glob("*.svg"))
print(f"Found {len(svgs)} SVG assets in {ASSETS}:")
for s in svgs:
    print(" -", s)
