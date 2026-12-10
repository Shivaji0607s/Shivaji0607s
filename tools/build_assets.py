#!/usr/bin/env python3
import pathlib

ROOT = pathlib.Path(__file__).resolve().parent.parent
print("Assets directory:", ROOT / "assets")
print("Edit the SVG files in assets/ or customize colors (#34d399 emerald, #fbbf24 gold) as needed.")
