#!/usr/bin/env python3
"""Generative abstract art for the GitHub profile README.

Every piece is computed here (Perlin flow fields, moiré, refraction, orbits,
waves) and baked into SVG + SMIL/CSS, since GitHub shows README SVGs as <img>
with no JS. Base attributes always form a finished still frame, so renderers
that ignore animation still show complete art.

    python3 scripts/art.py
"""
import base64
import math
import os
import random

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
ASSETS = os.path.join(ROOT, "assets")
random.seed(23)
TAU = math.tau

SERIF = "'Iowan Old Style', 'Palatino Linotype', Palatino, 'Book Antiqua', Georgia, serif"
MONO = "ui-monospace, SFMono-Regular, 'SF Mono', Menlo, Consolas, monospace"

INK, INK2 = "#07070c", "#0d0c14"
IVORY, MUTED, FAINT = "#f3ece0", "#a39d94", "#6b665f"
CORAL, PEACH, ROSE = "#ff6b5b", "#ffb38a", "#f28fb0"
LILAC, TEAL, GOLD = "#b39cff", "#5eead4", "#e9c46a"


def f(x):
    return str(int(round(x))) if abs(x - round(x)) < 0.05 else f"{x:.1f}"


def clamp(x, lo=0.0, hi=1.0):
    return max(lo, min(hi, x))


def mix(a, b, t):
    a = [int(a[i:i + 2], 16) for i in (1, 3, 5)]
    b = [int(b[i:i + 2], 16) for i in (1, 3, 5)]
    t = clamp(t)
    return "#" + "".join(f"{round(x + (y - x) * t):02x}" for x, y in zip(a, b))


# ---------------------------------------------------------------- Perlin noise
_p = list(range(256))
random.shuffle(_p)
_p += _p


def _fade(t):
    return t * t * t * (t * (t * 6 - 15) + 10)


def _grad(h, x, y):
    a = (h & 7) * TAU / 8
    return math.cos(a) * x + math.sin(a) * y


def noise(x, y):
    xi, yi = int(math.floor(x)) & 255, int(math.floor(y)) & 255
    xf, yf = x - math.floor(x), y - math.floor(y)
    u, v = _fade(xf), _fade(yf)
    aa, ab = _p[_p[xi] + yi], _p[_p[xi] + yi + 1]
    ba, bb = _p[_p[xi + 1] + yi], _p[_p[xi + 1] + yi + 1]
    x1 = _grad(aa, xf, yf) + u * (_grad(ba, xf - 1, yf) - _grad(aa, xf, yf))
    x2 = _grad(ab, xf, yf - 1) + u * (_grad(bb, xf - 1, yf - 1) - _grad(ab, xf, yf - 1))
    return x1 + v * (x2 - x1)


def fbm(x, y):
    return noise(x, y) + 0.5 * noise(x * 2.03 + 17, y * 2.03 + 9)


def head(W, H, title, desc, extra_style=""):
    return f"""<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" width="{W}" height="{H}" role="img" aria-labelledby="t d">
  <title id="t">{title}</title>
  <desc id="d">{desc}</desc>
  <style>
    .serif {{ font-family: {SERIF}; }}
    .mono {{ font-family: {MONO}; }}
    .fade {{ animation: fade 2.4s ease both; }}
    .rise {{ animation: rise 1.6s cubic-bezier(.2,.7,.2,1) both; }}
    @keyframes fade {{ from {{ opacity: 0 }} to {{ opacity: 1 }} }}
    @keyframes rise {{ from {{ opacity: 0; transform: translateY(14px) }} to {{ opacity: 1; transform: none }} }}
    {extra_style}
    @media (prefers-reduced-motion: reduce) {{ * {{ animation: none !important; }} }}
  </style>"""


def common_defs(W, H):
    return f"""
    <filter id="grain" x="0" y="0" width="100%" height="100%">
      <feTurbulence type="fractalNoise" baseFrequency=".9" numOctaves="2" stitchTiles="stitch" result="n"/>
      <feColorMatrix in="n" values="0 0 0 0 1  0 0 0 0 .97  0 0 0 0 .92  0 0 0 .075 0"/>
    </filter>
    <radialGradient id="vignette" cx=".5" cy=".5" r=".75">
      <stop offset=".55" stop-color="#000" stop-opacity="0"/><stop offset="1" stop-color="#000" stop-opacity=".65"/>
    </radialGradient>
    <clipPath id="frame"><rect width="{W}" height="{H}" rx="18"/></clipPath>
    <filter id="soft" x="-50%" y="-50%" width="200%" height="200%"><feGaussianBlur stdDeviation="1.4"/></filter>
    <filter id="haze" x="-50%" y="-50%" width="200%" height="200%"><feGaussianBlur stdDeviation="40"/></filter>"""


def finish(W, H):
    return f"""  <rect width="{W}" height="{H}" fill="url(#vignette)"/>
  <rect width="{W}" height="{H}" filter="url(#grain)"/>
  </g>
  <rect x=".5" y=".5" width="{W - 1}" height="{H - 1}" rx="17.5" fill="none" stroke="{IVORY}" stroke-opacity=".10"/>
</svg>"""


# ---------------------------------------------------------------- hero: vortex
def hero():
    W, H = 1280, 640
    sx, sy, SR = 880, 300, 205
    out = [head(W, H, "Ashish Kharbanda",
                "Generative flow-field portrait: a vortex of thin luminous lines. AI security research and applied AI R&amp;D.",
                ".draw { stroke-dasharray: 1; stroke-dashoffset: 1; animation: draw 3.2s cubic-bezier(.3,.6,.2,1) forwards; }"
                " @keyframes draw { to { stroke-dashoffset: 0; } }"
                + "".join(f" .w{i} {{ animation-delay: {i * 0.16:.2f}s; }}" for i in range(10)))]
    a = out.append
    a(f"""  <defs>{common_defs(W, H)}
    <radialGradient id="bg" cx="{sx}" cy="{sy}" r="900" gradientUnits="userSpaceOnUse">
      <stop offset="0" stop-color="#1a1220"/><stop offset=".35" stop-color="#0d0b14"/><stop offset="1" stop-color="{INK}"/>
    </radialGradient>
    <radialGradient id="sun" cx="{sx}" cy="{sy}" r="{SR * 1.5}" gradientUnits="userSpaceOnUse">
      <stop offset="0" stop-color="{PEACH}" stop-opacity=".30"/><stop offset=".45" stop-color="{CORAL}" stop-opacity=".12"/><stop offset="1" stop-color="{CORAL}" stop-opacity="0"/>
    </radialGradient>
    <linearGradient id="placard" x1="0" y1="0" x2="1" y2="0">
      <stop offset="0" stop-color="{INK}" stop-opacity=".85"/><stop offset=".6" stop-color="{INK}" stop-opacity=".35"/><stop offset="1" stop-color="{INK}" stop-opacity="0"/>
    </linearGradient>""")

    # trace flow lines
    def angle(x, y):
        dx, dy = x - sx, y - sy
        d = math.hypot(dx, dy) + 1e-6
        swirl = math.atan2(dy, dx) + math.pi / 2 + 0.22
        n = fbm(x * 0.0034, y * 0.0034) * TAU * 0.85
        w = clamp((d - SR * 0.35) / 520)
        # blend angles on the unit circle
        ax = (1 - w) * math.cos(swirl) + w * math.cos(n) + 0.35 * math.cos(n)
        ay = (1 - w) * math.sin(swirl) + w * math.sin(n) + 0.35 * math.sin(n)
        return math.atan2(ay, ax)

    def trace(x0, y0, steps=46, h=6.0):
        fw, bw = [(x0, y0)], []
        for direction, acc in ((1, fw), (-1, bw)):
            x, y = x0, y0
            for _ in range(steps):
                t = angle(x, y)
                x += direction * h * math.cos(t)
                y += direction * h * math.sin(t)
                if not (-30 < x < W + 30 and -30 < y < H + 30):
                    break
                acc.append((x, y))
        return bw[::-1] + fw

    lines = []
    for i in range(470):
        if i < 330:
            r = abs(random.gauss(0, SR * 0.95))
            th = random.uniform(0, TAU)
            x, y = sx + r * math.cos(th), sy + r * math.sin(th) * 0.92
        else:
            x, y = random.uniform(0, W), random.uniform(0, H)
        pts = trace(x, y)
        if len(pts) < 16:
            continue
        pts = pts[::2]
        mx, my = pts[len(pts) // 2]
        t = clamp(math.hypot(mx - sx, my - sy) / 560)
        nz = (noise(mx * 0.01, my * 0.01) + 0.7) / 1.4
        if t < 0.42:
            col = mix(mix(CORAL, PEACH, nz), ROSE, clamp((t - 0.25) * 4))
        else:
            col = mix(LILAC, TEAL, nz * 0.9)
        op = 0.06 + 0.78 * (1 - t) ** 1.35
        if mx < 600 and my > 380:
            op *= 0.35
        wid = 0.45 + 0.85 * (1 - t) ** 1.2
        lines.append((op, col, wid, pts))
    lines.sort(key=lambda l: l[0])

    a("    " + "".join(
        f'<path id="l{i}" pathLength="1" d="M' + " ".join(f"{f(x)} {f(y)}" for x, y in pts) + '"/>'
        for i, (_, _, _, pts) in enumerate(lines)))

    # contour rings morph between noise phases
    rings = []
    for k in range(8):
        rk = SR + 26 + k * 17
        frames = []
        for ph in (0.0, 1.3, 2.6, 0.0):
            pts = []
            for j in range(96):
                th = TAU * j / 96
                r = rk + 16 * (1 + k * 0.12) * noise(math.cos(th) * 1.25 + k * 0.37 + ph, math.sin(th) * 1.25 + ph * 0.7)
                pts.append(f"{f(sx + r * math.cos(th))} {f(sy + r * math.sin(th) * 0.93)}")
            frames.append("M" + " ".join(pts) + "Z")
        rings.append(frames)
    a("  </defs>")
    a(f'  <g clip-path="url(#frame)">')
    a(f'  <rect width="{W}" height="{H}" fill="url(#bg)"/>')

    # dust
    a(f'  <g fill="{IVORY}">' + "".join(
        f'<circle cx="{f(random.uniform(0, W))}" cy="{f(random.uniform(0, H))}" r="{random.choice([.4, .5, .6, .8])}" opacity="{random.uniform(.08, .4):.2f}"/>'
        for _ in range(140)) + "</g>")

    a(f'  <circle cx="{sx}" cy="{sy}" r="{SR * 1.5:.0f}" fill="url(#sun)" class="fade"/>')

    # contours
    a(f'  <g fill="none" stroke="{IVORY}" stroke-width=".6" class="fade">')
    for k, fr in enumerate(rings):
        a(f'    <path d="{fr[0]}" opacity="{0.16 - k * 0.014:.3f}"><animate attributeName="d" values="{";".join(fr)}" dur="{22 + k * 2}s" calcMode="spline" keyTimes="0;.33;.66;1" keySplines=".45 0 .55 1;.45 0 .55 1;.45 0 .55 1" repeatCount="indefinite"/></path>')
    a("  </g>")

    # field lines, breathing slowly around the sun
    a(f'  <g fill="none" stroke-linecap="round"><animateTransform attributeName="transform" type="rotate" values="-1.6 {sx} {sy};1.6 {sx} {sy};-1.6 {sx} {sy}" dur="48s" calcMode="spline" keySplines=".45 0 .55 1;.45 0 .55 1" repeatCount="indefinite"/>')
    for i, (op, col, wid, _) in enumerate(lines):
        a(f'    <use href="#l{i}" stroke="{col}" stroke-width="{wid:.2f}" opacity="{op:.2f}" class="draw w{i % 10}"/>')
    # comets: bright dashes travelling the strongest lines
    strong = [i for i in range(len(lines)) if lines[i][0] > 0.42]
    random.shuffle(strong)
    for i in strong[:120]:
        d = random.uniform(5, 13)
        col = random.choice([IVORY, IVORY, PEACH, GOLD])
        a(f'    <use href="#l{i}" stroke="{col}" stroke-width="{lines[i][2] + .5:.2f}" stroke-dasharray=".05 .95" opacity=".9"><animate attributeName="stroke-dashoffset" values="1;0" dur="{d:.1f}s" begin="-{random.uniform(0, d):.1f}s" repeatCount="indefinite"/></use>')
    a("  </g>")

    # eclipse: crisp disc + offset shadow + hairline
    a(f'''  <g class="fade">
    <circle cx="{sx}" cy="{sy}" r="58" fill="{INK}" opacity=".9"/>
    <circle cx="{sx}" cy="{sy}" r="58" fill="none" stroke="{PEACH}" stroke-width="1.2" opacity=".8"/>
    <circle cx="{sx}" cy="{sy}" r="58" fill="none" stroke="{PEACH}" stroke-width="7" opacity=".18" filter="url(#soft)"/>
    <circle cx="{sx + 14}" cy="{sy - 9}" r="50" fill="{INK}"><animate attributeName="cx" values="{sx + 14};{sx - 12};{sx + 14}" dur="30s" calcMode="spline" keySplines=".45 0 .55 1;.45 0 .55 1" repeatCount="indefinite"/></circle>
    <circle cx="{sx}" cy="{sy}" r="96" fill="none" stroke="{IVORY}" stroke-width=".5" stroke-dasharray="1 5" opacity=".35"><animateTransform attributeName="transform" type="rotate" values="0 {sx} {sy};360 {sx} {sy}" dur="200s" repeatCount="indefinite"/></circle>
  </g>''')

    # orbiting moon
    orbit = f"M{sx - 340},{sy} a340,92 0 1,0 680,0 a340,92 0 1,0 -680,0"
    a(f'''  <g transform="rotate(-16 {sx} {sy})">
    <path d="{orbit}" fill="none" stroke="{IVORY}" stroke-width=".5" opacity=".14"/>
    <g><animateMotion path="{orbit}" dur="40s" repeatCount="indefinite"/>
      <circle r="9" fill="{IVORY}" opacity=".15" filter="url(#soft)"/><circle r="3.2" fill="{IVORY}"/></g>
  </g>''')

    # placard
    a(f'''  <rect x="0" y="380" width="760" height="{H - 380}" fill="url(#placard)" opacity=".8"/>
  <g class="rise">
    <text x="72" y="74" class="mono" font-size="11" letter-spacing="3" fill="{FAINT}">N° 00 — PORTRAIT AS A FIELD OF 5.7M REQUESTS</text>
    <text x="{W - 72}" y="74" class="mono" font-size="11" letter-spacing="3" fill="{FAINT}" text-anchor="end">GENERATIVE SVG · 2026</text>
  </g>
  <g class="rise" style="animation-delay:.6s">
    <text x="68" y="520" class="serif" font-size="64" font-style="italic" fill="{IVORY}" letter-spacing="-1">Ashish Kharbanda</text>
    <line x1="72" y1="546" x2="128" y2="546" stroke="{PEACH}" stroke-width="1.2"/>
    <text x="144" y="550" class="mono" font-size="11.5" letter-spacing="3" fill="{MUTED}">AI SECURITY RESEARCH · APPLIED AI R&amp;D</text>
    <text x="72" y="584" class="serif" font-size="18" fill="{MUTED}" font-style="italic">Studies in deception, perception, autonomy &amp; signal.</text>
  </g>''')
    a(finish(W, H))
    return "\n".join(out)


# ---------------------------------------------------------------- studies (quadriptych)
def studies():
    W, H = 1280, 560
    TW, TH, GAP, TY = 260, 340, 32, 64
    out = [head(W, H, "Four studies", "Abstract studies: Deception (moiré), Perception (refraction), Autonomy (orbits), Signal (waves).")]
    a = out.append
    a(f"""  <defs>{common_defs(W, H)}
    <linearGradient id="sbg" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#0c0b12"/><stop offset="1" stop-color="{INK}"/></linearGradient>
    <radialGradient id="tileFade" cx=".5" cy=".5" r=".62"><stop offset=".55" stop-color="#fff"/><stop offset="1" stop-color="#fff" stop-opacity="0"/></radialGradient>
    <mask id="tm"><rect width="{TW}" height="{TH}" fill="url(#tileFade)"/></mask>
    <clipPath id="tc"><rect width="{TW}" height="{TH}"/></clipPath>
    <linearGradient id="lensG" x1="0" y1="0" x2="{TW}" y2="{TH}" gradientUnits="userSpaceOnUse"><stop offset="0" stop-color="{TEAL}"/><stop offset="1" stop-color="{LILAC}"/></linearGradient>
  </defs>
  <g clip-path="url(#frame)">
  <rect width="{W}" height="{H}" fill="url(#sbg)"/>
  <text x="72" y="40" class="mono rise" font-size="11" letter-spacing="3" fill="{FAINT}">N° 01 — 04 · FOUR STUDIES OF THE WORK</text>""")

    caps = [
        ("Deception", "LLM honeypots · 8 protocols · 7 sites", CORAL),
        ("Perception", "zero-shot aerial vision · 8×H200", TEAL),
        ("Autonomy", "agentic SOC · 3B–20B security models", LILAC),
        ("Signal", "live CVE intelligence · vulnsocial", PEACH),
    ]
    for i, (title, line, col) in enumerate(caps):
        x0 = 72 + i * (TW + GAP)
        a(f'  <g transform="translate({x0} {TY})"><g class="rise" style="animation-delay:{.15 + i * .18:.2f}s">')
        a(f'    <rect width="{TW}" height="{TH}" fill="{INK2}"/>')
        a(f'    <g clip-path="url(#tc)"><g mask="url(#tm)">')
        a(STUDY[i](TW, TH))
        a("    </g></g>")
        a(f'    <rect x=".5" y=".5" width="{TW - 1}" height="{TH - 1}" fill="none" stroke="{IVORY}" stroke-opacity=".12"/>')
        a(f'''    <text x="0" y="{TH + 36}" class="mono" font-size="11" letter-spacing="2.5" fill="{col}">N° 0{i + 1}</text>
    <text x="0" y="{TH + 72}" class="serif" font-size="30" font-style="italic" fill="{IVORY}">{title}</text>
    <text x="0" y="{TH + 98}" class="mono" font-size="11" letter-spacing=".6" fill="{MUTED}">{line}</text>
  </g></g>''')
    a(finish(W, H))
    return "\n".join(out)


def study_moire(W, H):
    cx, cy = W / 2, H / 2
    a = [f'      <g fill="none" stroke="{IVORY}" stroke-width="1.1" opacity=".55">' +
         "".join(f'<circle cx="{f(cx)}" cy="{f(cy)}" r="{r}"/>' for r in range(5, 260, 6)) + "</g>"]
    a.append(f'      <g fill="none" stroke="{CORAL}" stroke-width="1.1" opacity=".8">'
             f'<animateTransform attributeName="transform" type="translate" values="0,0;16,9;-8,15;-14,-6;0,0" dur="18s" calcMode="spline" keySplines=".45 0 .55 1;.45 0 .55 1;.45 0 .55 1;.45 0 .55 1" repeatCount="indefinite"/>' +
             "".join(f'<circle cx="{f(cx + 9)}" cy="{f(cy - 5)}" r="{r}"/>' for r in range(5, 260, 6)) + "</g>")
    a.append(f'      <circle cx="{f(cx)}" cy="{f(cy)}" r="3" fill="{IVORY}"/>')
    return "\n".join(a)


def study_lens(W, H):
    centers = [(W * .5, H * .45), (W * .62, H * .58), (W * .4, H * .6), (W * .45, H * .38), (W * .5, H * .45)]
    out = [f'      <g fill="none" stroke="url(#lensG)" stroke-width=".9">']
    for x in range(-10, W + 12, 6):
        frames = []
        for (lx, ly) in centers:
            pts = []
            for j in range(0, 35):
                y = j * H / 34
                dx, dy = x - lx, y - ly
                r2 = (dx * dx + dy * dy) / (70 * 70)
                g = math.exp(-r2)
                xx = x + dx * 0.9 * g + 6 * math.sin(y * 0.03 + x * 0.02)
                pts.append(f"{f(xx)} {f(y)}")
            frames.append("M" + " ".join(pts))
        dist = abs(x - W / 2) / (W / 2)
        out.append(f'        <path d="{frames[0]}" opacity="{0.25 + 0.6 * (1 - dist):.2f}"><animate attributeName="d" values="{";".join(frames)}" dur="20s" calcMode="spline" keyTimes="0;.25;.5;.75;1" keySplines=".45 0 .55 1;.45 0 .55 1;.45 0 .55 1;.45 0 .55 1" repeatCount="indefinite"/></path>')
    out.append("      </g>")
    path = "M{0},{1} ".format(*[f(c) for c in centers[0]]) + " ".join(f"L{f(x)},{f(y)}" for x, y in centers[1:])
    out.append(f'      <g><animateMotion path="{path}" dur="20s" calcMode="spline" keyPoints="0;.25;.5;.75;1" keyTimes="0;.25;.5;.75;1" keySplines=".45 0 .55 1;.45 0 .55 1;.45 0 .55 1;.45 0 .55 1" repeatCount="indefinite"/><circle r="16" fill="{TEAL}" opacity=".12" filter="url(#soft)"/><circle r="2.5" fill="{IVORY}"/></g>')
    return "\n".join(out)


def study_orbits(W, H):
    cx, cy = W / 2, H / 2
    out = [f'      <g><animateTransform attributeName="transform" type="rotate" values="0 {f(cx)} {f(cy)};360 {f(cx)} {f(cy)}" dur="160s" repeatCount="indefinite"/>']
    for k in range(18):
        rx = 118 - k * 4.6
        ry = 22 + k * 2.4
        rot = k * 10
        col = mix(LILAC, PEACH, k / 17)
        p = f"M{f(cx - rx)},{f(cy)} a{f(rx)},{f(ry)} 0 1,0 {f(2 * rx)},0 a{f(rx)},{f(ry)} 0 1,0 {f(-2 * rx)},0"
        d = 7 + k * 1.3
        out.append(f'        <g transform="rotate({rot} {f(cx)} {f(cy)})"><path d="{p}" fill="none" stroke="{col}" stroke-width=".7" opacity=".55"/>'
                   f'<circle r="{2.2 if k % 3 == 0 else 1.4}" fill="{IVORY if k % 3 == 0 else col}"><animateMotion path="{p}" dur="{d:.1f}s" begin="-{random.uniform(0, d):.1f}s" repeatCount="indefinite"/></circle></g>')
    out.append("      </g>")
    out.append(f'      <circle cx="{f(cx)}" cy="{f(cy)}" r="7" fill="{INK}" stroke="{PEACH}" stroke-width="1.1"/><circle cx="{f(cx)}" cy="{f(cy)}" r="2" fill="{PEACH}"/>')
    return "\n".join(out)


def study_waves(W, H):
    out = []
    n = 24
    for k in range(n):
        y0 = 22 + k * (H - 44) / (n - 1)
        P = 40 + 26 * (0.5 + 0.5 * math.sin(k * 0.55))      # wavelength
        amp = 4 + 14 * math.exp(-((k - n / 2) / 5.5) ** 2)
        reps = int((W + 2 * P) / P) + 2
        pts = []
        steps = reps * 12
        for j in range(steps + 1):
            x = -P + j * P / 12
            y = y0 + amp * math.sin(TAU * (x / P) + k * 0.7) + 2.5 * math.sin(TAU * x / (P * 3.1))
            pts.append(f"{f(x)} {f(y)}")
        col = mix(TEAL, PEACH, k / (n - 1))
        d = 4 + (k % 5) * 1.6
        out.append(f'      <path d="M{" ".join(pts)}" fill="none" stroke="{col}" stroke-width=".9" opacity="{0.35 + 0.55 * math.exp(-((k - n / 2) / 7) ** 2):.2f}">'
                   f'<animateTransform attributeName="transform" type="translate" values="0,0;{f(-P)},0" dur="{d:.1f}s" repeatCount="indefinite"/></path>')
    return "\n".join(out)


STUDY = [study_moire, study_lens, study_orbits, study_waves]


# ---------------------------------------------------------------- vulnsocial, mounted
def showcase():
    W, H = 1280, 560
    b64 = base64.b64encode(open(os.path.join(ASSETS, "src", "vulnsocial.jpg"), "rb").read()).decode()
    iw, ih = 560, 350
    px, py = 650, 104
    out = [head(W, H, "VulnSocial", "VulnSocial.com mounted as a print: live CVEs ranked by PoC momentum, active exploitation and attacker attention.")]
    a = out.append
    a(f"""  <defs>{common_defs(W, H)}
    <linearGradient id="vbg" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="#0b0a10"/><stop offset="1" stop-color="{INK}"/></linearGradient>
    <clipPath id="plate"><rect width="{iw}" height="{ih}"/></clipPath>
    <linearGradient id="wash" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="{LILAC}" stop-opacity=".10"/><stop offset="1" stop-color="{CORAL}" stop-opacity=".06"/></linearGradient>
  </defs>
  <g clip-path="url(#frame)">
  <rect width="{W}" height="{H}" fill="url(#vbg)"/>""")
    # drifting colour haze
    for col, x, y, r, dx, dy, d in ((CORAL, 980, 120, 160, -60, 40, 26), (LILAC, 760, 470, 190, 70, -30, 31), (TEAL, 1180, 470, 120, -40, -50, 23)):
        a(f'  <circle cx="{x}" cy="{y}" r="{r}" fill="{col}" opacity=".22" filter="url(#haze)"><animateTransform attributeName="transform" type="translate" values="0,0;{dx},{dy};0,0" dur="{d}s" calcMode="spline" keySplines=".45 0 .55 1;.45 0 .55 1" repeatCount="indefinite"/></circle>')
    # concentric hairline arcs sweeping through the composition
    a(f'  <g fill="none" stroke="{IVORY}" stroke-width=".6">' + "".join(
        f'<circle cx="430" cy="640" r="{r}" opacity="{0.13 - i * 0.008:.3f}" stroke-dasharray="{"2 6" if i % 3 == 1 else "none"}"/>' for i, r in enumerate(range(220, 900, 46))) +
      f'<animateTransform attributeName="transform" type="rotate" values="0 430 640;8 430 640;0 430 640" dur="60s" calcMode="spline" keySplines=".45 0 .55 1;.45 0 .55 1" repeatCount="indefinite"/></g>')
    # mounted print
    a(f'''  <g class="rise" style="animation-delay:.3s"><g><animateTransform attributeName="transform" type="translate" values="0,0;0,-6;0,0" dur="9s" calcMode="spline" keySplines=".45 0 .55 1;.45 0 .55 1" repeatCount="indefinite"/>
    <g transform="translate({px} {py}) rotate(-3 {iw / 2} {ih / 2})">
      <rect x="18" y="20" width="{iw}" height="{ih}" fill="{CORAL}" opacity=".9"/>
      <rect x="-14" y="-14" width="{iw + 28}" height="{ih + 28}" fill="none" stroke="{IVORY}" stroke-width=".7" opacity=".35"/>
      <g clip-path="url(#plate)">
        <image href="data:image/jpeg;base64,{b64}" width="{iw}" height="{ih}" preserveAspectRatio="xMidYMin slice"/>
        <rect width="{iw}" height="{ih}" fill="url(#wash)"/>
      </g>
      <rect x=".5" y=".5" width="{iw - 1}" height="{ih - 1}" fill="none" stroke="{IVORY}" stroke-opacity=".25"/>
      <text x="0" y="{ih + 40}" class="mono" font-size="10.5" letter-spacing="2.5" fill="{FAINT}">VULNSOCIAL.COM · LIVE · CAPTURED NOV 2026</text>
    </g>
  </g></g>''')
    a(f'''  <g class="rise">
    <text x="72" y="96" class="mono" font-size="11" letter-spacing="3" fill="{FAINT}">N° 05 — A LIVING PRINT</text>
    <text x="68" y="200" class="serif" font-size="66" font-style="italic" fill="{IVORY}" letter-spacing="-1">VulnSocial</text>
    <line x1="72" y1="228" x2="128" y2="228" stroke="{CORAL}" stroke-width="1.2"/>
    <text x="144" y="232" class="mono" font-size="11.5" letter-spacing="3" fill="{MUTED}">LIVE CVE ATTENTION ENGINE</text>
  </g>
  <g class="rise serif" style="animation-delay:.4s" font-size="19" font-style="italic" fill="{MUTED}">
    <text x="72" y="290">A theoretical 9.8 and a 5.5 exploited</text>
    <text x="72" y="318">right now are not the same thing.</text>
    <text x="72" y="360" fill="{IVORY}">See what’s weaponizing across your stack.</text>
  </g>
  <g class="rise mono" style="animation-delay:.6s" font-size="11" letter-spacing="2" fill="{FAINT}">
    <text x="72" y="452">100K+ ORGANIC VIEWS · ZERO LOGIN</text>
    <text x="72" y="482" fill="{PEACH}">VULNSOCIAL.COM ↗</text>
  </g>''')
    a(finish(W, H))
    return "\n".join(out)


# ---------------------------------------------------------------- links
def link(label, col):
    w = int(62 + len(label) * 8.3)
    h = 44
    return f"""<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w} {h}" width="{w}" height="{h}" role="img" aria-label="{label}">
  <rect x=".5" y=".5" width="{w - 1}" height="{h - 1}" rx="{h / 2 - .5}" fill="{INK}" stroke="{IVORY}" stroke-opacity=".16"/>
  <circle cx="20" cy="22" r="3" fill="{col}"><animate attributeName="opacity" values="1;.35;1" dur="3s" repeatCount="indefinite"/></circle>
  <text x="32" y="27.5" font-family="{SERIF}" font-style="italic" font-size="17" fill="{IVORY}">{label}</text>
  <text x="{w - 18}" y="27" font-family="{SERIF}" font-size="13" fill="{MUTED}" text-anchor="end">↗</text>
</svg>"""


def main():
    files = {
        "hero.svg": hero(),
        "studies.svg": studies(),
        "vulnsocial.svg": showcase(),
        "link-site.svg": link("ashish.vulnsocial.com", PEACH),
        "link-vulnsocial.svg": link("VulnSocial", CORAL),
        "link-linkedin.svg": link("LinkedIn", TEAL),
        "link-medium.svg": link("Medium", LILAC),
    }
    for name, svg in files.items():
        with open(os.path.join(ASSETS, name), "w", encoding="utf-8") as fh:
            fh.write(svg)
        print(f"{name:22s} {len(svg.encode()) / 1024:7.1f} KB")


if __name__ == "__main__":
    main()
