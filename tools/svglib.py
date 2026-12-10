"""svglib — toolkit for building self-contained, animated, Loki & Sacred Timeline SVGs.

Everything is plain SVG + CSS keyframes + SMIL, so it animates inside a GitHub
README <img>. Text is converted to outlines (from open-license fonts) so it
looks identical on every device and needs no font loading.
"""
import html
import math
import os
import random

from fontTools.pens.svgPathPen import SVGPathPen
from fontTools.ttLib import TTFont

FONT_DIR = os.environ.get("FONT_DIR", os.path.join(os.path.dirname(os.path.abspath(__file__)), "fonts"))

PAL = dict(
    ink="#030705",
    night="#060e0a",
    mid="#0b1a12",
    slate="#13291d",
    line="#214632",
    steel="#8fb8a2",
    mist="#d4ede0",
    white="#f2fbf6",
    gold="#d4af37",
    gold2="#f7dc79",
    emerald="#00a859",
    emerald2="#2ea043",
    tva="#ff8c00",
    cyan="#3ee8b5",
)


class Font:
    def __init__(self, fid, fn):
        self.id = fid
        self.tt = TTFont(os.path.join(FONT_DIR, fn))
        self.gs = self.tt.getGlyphSet()
        self.cmap = self.tt.getBestCmap()
        self.upm = self.tt["head"].unitsPerEm
        self.hmtx = self.tt["hmtx"]
        self._d = {}

    def gname(self, ch):
        return self.cmap.get(ord(ch)) or self.cmap.get(ord("?"))

    def adv(self, ch):
        return self.hmtx[self.gname(ch)][0]

    def d(self, ch):
        if ch not in self._d:
            pen = SVGPathPen(self.gs, ntos=lambda v: str(int(round(v))))
            self.gs[self.gname(ch)].draw(pen)
            self._d[ch] = pen.getCommands()
        return self._d[ch]

    def width(self, s, size, ls=0):
        k = size / self.upm
        return sum(self.adv(c) for c in s) * k + ls * max(len(s) - 1, 0)


BEBAS = Font("b", "BebasNeue-Regular.ttf")
MONO = Font("c", "CourierPrime-Regular.ttf")
MONOB = Font("d", "CourierPrime-Bold.ttf")
SERIF = Font("q", "CormorantGaramond-Italic[wght].ttf")


def wrap(font, size, text, maxw, ls=0):
    lines, cur = [], ""
    for w in text.split():
        t = (cur + " " + w).strip()
        if font.width(t, size, ls) <= maxw or not cur:
            cur = t
        else:
            lines.append(cur)
            cur = w
    if cur:
        lines.append(cur)
    return lines


def wrap_tokens(font, size, tokens, maxw, sep=" · "):
    lines, cur = [], []
    for t in tokens:
        cand = sep.join(cur + [t])
        if font.width(cand, size) <= maxw or not cur:
            cur.append(t)
        else:
            lines.append(cur)
            cur = [t]
    if cur:
        lines.append(cur)
    return lines


class Svg:
    def __init__(self, w, h, title, desc="", radius=12):
        self.w, self.h, self.radius = w, h, radius
        self.title, self.desc = title, desc
        self.defs, self.css, self.body = [], [], []
        self.glyphs = {}
        self._n = 0
        common(self)

    def uid(self, p="a"):
        self._n += 1
        return f"{p}{self._n}"

    def add(self, *xs):
        self.body.extend(xs)

    def df(self, *xs):
        self.defs.extend(xs)

    def style(self, x):
        self.css.append(x)

    def T(self, s, x, y, font, size, fill, anchor="start", ls=0, attrs=""):
        k = size / font.upm
        lsu = ls / k
        advs = [font.adv(c) for c in s]
        total = sum(advs) + lsu * max(len(s) - 1, 0)
        x0 = x - (total * k if anchor == "end" else total * k / 2 if anchor == "middle" else 0)
        parts, cur = [], 0.0
        for c, a in zip(s, advs):
            if c != " ":
                gid = f"{font.id}{ord(c):x}"
                if gid not in self.glyphs:
                    self.glyphs[gid] = font.d(c)
                parts.append(f'<use xlink:href="#{gid}" x="{cur:.0f}"/>')
            cur += a + lsu
        return (f'<g transform="translate({x0:.1f} {y:.1f}) scale({k:.5f} {-k:.5f})" fill="{fill}" {attrs}>'
                + "".join(parts) + "</g>")

    def runs(self, items, x, y, font, size, ls=0):
        out, cx = [], x
        for text, fill in items:
            out.append(self.T(text, cx, y, font, size, fill, ls=ls))
            cx += font.width(text, size, ls) + ls
        return "".join(out)

    def render(self):
        defs = "".join(f'<path id="{i}" d="{d}"/>' for i, d in self.glyphs.items()) + "".join(self.defs)
        css = "".join(self.css) + "@media (prefers-reduced-motion:reduce){*{animation:none!important}}"
        clip = f'<clipPath id="frame"><rect width="{self.w}" height="{self.h}" rx="{self.radius}"/></clipPath>'
        return (
            f'<svg xmlns="http://www.w3.org/2000/svg" xmlns:xlink="http://www.w3.org/1999/xlink" '
            f'viewBox="0 0 {self.w} {self.h}" width="{self.w}" height="{self.h}" role="img" aria-labelledby="t d">'
            f'<title id="t">{html.escape(self.title)}</title><desc id="d">{html.escape(self.desc)}</desc>'
            f"<defs>{clip}{defs}</defs><style>{css}</style>"
            f'<g clip-path="url(#frame)">{"".join(self.body)}</g></svg>'
        )


def common(s):
    s.df(
        '<filter id="glow" x="-60%" y="-60%" width="220%" height="220%"><feGaussianBlur stdDeviation="3.4" result="b"/>'
        '<feMerge><feMergeNode in="b"/><feMergeNode in="SourceGraphic"/></feMerge></filter>',
        '<filter id="glowS" x="-60%" y="-60%" width="220%" height="220%"><feGaussianBlur stdDeviation="1.7" result="b"/>'
        '<feMerge><feMergeNode in="b"/><feMergeNode in="SourceGraphic"/></feMerge></filter>',
        '<filter id="blur2" x="-20%" y="-20%" width="140%" height="140%"><feGaussianBlur stdDeviation="2"/></filter>',
        '<filter id="blur6" x="-30%" y="-30%" width="160%" height="160%"><feGaussianBlur stdDeviation="6"/></filter>',
        '<radialGradient id="vig" cx="50%" cy="48%" r="75%"><stop offset=".55" stop-color="#000" stop-opacity="0"/>'
        '<stop offset="1" stop-color="#000" stop-opacity=".68"/></radialGradient>',
    )
    s.style(
        "@keyframes blink{50%{opacity:0}}.blink{animation:blink 1s steps(1) infinite}"
        "@keyframes eq{from{transform:scaleY(.18)}to{transform:scaleY(1)}}"
        ".eq{transform-box:fill-box;transform-origin:50% 100%;animation:eq 1s ease-in-out infinite alternate}"
        "@keyframes pulse{0%,100%{opacity:.28}50%{opacity:1}}.pulse{animation:pulse 2.4s ease-in-out infinite}"
        "@keyframes spin{to{transform:rotate(360deg)}}.spin{animation:spin 9s linear infinite}"
        "@keyframes spinr{to{transform:rotate(-360deg)}}.spinr{animation:spinr 6s linear infinite}"
        "@keyframes floaty{0%,100%{transform:translateY(-4px)}50%{transform:translateY(4px)}}.floaty{animation:floaty 4.2s ease-in-out infinite}"
        "@keyframes wf1{0%,100%{opacity:1}46%{opacity:1}48%{opacity:.15}50%{opacity:1}}.wf1{animation:wf1 7s linear infinite}"
        "@keyframes wf2{0%,100%{opacity:1}30%{opacity:1}31%{opacity:.1}33%{opacity:1}70%{opacity:1}71%{opacity:0}74%{opacity:1}}"
        ".wf2{animation:wf2 5.3s linear infinite}"
        "@keyframes wf3{0%,55%{opacity:1}56%,70%{opacity:0}71%,100%{opacity:1}}.wf3{animation:wf3 13s linear infinite}"
    )


def vignette(s):
    s.add(f'<rect width="{s.w}" height="{s.h}" fill="url(#vig)"/>')


# ---------------------------------------------------------------- sky & cosmic mist
def sky(s, stops, glow=None):
    st = "".join(f'<stop offset="{o}" stop-color="{c}"/>' for o, c in stops)
    s.df(f'<linearGradient id="sky" x1="0" y1="0" x2="0" y2="1">{st}</linearGradient>')
    s.add(f'<rect width="{s.w}" height="{s.h}" fill="url(#sky)"/>')
    if glow:
        cx, cy, rx, ry, col, op = glow
        s.df(f'<radialGradient id="hz"><stop offset="0" stop-color="{col}" stop-opacity="{op}"/>'
             f'<stop offset="1" stop-color="{col}" stop-opacity="0"/></radialGradient>')
        s.add(f'<ellipse cx="{cx}" cy="{cy}" rx="{rx}" ry="{ry}" fill="url(#hz)"/>')


def cosmic_mist(s, seed, y0, y1, n=6, color="#0e2c1d", op=.8, amp=60, dur=50, blur=12):
    r = random.Random(seed)
    gid = s.uid("cm")
    parts = []
    for _ in range(n):
        cx, cy = r.uniform(-40, s.w + 40), r.uniform(y0, y1)
        for _ in range(r.randint(3, 5)):
            parts.append(f'<ellipse cx="{cx + r.uniform(-80, 80):.0f}" cy="{cy + r.uniform(-8, 8):.0f}" '
                         f'rx="{r.uniform(60, 145):.0f}" ry="{r.uniform(10, 24):.0f}"/>')
    s.df(f'<filter id="{gid}f" x="-10%" y="-80%" width="120%" height="260%"><feGaussianBlur stdDeviation="{blur}"/></filter>')
    s.style(f"@keyframes {gid}k{{from{{transform:translateX({-amp}px)}}to{{transform:translateX({amp}px)}}}}"
            f".{gid}c{{animation:{gid}k {dur}s ease-in-out infinite alternate}}")
    s.add(f'<g class="{gid}c"><g filter="url(#{gid}f)" fill="{color}" opacity="{op}">{"".join(parts)}</g></g>')


# ---------------------------------------------------------------- sacred timeline & branches
def sacred_timeline(s, y_mid, amp=16, branches=True, seed=11):
    """Animated Sacred Timeline core stream + branching Nexus redline strands."""
    r = random.Random(seed)
    w = s.w
    # Main golden-emerald timeline wave
    pts = []
    for x in range(0, w + 40, 40):
        dy = math.sin(x * 0.011) * amp + math.cos(x * 0.005) * (amp * 0.5)
        pts.append((x, y_mid + dy))
    d_main = "M" + " ".join(f"{x},{y:.1f}" for x, y in pts)
    k = s.uid("tl")
    s.style(
        f"@keyframes {k}flow{{to{{stroke-dashoffset:-160}}}}.{k}flow{{animation:{k}flow 4.5s linear infinite}}"
        f"@keyframes {k}br{{0%,100%{{opacity:.22;stroke-dashoffset:220}}50%{{opacity:.92;stroke-dashoffset:0}}}}"
        f".{k}br{{animation:{k}br 6.5s ease-in-out infinite}}"
    )
    # Soft outer emerald aura + crisp golden core
    s.add(
        f'<path d="{d_main}" fill="none" stroke="{PAL["emerald"]}" stroke-width="6" opacity=".28" filter="url(#blur2)"/>',
        f'<path d="{d_main}" fill="none" stroke="{PAL["gold"]}" stroke-width="1.6" opacity=".82"/>',
        f'<path class="{k}flow" d="{d_main}" fill="none" stroke="{PAL["gold2"]}" stroke-width="2.4" stroke-dasharray="28 132" filter="url(#glowS)"/>',
    )
    if branches:
        for i in range(6):
            bx = r.uniform(90, w - 140)
            by = y_mid + math.sin(bx * 0.011) * amp
            up = -1 if i % 2 == 0 else 1
            ex = bx + r.uniform(110, 210)
            ey = by + up * r.uniform(34, 78)
            cx1 = bx + (ex - bx) * 0.35
            cy1 = by + up * 6
            cx2 = bx + (ex - bx) * 0.7
            cy2 = ey - up * 8
            col = PAL["tva"] if i % 2 == 0 else PAL["emerald2"]
            delay = r.uniform(0, 5)
            bd = f"M{bx:.1f},{by:.1f} C{cx1:.1f},{cy1:.1f} {cx2:.1f},{cy2:.1f} {ex:.1f},{ey:.1f}"
            s.add(
                f'<path class="{k}br" style="animation-delay:-{delay:.1f}s" d="{bd}" fill="none" stroke="{col}" '
                f'stroke-width="1.5" stroke-dasharray="220" filter="url(#glowS)"/>',
                f'<circle cx="{bx:.1f}" cy="{by:.1f}" r="2.6" fill="{PAL["gold2"]}" class="pulse" style="animation-delay:-{delay:.1f}s"/>',
            )


# ---------------------------------------------------------------- loki horned crown & scepter
def loki_crown(s, cx, cy, scale=1.0):
    """Iconic curved horned crown emblem in metallic gold with subtle emerald aura."""
    k = s.uid("cr")
    s.df(
        f'<linearGradient id="{k}g" x1="0" y1="0" x2="1" y2="1">'
        f'<stop offset="0" stop-color="#f7dc79"/><stop offset=".5" stop-color="#d4af37"/><stop offset="1" stop-color="#8c6b14"/></linearGradient>'
    )
    # Symmetrical swept horns + brow plate
    horns = (
        "M-54,8 L-34,-4 L-16,4 L0,-6 L16,4 L34,-4 L54,8 L46,16 L24,9 L0,14 L-24,9 L-46,16 Z "
        "M-36,-2 C-58,-28 -64,-68 -34,-94 C-46,-66 -42,-36 -22,-6 Z "
        "M36,-2 C58,-28 64,-68 34,-94 C46,-66 42,-36 22,-6 Z"
    )
    s.add(
        f'<g transform="translate({cx} {cy}) scale({scale})" class="floaty">'
        f'<ellipse cx="0" cy="-24" rx="52" ry="34" fill="{PAL["emerald"]}" opacity=".16" filter="url(#blur6)"/>'
        f'<path d="{horns}" fill="url(#{k}g)" stroke="#fff3b8" stroke-width=".8" filter="url(#glowS)"/>'
        f'</g>'
    )


def chitauri_scepter(s, cx, cy, scale=1.0, tilt=-18):
    """Loki's Chitauri Scepter with pulsing Tesseract/Mind-Stone core and curved blades."""
    k = s.uid("sc")
    s.df(
        f'<radialGradient id="{k}orb"><stop offset="0" stop-color="#eafff5"/>'
        f'<stop offset=".45" stop-color="#00e676"/><stop offset="1" stop-color="#00a859" stop-opacity="0"/></radialGradient>'
    )
    s.add(
        f'<g transform="translate({cx} {cy}) rotate({tilt}) scale({scale})" class="floaty">'
        # Staff shaft
        f'<rect x="-2.4" y="-32" width="4.8" height="128" rx="2" fill="{PAL["gold"]}"/>'
        f'<rect x="-1" y="-32" width="2" height="128" fill="{PAL["gold2"]}" opacity=".7"/>'
        # Curved twin scepter blades cradling the gem
        f'<path d="M-4,-28 C-28,-36 -34,-68 -14,-86 C-22,-64 -16,-44 -3,-36 Z" fill="{PAL["gold"]}" stroke="{PAL["gold2"]}" stroke-width=".7"/>'
        f'<path d="M4,-28 C28,-36 34,-68 14,-86 C22,-64 16,-44 3,-36 Z" fill="{PAL["gold"]}" stroke="{PAL["gold2"]}" stroke-width=".7"/>'
        f'<path d="M0,-88 L-6,-68 L0,-62 L6,-68 Z" fill="{PAL["gold2"]}"/>'
        # Glowing emerald-cyan core orb
        f'<circle cx="0" cy="-52" r="22" fill="url(#{k}orb)" class="pulse"/>'
        f'<circle cx="0" cy="-52" r="8.5" fill="#7dffb3" stroke="#ffffff" stroke-width="1.2" filter="url(#glow)"/>'
        f'</g>'
    )


# ---------------------------------------------------------------- citadel & skyline
WIN_COLORS = ["#00e676", "#f7dc79", "#ff8c00"]
WIN_W = [.52, .34, .14]


def _building(r, x, bw, bh, base, kind, beacons):
    top = base - bh
    cx = x + bw / 2
    d = f"M{x:.0f} {base}V{top:.0f}"
    extra = ""
    if kind == "flat":
        d += f"H{x + bw:.0f}"
    elif kind == "step":
        ins, st = bw * r.uniform(.14, .28), bh * r.uniform(.08, .18)
        d += f"H{x + ins:.0f}V{top - st:.0f}H{x + bw - ins:.0f}V{top:.0f}H{x + bw:.0f}"
    elif kind == "spire":
        tw = bw * r.uniform(.3, .5)
        tx = cx - tw / 2
        th, sp = bh * r.uniform(.12, .22), bh * r.uniform(.3, .55)
        d += f"H{tx:.0f}V{top - th:.0f}L{cx:.0f} {top - th - sp:.0f}L{tx + tw:.0f} {top - th:.0f}V{top:.0f}H{x + bw:.0f}"
    elif kind == "citadel":
        # Asgardian / Citadel stepped obelisk spire
        w1, w2 = bw * 0.65, bw * 0.28
        d += (f"H{cx - w1 / 2:.0f}V{top - bh * .16:.0f}H{cx - w2 / 2:.0f}V{top - bh * .34:.0f}"
              f"L{cx:.0f} {top - bh * .52:.0f}L{cx + w2 / 2:.0f} {top - bh * .34:.0f}V{top - bh * .16:.0f}"
              f"H{cx + w1 / 2:.0f}V{top:.0f}H{x + bw:.0f}")
    else:
        d += f"H{x + bw:.0f}"
        h = r.uniform(16, 30)
        extra = f"M{cx - .8:.1f} {top:.0f}V{top - h:.0f}h1.6V{top:.0f}z"
        beacons.append((cx, top - h))
    return d + f"V{base}Z" + extra


def skyline(s, base, layers, seed, beacons=None):
    r = random.Random(seed)
    beacons = beacons if beacons is not None else []
    for L in layers:
        d, wins, x = [], {}, -20
        kinds = L.get("kinds", ["flat", "step", "spire", "citadel", "antenna"])
        kw = L.get("kw", [3, 3, 2, 2, 1])
        while x < s.w + 20:
            bw, bh = r.uniform(L["wmin"], L["wmax"]), r.uniform(L["hmin"], L["hmax"])
            kind = r.choices(kinds, kw)[0]
            d.append(_building(r, x, bw, bh, base, kind, beacons))
            p = L.get("win", 0)
            if p:
                top = base - bh
                for ci in range(int((bw - 8) // 9)):
                    for ri in range(int((bh - 16) // 12)):
                        if r.random() < p:
                            col = r.choices(WIN_COLORS, WIN_W)[0]
                            cls = r.choices(["", "wf1", "wf2", "wf3"], [.72, .1, .1, .08])[0]
                            wins.setdefault((col, cls), []).append(
                                f"M{x + 5 + ci * 9:.0f} {top + 8 + ri * 12:.0f}h3v5h-3z")
            x += bw + r.uniform(L.get("g0", -4), L.get("g1", 6))
        s.add(f'<path d="{"".join(d)}" fill="{L["fill"]}"/>')
        wo = L.get("wo", .9)
        for (col, cls), segs in wins.items():
            delay = f' style="animation-delay:-{r.uniform(0, 9):.1f}s"' if cls else ""
            s.add(f'<path d="{"".join(segs)}" fill="{col}" opacity="{wo}"'
                  f'{(" class=%s" % chr(34) + cls + chr(34)) if cls else ""}{delay}/>')
        if L.get("fog"):
            fc, fo = L["fog"]
            gid = s.uid("fog")
            top = base - L["hmax"] * 1.7
            s.df(f'<linearGradient id="{gid}" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="{fc}" stop-opacity="0"/>'
                 f'<stop offset="1" stop-color="{fc}" stop-opacity="{fo}"/></linearGradient>')
            s.add(f'<rect x="0" y="{top:.0f}" width="{s.w}" height="{base - top:.0f}" fill="url(#{gid})"/>')
    for i, (bx, by) in enumerate(beacons):
        s.add(f'<circle cx="{bx:.0f}" cy="{by:.0f}" r="1.9" fill="{PAL["emerald"]}" class="pulse" '
              f'style="animation-delay:-{i * .7:.1f}s;animation-duration:1.8s" filter="url(#glowS)"/>')
    return beacons


# ------------------------------------------------------------------ arcane motes & sparks
def arcane_motes(s, layers, seed, tag="mt"):
    """Drifting emerald & gold temporal sparks rising across the dark canvas."""
    r = random.Random(seed)
    th, w = s.h, s.w
    out = []
    for cnt, r0, r1, op, dur, col, drift in layers:
        gid = s.uid(tag)
        dur = max(dur * th / 470, 2.5)
        n = max(int(cnt * (th / 470)), 8)
        circles = []
        for _ in range(n):
            cx, cy = r.uniform(10, w - 10), r.uniform(10, th - 10)
            rad = r.uniform(r0, r1)
            circles.append(f'<circle cx="{cx:.1f}" cy="{cy:.1f}" r="{rad:.1f}"/>')
        s.df(f'<g id="{gid}" fill="{col}" opacity="{op}">{"".join(circles)}</g>')
        s.style(
            f"@keyframes {gid}k{{0%{{transform:translate(0px,0px)}}50%{{transform:translate({drift:.1f}px,{-th * .5:.1f}px)}}100%{{transform:translate(0px,{-th:.1f}px)}}}}"
            f".{gid}c{{animation:{gid}k {dur:.1f}s linear infinite;animation-delay:-{r.uniform(0, dur):.2f}s}}"
        )
        out.append(f'<g class="{gid}c"><use xlink:href="#{gid}"/><use xlink:href="#{gid}" transform="translate(0 {th})"/></g>')
    s.add("".join(out))


MOTES_EMERALD = (34, 1.0, 2.3, .55, 11.0, "#00e676", 18)
MOTES_GOLD = (22, 1.1, 2.5, .50, 14.0, "#f7dc79", -16)
MOTES_TVA = (14, 0.9, 1.9, .45, 9.5, "#ff8c00", 12)


# ------------------------------------------------------------------ temporal surge (lightning)
def temporal_surge(s, dur, phase, bolt_x=None, bolt_y=None, peak=.26, seed=1):
    k = s.uid("ts")
    s.style(
        f"@keyframes {k}{{0%,60%,64.5%,100%{{opacity:0}}61%{{opacity:{peak}}}61.7%{{opacity:.04}}"
        f"62.6%{{opacity:{peak * 1.4:.2f}}}64%{{opacity:.05}}}}"
        f"@keyframes {k}b{{0%,60.5%,64.5%,100%{{opacity:0}}61%{{opacity:1}}61.7%{{opacity:.12}}62.6%{{opacity:1}}64%{{opacity:.08}}}}"
        f".{k}{{animation:{k} {dur}s linear infinite;animation-delay:-{phase}s}}"
        f".{k}b{{animation:{k}b {dur}s linear infinite;animation-delay:-{phase}s}}"
    )
    if bolt_x is not None:
        r = random.Random(seed)
        x, y, pts = bolt_x, 0, [(bolt_x, 0)]
        while y < bolt_y:
            y += r.uniform(10, 22)
            x += r.uniform(-16, 16)
            pts.append((x, y))
        d = "M" + "L".join(f"{px:.0f} {py:.0f}" for px, py in pts)
        bi = r.randint(2, max(len(pts) - 3, 2))
        bx, by = pts[bi]
        dirn = r.choice([-1, 1])
        d += f"M{bx:.0f} {by:.0f}"
        for _ in range(4):
            bx += dirn * r.uniform(6, 18)
            by += r.uniform(8, 16)
            d += f"L{bx:.0f} {by:.0f}"
        s.add(f'<path class="{k}b" d="{d}" stroke="{PAL["emerald"]}" stroke-width="2.1" fill="none" stroke-linejoin="round" '
              f'filter="url(#glow)"/>')
    return k


def flash(s, k, color="#19ff8c"):
    s.add(f'<rect class="{k}" width="{s.w}" height="{s.h}" fill="{color}"/>')


# ------------------------------------------------------------------ time door / portal beacon
def time_door(s, sx, sy, tx, ty, spread=44, sway=4, dur=9, color="#ff8c00", op=.48):
    gid = s.uid("td")
    s.df(
        f'<linearGradient id="{gid}" gradientUnits="userSpaceOnUse" x1="{sx}" y1="{sy}" x2="{tx}" y2="{ty}">'
        f'<stop offset="0" stop-color="{color}" stop-opacity="{op}"/><stop offset="1" stop-color="{color}" stop-opacity="{op * .2:.2f}"/></linearGradient>',
        f'<radialGradient id="{gid}s"><stop offset="0" stop-color="{color}" stop-opacity="{min(op + .25, .9):.2f}"/>'
        f'<stop offset="1" stop-color="{color}" stop-opacity="0"/></radialGradient>'
    )
    s.style(
        f"@keyframes {gid}k{{from{{transform:rotate({-sway}deg)}}to{{transform:rotate({sway}deg)}}}}"
        f".{gid}c{{transform-origin:{sx}px {sy}px;animation:{gid}k {dur}s ease-in-out infinite alternate}}"
    )
    s.add(
        f'<g class="{gid}c" filter="url(#blur2)"><polygon points="{sx - 4},{sy} {sx + 4},{sy} {tx + spread},{ty} {tx - spread},{ty}" '
        f'fill="url(#{gid})"/><ellipse cx="{tx}" cy="{ty}" rx="{spread * 1.25:.0f}" ry="{spread * .38:.0f}" fill="url(#{gid}s)"/></g>'
    )


# ------------------------------------------------------------------ ouroboros (footer emblem)
def ouroboros(s, cx, cy, r=38):
    """Twin intertwined emerald & gold Ouroboros serpents — continuous cycle without the scepter."""
    k = s.uid("ob")
    s.style(
        f"@keyframes {k}rot{{to{{transform:rotate(360deg)}}}}.{k}rot{{animation:{k}rot 24s linear infinite}}"
        f"@keyframes {k}rev{{to{{transform:rotate(-360deg)}}}}.{k}rev{{animation:{k}rev 18s linear infinite}}"
    )
    s.add(
        f'<g transform="translate({cx} {cy})">'
        f'<circle r="{r + 8}" fill="none" stroke="{PAL["gold"]}" stroke-opacity=".22" stroke-width="1" stroke-dasharray="6 6"/>'
        f'<g class="{k}rot">'
        f'<circle r="{r}" fill="none" stroke="{PAL["emerald"]}" stroke-width="3.2" stroke-dasharray="{r * 4.4:.1f} {r * 1.8:.1f}" filter="url(#glowS)"/>'
        f'<polygon points="{r},-5 {r + 7},4 {r - 5},4" fill="{PAL["emerald"]}"/>'
        f'</g>'
        f'<g class="{k}rev">'
        f'<circle r="{r - 7}" fill="none" stroke="{PAL["gold"]}" stroke-width="2.4" stroke-dasharray="{(r - 7) * 4.2:.1f} {(r - 7) * 2.0:.1f}" filter="url(#glowS)"/>'
        f'<polygon points="{-(r - 7)},5 {-(r - 7) - 6},-4 {-(r - 7) + 5},-4" fill="{PAL["gold2"]}"/>'
        f'</g>'
        f'<circle r="4" fill="{PAL["gold2"]}" class="pulse"/>'
        f'</g>'
    )


# ------------------------------------------------------------------ HUD helpers
def panel(x, y, w, h, fill="#060e0a", fo=.84, stroke="#214632", r=6):
    return (f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="{r}" fill="{fill}" fill-opacity="{fo}" '
            f'stroke="{stroke}" stroke-width="1"/>')


def brackets(x, y, w, h, l=12, c="#d4af37", sw=1.6):
    return (f'<path d="M{x} {y + l}V{y}H{x + l}M{x + w - l} {y}H{x + w}V{y + l}M{x + w} {y + h - l}V{y + h}H{x + w - l}'
            f'M{x + l} {y + h}H{x}V{y + h - l}" fill="none" stroke="{c}" stroke-width="{sw}" stroke-linecap="square"/>')


def scan(s, x, y, w, h, dur=5, delay=0, color="#00a859", op=.2):
    cid, gid, k = s.uid("sc"), s.uid("sg"), s.uid("sk")
    s.df(
        f'<clipPath id="{cid}"><rect x="{x}" y="{y}" width="{w}" height="{h}" rx="6"/></clipPath>',
        f'<linearGradient id="{gid}" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="{color}" stop-opacity="0"/>'
        f'<stop offset=".5" stop-color="{color}" stop-opacity="{op}"/><stop offset="1" stop-color="{color}" stop-opacity="0"/></linearGradient>'
    )
    s.style(
        f"@keyframes {k}{{from{{transform:translateY({-60}px)}}to{{transform:translateY({h}px)}}}}"
        f".{k}{{animation:{k} {dur}s linear infinite;animation-delay:-{delay}s}}"
    )
    s.add(f'<g clip-path="url(#{cid})"><rect class="{k}" x="{x}" y="{y}" width="{w}" height="60" fill="url(#{gid})"/></g>')


def eq(s, x, y, n=5, bw=4, gap=3, hmax=18, color="#d4af37", seed=3):
    r = random.Random(seed)
    out = []
    for i in range(n):
        hh = r.uniform(.5, 1) * hmax
        out.append(f'<rect class="eq" x="{x + i * (bw + gap)}" y="{y - hh:.1f}" width="{bw}" height="{hh:.1f}" fill="{color}" '
                   f'style="animation-duration:{r.uniform(.6, 1.3):.2f}s;animation-delay:-{r.uniform(0, 1):.2f}s"/>')
    return "".join(out)


def gear(cx, cy, r, teeth, tooth=5, fill="#13291d", stroke="#8fb8a2", hole="#060e0a"):
    pts, step = [], 2 * math.pi / teeth
    for i in range(teeth):
        a = i * step
        for da, rr in ((-.34, r), (-.2, r + tooth), (.2, r + tooth), (.34, r)):
            pts.append(f"{cx + rr * math.cos(a + da * step * 1.4):.1f},{cy + rr * math.sin(a + da * step * 1.4):.1f}")
    return (f'<polygon points="{" ".join(pts)}" fill="{fill}" stroke="{stroke}" stroke-width="1.4" stroke-linejoin="round"/>'
            f'<circle cx="{cx}" cy="{cy}" r="{r * .36:.1f}" fill="{hole}" stroke="{stroke}" stroke-width="1.2"/>')
