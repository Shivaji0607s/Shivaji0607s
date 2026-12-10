#!/usr/bin/env python3
"""Generates every Loki & Sacred Timeline SVG in ../assets.

Usage:
    pip install fonttools
    FONT_DIR=./fonts python3 tools/build_assets.py

Requires BebasNeue-Regular.ttf, CourierPrime-Regular.ttf, CourierPrime-Bold.ttf,
and CormorantGaramond-Italic[wght].ttf (SIL OFL, from github.com/google/fonts) in FONT_DIR.
"""
import math
import os
import random
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from svglib import *  # noqa: E402,F403

OUT = os.environ.get("OUT", os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "assets"))
os.makedirs(OUT, exist_ok=True)
P = PAL


def save(name, s):
    path = os.path.join(OUT, name)
    with open(path, "w", encoding="utf-8") as f:
        f.write(s.render())
    print(f"{name:28s} {os.path.getsize(path) / 1024:6.1f} KB")


def gold_gradient(s, top="#fff4c2", mid="#d4af37", bot="#7c5d10", gid="goldgrad"):
    """Per-glyph metallic gold gradient (objectBoundingBox)."""
    s.df(
        f'<linearGradient id="{gid}" x1="0" y1="0" x2="0" y2="1">'
        f'<stop offset="0" stop-color="{bot}"/>'
        f'<stop offset=".52" stop-color="{mid}"/>'
        f'<stop offset="1" stop-color="{top}"/></linearGradient>'
    )
    return f"url(#{gid})"


def shield(s, x, y, w, h, op=.72, col="#030705"):
    """Soft dark pool behind typography so text always reads cleanly."""
    gid = s.uid("sh")
    s.df(
        f'<radialGradient id="{gid}"><stop offset="0" stop-color="{col}" stop-opacity="{op}"/>'
        f'<stop offset="1" stop-color="{col}" stop-opacity="0"/></radialGradient>'
    )
    s.add(f'<ellipse cx="{x}" cy="{y}" rx="{w}" ry="{h}" fill="url(#{gid})"/>')


def chase_button(s, x, y, w, h, accent, label, size=22, ls=3, arrow=True, fill="#060e0a"):
    perim = 2 * (w + h)
    k = s.uid("ch")
    s.style(
        f"@keyframes {k}{{to{{stroke-dashoffset:-{perim}}}}}.{k}{{animation:{k} 3.4s linear infinite}}"
        f"@keyframes {k}n{{50%{{transform:translateX(5px)}}}}.{k}n{{animation:{k}n 1.2s ease-in-out infinite}}"
    )
    tw = BEBAS.width(label, size, ls)
    cx = x + w / 2 - (9 if arrow else 0)
    out = (
        f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="5" fill="{fill}" fill-opacity=".92" stroke="{accent}" stroke-opacity=".38"/>'
        f'<rect class="{k}" x="{x}" y="{y}" width="{w}" height="{h}" rx="5" fill="none" stroke="{accent}" stroke-width="2.2" '
        f'stroke-dasharray="54 {perim - 54}" filter="url(#glowS)"/>'
        + s.T(label, cx, y + h / 2 + size * .36, BEBAS, size, P["white"], "middle", ls=ls)
    )
    if arrow:
        ax = cx + tw / 2 + 12
        out += (
            f'<g class="{k}n"><path d="M{ax:.0f} {y + h / 2 - 7:.0f}l8 7l-8 7M{ax + 8:.0f} {y + h / 2 - 7:.0f}l8 7l-8 7" '
            f'fill="none" stroke="{accent}" stroke-width="2.2" stroke-linecap="round" stroke-linejoin="round"/></g>'
        )
    return out


def typewriter(s, phrases, cx, y, font, size, fill, ls, slot=4.0):
    n = len(phrases)
    dur = n * slot

    def collapse(pairs):
        out = []
        for kt, v in pairs:
            if out and abs(out[-1][0] - kt) < 1e-6:
                out[-1] = (kt, v)
            else:
                out.append((kt, v))
        if out[0][0] > 0:
            out.insert(0, (0, out[0][1]))
        if out[-1][0] < 1:
            out.append((1, out[-1][1]))
        return out

    for i, p in enumerate(phrases):
        wd = font.width(p, size, ls)
        x0 = cx - wd / 2
        t0 = i / n

        def u(f):
            return t0 + f / n

        wp = collapse([(0, 0), (u(0), 0), (u(.3), wd), (u(.84), wd), (u(1), 0), (1, 0)])
        kt = ";".join(f"{a:.4f}" for a, _ in wp)
        cid = s.uid("tw")
        s.df(
            f'<clipPath id="{cid}"><rect x="{x0 - 3:.1f}" y="{y - size:.1f}" width="0" height="{size * 1.5:.1f}">'
            f'<animate attributeName="width" dur="{dur}s" repeatCount="indefinite" keyTimes="{kt}" '
            f'values="{";".join(f"{v:.1f}" for _, v in wp)}"/></rect></clipPath>'
        )
        cp = collapse([(0, x0), (u(0), x0), (u(.3), x0 + wd), (u(.84), x0 + wd), (u(1), x0), (1, x0)])
        op = collapse([(0, 0), (u(0), 1), (u(1) - 1e-4, 0), (1, 0)])
        s.add(f'<g clip-path="url(#{cid})">{s.T(p, cx, y, font, size, fill, "middle", ls=ls)}</g>')
        s.add(
            f'<g class="blink"><rect y="{y - size * .86:.1f}" width="3" height="{size * 1.05:.1f}" fill="{P["emerald"]}" '
            f'filter="url(#glowS)" opacity="0"><animate attributeName="x" dur="{dur}s" repeatCount="indefinite" '
            f'keyTimes="{";".join(f"{a:.4f}" for a, _ in cp)}" values="{";".join(f"{v + 3:.1f}" for _, v in cp)}"/>'
            f'<animate attributeName="opacity" dur="{dur}s" repeatCount="indefinite" calcMode="discrete" '
            f'keyTimes="{";".join(f"{a:.4f}" for a, _ in op)}" values="{";".join(str(v) for _, v in op)}"/></rect></g>'
        )


# ===================================================================== HERO
def hero():
    s = Svg(
        1000, 470,
        "YOUR NAME — Data Science, Artificial Intelligence, Machine Learning",
        "Animated Sacred Timeline at the End of Time with emerald cosmic mist, Loki's horned crown, "
        "Chitauri scepter energy, branching timelines, and a typing tagline."
    )
    sky(
        s,
        [(0, "#020503"), (.38, "#06140d"), (.64, "#0b2418"), (.82, "#133b27")],
        glow=(500, 345, 580, 105, "#00a859", .42),
    )
    cosmic_mist(s, 11, 20, 195, n=7, color="#0e2f1e", op=.88, dur=58)
    cosmic_mist(s, 12, 70, 235, n=4, color="#194d32", op=.35, dur=42, amp=90)
    time_door(s, 250, 355, 160, 62, spread=58, sway=3.5, dur=11, color=P["tva"], op=.48)
    k = temporal_surge(s, 13, 3.5, bolt_x=685, bolt_y=210, peak=.26, seed=5)
    layers = [
        dict(fill="#0a1f14", hmin=68, hmax=165, wmin=28, wmax=66, win=.03, wo=.35, fog=("#133824", .55)),
        dict(fill="#06140d", hmin=48, hmax=126, wmin=32, wmax=74, win=.08, wo=.72, fog=("#0b2216", .5)),
        dict(fill="#030805", hmin=28, hmax=78, wmin=36, wmax=88, win=.14, wo=.95),
    ]
    skyline(s, 352, layers, seed=21)
    # Iconic Loki Horned Crown & Chitauri Scepter relics flanking the horizon
    loki_crown(s, 500, 112, scale=0.82)
    chitauri_scepter(s, 892, 235, scale=1.08, tilt=-16)

    s.df(
        '<linearGradient id="gnd" x1="0" y1="0" x2="0" y2="1">'
        '<stop offset="0" stop-color="#0b2418"/><stop offset=".28" stop-color="#06120c"/>'
        '<stop offset="1" stop-color="#020503"/></linearGradient>'
    )
    s.add(
        '<rect y="352" width="1000" height="120" fill="url(#gnd)"/>',
        '<rect y="352" width="1000" height="1.2" fill="#d4af37" opacity=".45"/>',
    )
    sacred_timeline(s, 352, amp=13, branches=True, seed=19)
    arcane_motes(s, [MOTES_EMERALD, MOTES_GOLD], 31)

    shield(s, 500, 236, 470, 94, .62)
    s.add(f'<g filter="url(#glowS)">{s.T("YOUR NAME", 500, 244, BEBAS, 132, gold_gradient(s, 140, 246), "middle", ls=9)}</g>')
    s.add(s.T("DATA SCIENCE · ARTIFICIAL INTELLIGENCE · MACHINE LEARNING", 500, 288, MONOB, 15.5, P["mist"], "middle", ls=3.2))

    kk = s.uid("gl")
    s.df(
        f'<linearGradient id="{kk}g"><stop offset="0" stop-color="#00a859" stop-opacity="0"/>'
        f'<stop offset=".5" stop-color="#f7dc79"/><stop offset="1" stop-color="#00a859" stop-opacity="0"/></linearGradient>'
    )
    s.style(f"@keyframes {kk}{{from{{transform:translateX(-200px)}}to{{transform:translateX(780px)}}}}.{kk}{{animation:{kk} 5s ease-in-out infinite}}")
    s.add(
        '<rect x="150" y="305" width="700" height="1.2" fill="#d4af37" opacity=".35"/>',
        f'<rect class="{kk}" x="150" y="304.4" width="200" height="2.4" fill="url(#{kk}g)" filter="url(#glowS)"/>',
    )
    typewriter(s, ["> GLORIOUS PURPOSE", "> AI / ML VARIANT", "> SACRED TIMELINE BUILDER"], 500, 412, MONOB, 22, P["gold2"], 6.2)
    arcane_motes(s, [MOTES_TVA], 34)
    flash(s, k)
    vignette(s)
    save("hero.svg", s)


# =================================================================== BADGES
def badges():
    items = [
        ("DATA SCIENCE & AI", P["emerald"]),
        ("SACRED TIMELINE LAB", P["gold"]),
        ("3+ YEARS", P["cyan"]),
        ("VARIANT // L-01", P["tva"]),
    ]
    sz, ls, pad, gap = 22, 2.4, 20, 12
    widths = [BEBAS.width(t, sz, ls) + pad * 2 + 8 for t, _ in items]
    total = sum(widths) + gap * (len(items) - 1)
    s = Svg(1000, 56, "Data Science & AI · Sacred Timeline Lab · 3+ Years · Variant L-01",
            "Four TVA-style badges highlighting role, lab, experience, and variant designation.", radius=0)
    x = (1000 - total) / 2
    for i, ((t, c), w) in enumerate(zip(items, widths)):
        cid, g = s.uid("bp"), s.uid("bs")
        s.df(
            f'<clipPath id="{cid}"><rect x="{x:.1f}" y="8" width="{w:.1f}" height="40" rx="5"/></clipPath>',
            f'<linearGradient id="{g}"><stop offset="0" stop-color="#fff" stop-opacity="0"/><stop offset=".5" stop-color="#fff" stop-opacity=".28"/>'
            f'<stop offset="1" stop-color="#fff" stop-opacity="0"/></linearGradient>',
        )
        s.style(
            f"@keyframes {g}k{{0%,55%{{transform:translateX(-80px)}}100%{{transform:translateX({w + 80:.0f}px)}}}}"
            f".{g}c{{animation:{g}k 6s ease-in-out infinite;animation-delay:{i * .55}s}}"
        )
        s.add(
            f'<rect x="{x:.1f}" y="8" width="{w:.1f}" height="40" rx="5" fill="#060e0a" stroke="{c}" stroke-opacity=".58"/>',
            f'<rect x="{x:.1f}" y="8" width="5" height="40" rx="2" fill="{c}"/>',
            s.T(t, x + w / 2 + 3, 36, BEBAS, sz, P["white"], "middle", ls=ls),
            f'<g clip-path="url(#{cid})"><g transform="skewX(-18)"><rect class="{g}c" x="{x:.1f}" y="8" width="60" height="40" fill="url(#{g})"/></g></g>',
        )
        x += w + gap
    save("badges.svg", s)


# ============================================================== BUTTON ASSETS
def button(name, label, accent, w=360, title=""):
    s = Svg(w, 76, title or label, f"Button: {label}", radius=0)
    s.add(chase_button(s, 6, 10, w - 12, 56, accent, label, size=25, ls=3.2))
    save(name, s)


# ================================================================== BANNERS
def banner(n, title, sub, scene):
    s = Svg(1000, 170, f"Chapter {n:02d} — {title}", f"Chapter banner for the {title} section: Sacred Timeline scene.")
    sky(s, [(0, "#020503"), (.6, "#081b11"), (1, "#113322")], glow=(720, 150, 520, 66, "#00a859", .42))
    cosmic_mist(s, n * 7, 6, 80, n=4, color="#103622", op=.85, dur=48 + n * 5)
    state = scene(s, "pre") or {}
    layers = [
        dict(fill="#0b2216", hmin=40, hmax=96, wmin=26, wmax=62, win=.03, wo=.35, fog=("#133824", .55)),
        dict(fill="#06140d", hmin=28, hmax=74, wmin=30, wmax=70, win=.09, wo=.75),
        dict(fill="#030805", hmin=16, hmax=40, wmin=34, wmax=84, win=.16, wo=.95),
    ]
    skyline(s, 152, layers, seed=40 + n)
    s.df('<linearGradient id="bgnd" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#092014"/><stop offset="1" stop-color="#020503"/></linearGradient>')
    s.add('<rect y="152" width="1000" height="18" fill="url(#bgnd)"/><rect y="152" width="1000" height="1" fill="#d4af37" opacity=".42"/>')
    scene(s, "post")
    arcane_motes(s, [MOTES_EMERALD], 50 + n)
    sg = s.uid("tg")
    s.df(
        f'<linearGradient id="{sg}" x1="0" y1="0" x2="1" y2="0"><stop offset="0" stop-color="#020503" stop-opacity=".9"/>'
        f'<stop offset=".7" stop-color="#020503" stop-opacity=".58"/><stop offset="1" stop-color="#020503" stop-opacity="0"/></linearGradient>'
    )
    s.add(
        f'<rect width="640" height="170" fill="url(#{sg})"/>',
        s.T(f"TIMELINE {n:02d}", 48, 48, MONOB, 14, P["gold"], ls=5),
        f'<g filter="url(#glowS)">{s.T(title, 46, 108, BEBAS, 64, gold_gradient(s, 62, 110, gid=s.uid("bg")), ls=5)}</g>',
        s.T(sub, 48, 134, MONO, 14.5, P["mist"], ls=.6),
    )
    if state.get("flash"):
        flash(s, state["flash"])
    vignette(s)
    save(f"ch{n}-{title.lower().replace(' ', '-').replace(chr(39), '')}.svg", s)


def scene_about(s, phase):
    if phase == "post":
        loki_crown(s, 845, 98, scale=0.68)
        sacred_timeline(s, 152, amp=7, branches=False, seed=3)


def scene_tech(s, phase):
    if phase == "post":
        s.df('<radialGradient id="nglow"><stop offset="0" stop-color="#00a859" stop-opacity=".5"/><stop offset="1" stop-color="#00a859" stop-opacity="0"/></radialGradient>')
        s.style(
            "@keyframes neon{0%,17%,22%,61%,64%,100%{opacity:1}19%,62.5%{opacity:.22}20.5%{opacity:.75}}.neon{animation:neon 6.5s linear infinite}"
            "@keyframes neon2{0%,40%,44%,100%{opacity:1}42%{opacity:.25}}.neon2{animation:neon2 4.1s linear infinite}"
        )
        s.add(
            '<ellipse cx="800" cy="84" rx="150" ry="70" fill="url(#nglow)" class="pulse" style="animation-duration:6s"/>',
            '<rect x="700" y="26" width="200" height="126" fill="#05110b"/>',
            '<rect x="722" y="42" width="156" height="66" rx="5" fill="#030906" stroke="#00a859" stroke-width="1.6" class="neon" filter="url(#glow)"/>',
            f'<g class="neon" filter="url(#glow)">{s.T("TVA CORE", 800, 92, BEBAS, 46, P["emerald"], "middle", ls=5)}</g>',
            f'<g class="neon2" filter="url(#glow)"><rect x="740" y="120" width="120" height="3" rx="1.5" fill="{P["gold"]}"/></g>',
            f'<g class="neon2" filter="url(#glowS)">{s.T("FOR ALL TIME · ALWAYS", 800, 142, MONOB, 10.5, P["gold2"], "middle", ls=2.5)}</g>',
        )


def scene_projects(s, phase):
    if phase == "post":
        sacred_timeline(s, 134, amp=12, branches=True, seed=42)
        chitauri_scepter(s, 880, 96, scale=0.62, tilt=-22)


def scene_next(s, phase):
    if phase == "pre":
        return {"flash": temporal_surge(s, 12, 5, bolt_x=760, bolt_y=70, peak=.24, seed=9)}
    s.add(
        '<path d="M846 152V62L870 14L894 62V152Z" fill="#030705"/>',
        '<circle cx="870" cy="82" r="19" fill="#081810" stroke="#d4af37" stroke-width="1.4" class="pulse" style="animation-duration:6s" filter="url(#glowS)"/>',
    )
    ticks = "".join(f'<line x1="0" y1="-15" x2="0" y2="-17.5" transform="rotate({a})"/>' for a in range(0, 360, 30))
    s.style("@keyframes hmin{to{transform:rotate(360deg)}}.cmin{animation:hmin 14s linear infinite}"
            "@keyframes hhr{to{transform:rotate(360deg)}}.chr{animation:hhr 168s linear infinite}")
    s.add(
        f'<g transform="translate(870 82)" stroke="#d4af37" stroke-width="1.2" stroke-linecap="round">{ticks}'
        '<g class="chr"><line x1="0" y1="0" x2="0" y2="-9"/></g><g class="cmin"><line x1="0" y1="0" x2="0" y2="-14"/></g>'
        '<circle r="1.6" fill="#00a859"/></g>'
    )


def scene_connect(s, phase):
    if phase == "pre":
        time_door(s, 770, 152, 770, 18, spread=36, sway=14, dur=8, color=P["tva"], op=.52)
    else:
        sacred_timeline(s, 152, amp=6, branches=False, seed=8)


# ==================================================================== ABOUT
def about():
    s = Svg(
        1000, 600,
        "The variant behind the timeline — Profile Dossier",
        "TVA Variant Dossier card with role, organization, experience, education, and Sacred Timeline philosophy."
    )
    sky(s, [(0, "#020503"), (.55, "#07180f"), (1, "#102e1e")], glow=(500, 600, 600, 160, "#00a859", .34))
    cosmic_mist(s, 3, 10, 120, n=5, color="#0f3320", op=.7, dur=55)
    skyline(s, 600, [
        dict(fill="#0a1f14", hmin=120, hmax=300, wmin=30, wmax=80, win=.03, wo=.3, fog=("#133824", .6)),
        dict(fill="#05110b", hmin=80, hmax=190, wmin=34, wmax=90, win=.06, wo=.5),
    ], seed=77)
    arcane_motes(s, [MOTES_EMERALD, MOTES_GOLD], 71)
    lx, ly, lw, lh = 32, 32, 600, 536
    s.add(panel(lx, ly, lw, lh, fo=.84), brackets(lx, ly, lw, lh, c=P["gold"]))
    scan(s, lx, ly, lw, lh, dur=7, delay=2, color=P["emerald"])
    s.add(
        s.T("TVA FILE 001 // VARIANT DOSSIER", lx + 28, 72, MONOB, 14, P["tva"], ls=4),
        f'<circle cx="{lx + lw - 34}" cy="66" r="4" fill="{P["emerald"]}" class="blink" filter="url(#glowS)"/>',
        s.T("THE VARIANT BEHIND THE TIMELINE", lx + 26, 128, BEBAS, 48, gold_gradient(s, 90, 130, gid="c2"), ls=2),
    )
    kd = s.uid("dl")
    s.style(f"@keyframes {kd}{{from{{stroke-dashoffset:540}}to{{stroke-dashoffset:0}}}}.{kd}{{animation:{kd} 2.2s ease-out both}}")
    s.add(f'<path class="{kd}" d="M{lx + 28} 144H{lx + lw - 28}" stroke="{P["gold"]}" stroke-width="1.4" stroke-dasharray="540" opacity=".75"/>')
    paras = [
        "Hey, I'm YOUR NAME, a Data Science & AI builder who enjoys turning raw data streams "
        "into meaningful insights and practical intelligent systems.",
        "My work lives at the intersection of data science, machine learning, deep learning, and Generative AI. "
        "I enjoy exploring branches, experimenting with models, solving real-world problems, and making complex systems clear.",
        "I believe technology reaches its glorious purpose when knowledge is shared and ideas are put into action.",
    ]
    y = 178
    for p in paras:
        for ln in wrap(MONO, 15.6, p, lw - 56):
            s.add(s.T(ln, lx + 28, y, MONO, 15.6, P["mist"]))
            y += 23.5
        y += 13
    y += 12
    for i, q in enumerate(["Curiosity is the nexus.", "Data is the timeline.", "Innovation is the purpose."]):
        s.add(s.T(q, lx + 28, y + i * 30, SERIF, 27, P["gold2"]))

    # TVA TemPad ID card -------------------------------------------------
    cx0, cw = 664, 304
    s.add(panel(cx0, ly, cw, lh, fo=.88), brackets(cx0, ly, cw, lh, c=P["emerald"]))
    scan(s, cx0, ly, cw, lh, dur=6, delay=0, color=P["gold"], op=.16)
    s.add(s.T("TEMPAD // L-01", cx0 + 24, 72, MONOB, 14, P["emerald"], ls=4))
    rc = (cx0 + cw / 2, 158)
    sweep = "M0 0L64 0A64 64 0 0 1 49 41Z"
    s.df(
        '<linearGradient id="swp" x1="0" y1="0" x2="1" y2="0"><stop offset="0" stop-color="#00a859" stop-opacity="0"/>'
        '<stop offset="1" stop-color="#00a859" stop-opacity=".68"/></linearGradient>'
    )
    rings = "".join(f'<circle r="{r}" fill="none" stroke="#00a859" stroke-opacity="{.5 - i * .1:.2f}"/>' for i, r in enumerate([16, 32, 48, 64]))
    blips = "".join(
        f'<circle cx="{bx}" cy="{by}" r="2.6" fill="{P["gold2"]}" class="pulse" style="animation-delay:-{i * .8}s" filter="url(#glowS)"/>'
        for i, (bx, by) in enumerate([(-30, -22), (34, 10), (12, 44), (-8, 28)])
    )
    s.add(
        f'<g transform="translate({rc[0]} {rc[1]})">{rings}<line x1="-72" x2="72" y1="0" y2="0" stroke="#00a859" stroke-opacity=".3"/>'
        f'<line y1="-72" y2="72" x1="0" x2="0" stroke="#00a859" stroke-opacity=".3"/><g class="spin" style="animation-duration:5s">'
        f'<path d="{sweep}" fill="url(#swp)" transform="rotate(-30)"/></g>{blips}</g>'
    )
    fields = [
        ("ROLE", ["Data Science & AI"]),
        ("ORGANIZATION", ["Sacred Timeline", "Research Lab"]),
        ("EXPERIENCE", ["3+ Years"]),
        ("EDUCATION", ["BCA · Computer Science"]),
    ]
    y = 252
    for lab, vals in fields:
        s.add(s.T(lab, cx0 + 28, y, MONOB, 12.5, P["steel"], ls=3))
        for j, v in enumerate(vals):
            vs = 32
            while BEBAS.width(v, vs, 1.2) > cw - 56:
                vs -= 1
            s.add(s.T(v, cx0 + 28, y + 28 + j * 27, BEBAS, vs, P["white"], ls=1.2))
        y += 28 + 27 * (len(vals) - 1) + 30
    s.add(
        f'<rect x="{cx0 + 28}" y="{ly + lh - 52}" width="{cw - 56}" height="30" rx="3" fill="none" stroke="{P["gold"]}" stroke-opacity=".65"/>',
        f'<circle cx="{cx0 + 46}" cy="{ly + lh - 37}" r="4" fill="{P["emerald"]}" class="blink" filter="url(#glowS)"/>',
        s.T("STATUS: GLORIOUS PURPOSE", cx0 + 60, ly + lh - 32, MONOB, 11, P["gold2"], ls=1.3),
    )
    arcane_motes(s, [MOTES_TVA], 72)
    vignette(s)
    save("about.svg", s)


# =================================================================== ARSENAL
SKILLS = [
    ("PROGRAMMING & DATA", ["Python", "SQL", "NumPy", "Pandas", "Data Cleaning", "EDA", "Statistics", "Feature Engineering", "Data Analysis"]),
    ("MACHINE LEARNING", ["Scikit-learn", "XGBoost", "LightGBM", "CatBoost", "Regression", "Classification", "Clustering", "Model Evaluation", "Ensemble Learning", "Feature Selection"]),
    ("DEEP LEARNING & VISION", ["Neural Networks", "CNN", "RNN", "Computer Vision", "OpenCV", "Image Processing", "TensorFlow", "PyTorch", "Keras"]),
    ("GENERATIVE AI & LLMS", ["Generative AI", "LLMs", "RAG", "Agentic AI", "Prompt Engineering", "AI Agents", "LangChain", "LangGraph", "Multi-Agent Systems", "Hugging Face", "OpenAI", "Gemini", "FAISS", "ChromaDB"]),
    ("VISUALIZATION & BI", ["Power BI", "Microsoft Excel", "Matplotlib", "Seaborn", "Plotly", "Dashboards", "Business Intelligence"]),
    ("BUILD & DEPLOY", ["FastAPI", "Docker", "Streamlit", "Git & GitHub", "Jupyter Notebook", "VS Code", "MySQL"]),
]


def arsenal():
    fs, lh_, pw, ph, gx, gy, pad = 15.4, 24, 468, 224, 16, 16, 24
    s = Svg(
        1000, pad * 2 + ph * 3 + gy * 2,
        "Tech universe — skills by category",
        "Six TVA terminal panels: " + "; ".join(f"{t.title()}: {', '.join(k)}" for t, k in SKILLS) + "."
    )
    sky(s, [(0, "#020503"), (.6, "#07180f"), (1, "#0f2b1c")])
    skyline(s, s.h, [dict(fill="#0a1f14", hmin=140, hmax=330, wmin=34, wmax=90, win=.03, wo=.3, fog=("#133824", .6))], seed=12)
    arcane_motes(s, [MOTES_EMERALD, MOTES_GOLD], 81)
    accents = [P["emerald"], P["gold"], P["cyan"], P["tva"], P["emerald"], P["gold"]]
    for i, ((title, toks), ac) in enumerate(zip(SKILLS, accents)):
        x = pad + (i % 2) * (pw + gx)
        y = pad + (i // 2) * (ph + gy)
        s.add(panel(x, y, pw, ph, fo=.86), brackets(x, y, pw, ph, c=ac))
        scan(s, x, y, pw, ph, dur=6 + i * .7, delay=i * 1.3, color=ac, op=.14)
        s.add(
            s.T(title, x + 22, y + 42, BEBAS, 32, P["white"], ls=2.4),
            f'<g fill="{ac}">{eq(s, x + pw - 70, y + 38, n=5, bw=5, gap=3.5, hmax=22, color=ac, seed=i + 2)}</g>',
            f'<rect x="{x + 22}" y="{y + 56}" width="{pw - 44}" height="1" fill="{ac}" opacity=".42"/>',
        )
        yy = y + 84
        for line in wrap_tokens(MONO, fs, toks, pw - 44):
            items = []
            for j, t in enumerate(line):
                if j:
                    items.append((" · ", ac))
                items.append((t, P["mist"]))
            s.add(s.runs(items, x + 22, yy, MONO, fs))
            yy += lh_
        s.add(s.T("> _", x + 22, y + ph - 12, MONOB, 13, ac, ls=1).replace('<g ', '<g class="blink" ', 1))
    arcane_motes(s, [MOTES_TVA], 82)
    vignette(s)
    save("arsenal.svg", s)


# ============================================================== PROJECT CARDS
def card(fname, accent, tag, case, title, desc, tags, button, lab=False, link_title=""):
    W, H = 480, 392
    s = Svg(W, H, link_title or title, f"{tag}. {title}. {desc}")
    sky(s, [(0, "#020503"), (.7, "#07180f"), (1, "#102d1d")])
    cosmic_mist(s, len(title), 0, 70, n=3, color="#103622", op=.7, dur=40)
    skyline(s, H, [
        dict(fill="#0a1f14", hmin=60, hmax=140, wmin=26, wmax=60, win=.04, wo=.4, fog=("#133824", .5)),
        dict(fill="#05100a", hmin=36, hmax=84, wmin=30, wmax=70, win=.08, wo=.7),
    ], seed=len(desc))
    arcane_motes(s, [MOTES_EMERALD], 90 + len(title))
    s.add(
        panel(10, 10, W - 20, H - 20, fo=.84, stroke=accent, r=8).replace('stroke-width="1"', 'stroke-width="1" stroke-opacity=".48"'),
        brackets(10, 10, W - 20, H - 20, l=16, c=accent),
    )
    scan(s, 10, 10, W - 20, H - 20, dur=7, delay=len(title) % 5, color=accent, op=.12)
    s.add(
        s.T(tag, 32, 46, MONOB, 12.5, accent, ls=3.2),
        s.T(case, W - 32, 46, MONOB, 12.5, P["steel"], "end", ls=3),
        f'<rect x="32" y="58" width="{W - 64}" height="1" fill="{accent}" opacity=".38"/>',
    )
    maxw = W - 64
    size = 58
    while size > 30:
        lines = wrap(BEBAS, size, title, maxw, ls=1.5)
        if len(lines) <= 2 and all(BEBAS.width(l, size, 1.5) <= maxw for l in lines):
            break
        size -= 4
    y = 58 + size * .98
    for ln in lines:
        s.add(f'<g filter="url(#glowS)">{s.T(ln, 32, y, BEBAS, size, gold_gradient(s, y - size, y, gid=s.uid("cg")), ls=1.5)}</g>')
        y += size * .92
    last_base = y - size * .92
    y += 12
    for ln in wrap(MONO, 14.4, desc, maxw):
        s.add(s.T(ln, 32, y, MONO, 14.4, P["mist"]))
        y += 21
    by = H - 62
    if tags:
        tl = wrap_tokens(MONOB, 12, tags, maxw)
        ty = by - 20 - 17 * (len(tl) - 1)
        for line in tl:
            items = []
            for j, t_ in enumerate(line):
                if j:
                    items.append((" · ", P["steel"]))
                items.append((t_, accent))
            s.add(s.runs(items, 32, ty, MONOB, 12))
            ty += 17
    if lab:
        r0 = (392, last_base - size * .34)
        orbit = "".join(
            f'<g class="spin" style="animation-duration:{d}s"><ellipse rx="{rx}" ry="{ry}" fill="none" stroke="{accent}" stroke-opacity=".38" transform="rotate({rot})"/></g>'
            for d, rx, ry, rot in [(9, 34, 12, 0), (13, 34, 12, 60), (17, 34, 12, 120)]
        )
        dots = "".join(
            f'<g class="spin" style="animation-duration:{d}s;animation-delay:-{dl}s"><circle cx="{rx}" cy="0" r="3" fill="{accent}" filter="url(#glowS)"/></g>'
            for d, rx, dl in [(4, 30, 0), (6, 24, 2), (8, 36, 4)]
        )
        s.add(f'<g transform="translate({r0[0]} {r0[1]:.0f})">{orbit}<circle r="7" fill="{accent}" class="pulse" filter="url(#glow)"/>{dots}</g>')
        by_bar = y + 2
        s.add(f'<rect x="32" y="{by_bar:.0f}" width="{maxw}" height="6" rx="3" fill="#06120c" stroke="{accent}" stroke-opacity=".45"/>')
        k = s.uid("ld")
        s.style(f"@keyframes {k}{{0%{{width:8px}}60%{{width:{maxw - 4}px}}100%{{width:8px}}}}.{k}{{animation:{k} 4.5s ease-in-out infinite}}")
        s.add(f'<rect class="{k}" x="34" y="{by_bar + 2:.0f}" height="2" rx="1" fill="{accent}" filter="url(#glowS)"/>')
    s.add(chase_button(s, 32, by, 220 if not lab else 300, 40, accent, button, size=19, ls=2.6))
    arcane_motes(s, [MOTES_GOLD], 95)
    vignette(s)
    save(fname, s)


# ===================================================================== NEXT
def nxt():
    W, H = 1000, 400
    s = Svg(
        W, H,
        "What's next — MLOps, fine-tuning, multimodal AI, teaching",
        "Four temporal branches on the horizon: MLOps, fine-tuning, multimodal AI, and teaching."
    )
    sky(s, [(0, "#020503"), (.6, "#07180f"), (1, "#102d1d")])
    cosmic_mist(s, 5, 0, 110, n=5, color="#0f3320", op=.75, dur=52)
    k = temporal_surge(s, 14, 6, bolt_x=520, bolt_y=60, peak=.22, seed=14)
    skyline(s, H, [dict(fill="#0a1f14", hmin=120, hmax=260, wmin=34, wmax=90, win=.03, wo=.3, fog=("#133824", .6))], seed=33)
    arcane_motes(s, [MOTES_EMERALD, MOTES_GOLD], 101)
    pw, ph, gap, x0, y0 = 226, 286, 16, 24, 22
    items = [
        ("MLOPS", "Deployment, monitoring, and production workflows", P["emerald"]),
        ("FINE-TUNING", "LoRA, PEFT, and adapting open models to real tasks", P["gold"]),
        ("MULTIMODAL AI", "Vision and language models working together", P["cyan"]),
        ("TEACHING", "Turning projects into hands-on lessons and workshops", P["tva"]),
    ]
    for i, (t, d, ac) in enumerate(items):
        x = x0 + i * (pw + gap)
        cx, cy = x + pw / 2, y0 + 82
        s.add(panel(x, y0, pw, ph, fo=.86), brackets(x, y0, pw, ph, c=ac))
        scan(s, x, y0, pw, ph, dur=7, delay=i * 1.7, color=ac, op=.13)
        if i == 0:
            s.add(
                f'<g transform="translate({cx - 24} {cy - 6})"><g class="spin" style="animation-duration:10s">{gear(0, 0, 25, 10, 6, stroke=ac)}</g></g>'
                f'<g transform="translate({cx + 26} {cy + 12})"><g class="spinr" style="animation-duration:7.2s">{gear(0, 0, 17, 8, 5, stroke=ac)}</g></g>'
            )
        elif i == 1:
            cols = [[-36, 0, 36], [-54, -18, 18, 54], [-36, 0, 36]]
            xs = [-52, 0, 52]
            edges = "".join(f'<line x1="{xs[a]}" y1="{ya}" x2="{xs[a + 1]}" y2="{yb}"/>' for a in range(2) for ya in cols[a] for yb in cols[a + 1])
            nodes = "".join(f'<circle cx="{xs[a]}" cy="{y}" r="4.5" fill="#060e0a" stroke="{ac}" stroke-width="1.4"/>' for a in range(3) for y in cols[a])
            kk = s.uid("lr")
            s.style(f"@keyframes {kk}{{to{{stroke-dashoffset:-60}}}}.{kk}{{animation:{kk} 1.6s linear infinite}}")
            s.add(
                f'<g transform="translate({cx} {cy})"><g stroke="{ac}" stroke-opacity=".25">{edges}</g>'
                f'<path class="{kk}" d="M-52 -36L0 18L52 -36" fill="none" stroke="{ac}" stroke-width="2.2" stroke-dasharray="14 46" filter="url(#glowS)"/>{nodes}</g>'
            )
        elif i == 2:
            kk = s.uid("mm")
            s.style(f"@keyframes {kk}{{to{{stroke-dashoffset:-24}}}}.{kk}{{animation:{kk} 1s linear infinite}}")
            s.add(
                f'<g transform="translate({cx} {cy})"><rect x="-80" y="-30" width="50" height="40" rx="4" fill="none" stroke="{ac}" stroke-width="1.6"/>'
                f'<path d="M-76 6L-62 -12L-52 -2L-44 -9L-34 6" fill="none" stroke="{ac}" stroke-width="1.6"/><circle cx="-40" cy="-20" r="3.4" fill="{ac}"/>'
                f'<path class="{kk}" d="M-24 -10H24" stroke="{ac}" stroke-width="2" stroke-dasharray="8 4" filter="url(#glowS)"/>'
                f'<g fill="{ac}"><rect x="32" y="-30" width="48" height="4" rx="2"/><rect x="32" y="-18" width="40" height="4" rx="2" opacity=".8"/>'
                f'<rect x="32" y="-6" width="46" height="4" rx="2" opacity=".6"/><rect x="32" y="6" width="28" height="4" rx="2" opacity=".4"/></g>'
                f'<g transform="translate(0 38)"><path d="M-30 0Q0 -18 30 0Q0 18 -30 0Z" fill="none" stroke="{ac}" stroke-width="1.6"/>'
                f'<circle r="6" fill="{ac}" class="pulse"/></g></g>'
            )
        else:
            kk = s.uid("ch")
            s.style(f"@keyframes {kk}{{0%{{stroke-dashoffset:200}}55%,85%{{stroke-dashoffset:0}}100%{{stroke-dashoffset:-200}}}}.{kk}{{animation:{kk} 5s ease-in-out infinite}}")
            s.add(
                f'<g transform="translate({cx} {cy})"><rect x="-64" y="-44" width="128" height="80" rx="5" fill="#06120c" stroke="{ac}" stroke-width="1.6"/>'
                f'<path class="{kk}" d="M-50 20Q-30 -34 -6 -4T44 -28" fill="none" stroke="#f2fbf6" stroke-width="2.2" stroke-linecap="round" stroke-dasharray="200" filter="url(#glowS)"/>'
                f'<rect x="-30" y="36" width="60" height="4" rx="2" fill="{ac}" opacity=".7"/></g>'
            )
            s.add(s.T("f(x)", cx - 50, cy - 24, MONOB, 14, ac))
        s.add(
            s.T(t, x + 22, y0 + 178, BEBAS, 34, P["white"], ls=2.2),
            f'<rect x="{x + 22}" y="{y0 + 192}" width="{pw - 44}" height="1" fill="{ac}" opacity=".45"/>',
        )
        yy = y0 + 220
        for ln in wrap(MONO, 14.2, d, pw - 44):
            s.add(s.T(ln, x + 22, yy, MONO, 14.2, P["mist"]))
            yy += 21
    s.add(
        f'<g filter="url(#glowS)">{s.T("LEARN DEEPLY. BUILD BOLDLY. SHARE GENEROUSLY.", 500, 370, BEBAS, 36, gold_gradient(s, 344, 372, top="#fff4c2", mid="#d4af37", bot="#9c7a1c", gid="c3"), "middle", ls=6)}</g>'
    )
    arcane_motes(s, [MOTES_TVA], 102)
    flash(s, k)
    vignette(s)
    save("next.svg", s)


# =================================================================== CONNECT
def connect():
    s = Svg(
        1000, 400,
        "Let's connect",
        "TVA Time Door beam sweeping across the Sacred Timeline above the text: Building something meaningful in Data or AI? Let's connect, exchange ideas, and create."
    )
    sky(s, [(0, "#020503"), (.4, "#06140d"), (.8, "#102e1e")], glow=(500, 380, 600, 110, "#00a859", .42))
    cosmic_mist(s, 31, 10, 150, n=7, color="#0e2f1e", op=.85, dur=58)
    time_door(s, 500, 372, 500, 30, spread=72, sway=22, dur=10, color=P["tva"], op=.48)
    k = temporal_surge(s, 15, 9, bolt_x=170, bolt_y=190, peak=.24, seed=17)
    layers = [
        dict(fill="#0a1f14", hmin=70, hmax=170, wmin=26, wmax=64, win=.03, wo=.35, fog=("#133824", .55)),
        dict(fill="#06140d", hmin=50, hmax=130, wmin=30, wmax=72, win=.08, wo=.7),
        dict(fill="#030805", hmin=30, hmax=80, wmin=34, wmax=86, win=.14, wo=.95),
    ]
    skyline(s, 380, layers, seed=55)
    s.add('<rect y="380" width="1000" height="20" fill="#020503"/>')
    sacred_timeline(s, 380, amp=9, branches=True, seed=27)
    arcane_motes(s, [MOTES_EMERALD, MOTES_GOLD], 111)
    loki_crown(s, 500, 74, scale=0.55)
    shield(s, 500, 184, 430, 100, .64)
    lets = s.T("LET'S CONNECT", 500, 202, BEBAS, 114, gold_gradient(s, 110, 204, gid="c4"), "middle", ls=8)
    s.add(
        f'<g filter="url(#glowS)">{lets}</g>',
        s.T("Building something meaningful in Data or AI?", 500, 250, MONOB, 19, P["white"], "middle", ls=.8),
        s.T("Let's connect, exchange ideas, and create.", 500, 280, MONO, 19, P["gold2"], "middle", ls=.8),
    )
    arcane_motes(s, [MOTES_TVA], 112)
    flash(s, k)
    vignette(s)
    save("connect.svg", s)


# =================================================================== FOOTER
def footer():
    s = Svg(
        1000, 300,
        "Thanks for visiting my corner of the Sacred Timeline",
        "End of Time horizon with Ouroboros twin serpents, Sacred Timeline stream, and emerald motes."
    )
    sky(s, [(0, "#020503"), (.45, "#06140d"), (.75, "#102e1e")], glow=(500, 186, 600, 70, "#00a859", .38))
    cosmic_mist(s, 41, 0, 90, n=5, color="#0e2f1e", op=.85, dur=50)
    k = temporal_surge(s, 16, 12, bolt_x=820, bolt_y=130, peak=.22, seed=23)
    skyline(s, 186, [
        dict(fill="#0a1f14", hmin=50, hmax=120, wmin=26, wmax=64, win=.03, wo=.35, fog=("#133824", .55)),
        dict(fill="#06140d", hmin=34, hmax=90, wmin=30, wmax=72, win=.09, wo=.75),
        dict(fill="#030805", hmin=18, hmax=50, wmin=34, wmax=86, win=.15, wo=.95),
    ], seed=63)
    s.df('<linearGradient id="gnd" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#0b2418"/><stop offset=".3" stop-color="#06120c"/><stop offset="1" stop-color="#020503"/></linearGradient>')
    s.add('<rect y="186" width="1000" height="114" fill="url(#gnd)"/>', '<rect y="186" width="1000" height="1.2" fill="#d4af37" opacity=".45"/>')
    sacred_timeline(s, 186, amp=8, branches=False, seed=31)
    # Twin Ouroboros emblems flanking the footer horizon (no scepter in footer)
    ouroboros(s, 145, 224, r=32)
    ouroboros(s, 855, 224, r=32)
    arcane_motes(s, [MOTES_EMERALD, MOTES_GOLD], 121)
    shield(s, 500, 100, 440, 62, .62)
    s.add(
        s.T("Thanks for visiting my corner of the Sacred Timeline.", 500, 108, SERIF, 38, P["white"], "middle"),
        f'<rect x="380" y="130" width="240" height="1.4" fill="{P["gold"]}" opacity=".75" filter="url(#glowS)"/>',
        s.T("DESIGNED IN MARKDOWN · POWERED BY GLORIOUS PURPOSE", 500, 240, MONOB, 14, P["steel"], "middle", ls=4.2),
    )
    arcane_motes(s, [MOTES_TVA], 124)
    flash(s, k)
    vignette(s)
    save("footer.svg", s)


if __name__ == "__main__":
    hero()
    badges()
    button("btn-explore.svg", "EXPLORE MY WORK", P["emerald"], 360)
    button("btn-github.svg", "FOLLOW MY TIMELINE", P["gold"], 360)
    button("btn-projects.svg", "EXPLORE THE TVA LAB", P["tva"], 360)
    banner(1, "ABOUT", "The variant behind the timeline", scene_about)
    banner(2, "TECH UNIVERSE", "Tools are the medium / glorious purpose is the superpower", scene_tech)
    banner(3, "PROJECTS", "Branches in motion / experiments turned into built work", scene_projects)
    banner(4, "WHAT'S NEXT", "Learn deeply. Build boldly. Share generously.", scene_next)
    banner(5, "CONNECT", "Let's build something meaningful across the timeline", scene_connect)
    about()
    arsenal()
    card(
        "proj-one.svg", P["emerald"], "AI / ANOMALY", "NEXUS 001", "PROJECT ONE",
        "An intelligent project exploring structured evaluation, temporal anomaly detection, and AI-assisted workflows.",
        ["Structured evaluation", "Anomaly detection", "AI workflows"], "VIEW PROJECT"
    )
    card(
        "proj-two.svg", P["gold"], "RECOMMENDATION SYSTEM", "NEXUS 002", "PROJECT TWO",
        "A data-driven recommendation engine exploring intelligent matching, ranking logic, and automated insights.",
        ["Data analysis", "Smart matching", "Recommendation logic"], "VIEW PROJECT"
    )
    card(
        "proj-three.svg", P["tva"], "LLM AGENT", "NEXUS 003", "PROJECT THREE",
        "An LLM-powered screening and evaluation agent leveraging modern inference pipelines and structured reasoning.",
        ["LLM inference", "Automated screening", "Agentic reasoning"], "VIEW PROJECT"
    )
    card(
        "proj-lab.svg", P["cyan"], "IN THE TVA LAB", "NEXUS ???", "MORE VARIANTS LOADING...",
        "The lab is always active. Exploring new branches, testing architectures, and building practical AI systems.",
        None, "EXPLORE ALL REPOSITORIES", lab=True
    )
    nxt()
    connect()
    footer()
