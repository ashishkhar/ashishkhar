#!/usr/bin/env python3
"""Generates the animated 3D SVGs for the GitHub profile README.

All 3D is computed here (true sphere projection, isometric blocks) and baked
into SMIL/CSS animations, because GitHub renders README SVGs as <img> with no JS.
Static fallback rule: every element's base attributes form a sensible still
frame, so renderers that ignore animation still show a finished image.

    python3 scripts/build.py
"""
import math
import os
import random

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
ASSETS = os.path.join(ROOT, "assets")
os.makedirs(ASSETS, exist_ok=True)
random.seed(7)

SANS = "'Segoe UI', -apple-system, BlinkMacSystemFont, 'Helvetica Neue', Helvetica, Arial, sans-serif"
MONO = "ui-monospace, SFMono-Regular, 'SF Mono', Menlo, Consolas, 'Liberation Mono', monospace"

CYAN, VIOLET, PINK, AMBER, GREEN = "#22d3ee", "#a78bfa", "#f472b6", "#fbbf24", "#34d399"


def f(x):
    s = f"{x:.1f}"
    if s.endswith(".0"):
        s = s[:-2]
    return "0" if s == "-0" else s


def clamp(x, lo=0.0, hi=1.0):
    return max(lo, min(hi, x))


def lerp_hex(a, b, t):
    a = [int(a[i:i + 2], 16) for i in (1, 3, 5)]
    b = [int(b[i:i + 2], 16) for i in (1, 3, 5)]
    return "#" + "".join(f"{round(x + (y - x) * t):02x}" for x, y in zip(a, b))


def card_defs(uid):
    return f"""
    <linearGradient id="{uid}bg" x1="0" y1="0" x2="1" y2="1">
      <stop offset="0" stop-color="#070b16"/><stop offset=".55" stop-color="#0a0f1f"/><stop offset="1" stop-color="#060912"/>
    </linearGradient>
    <linearGradient id="{uid}border" x1="0" y1="0" x2="1" y2="1">
      <stop offset="0" stop-color="{CYAN}" stop-opacity=".55"/><stop offset=".5" stop-color="#ffffff" stop-opacity=".06"/><stop offset="1" stop-color="{VIOLET}" stop-opacity=".45"/>
    </linearGradient>
    <pattern id="{uid}noise" width="4" height="4" patternUnits="userSpaceOnUse">
      <rect width="1" height="1" fill="#fff" opacity=".018"/><rect x="2" y="2" width="1" height="1" fill="#fff" opacity=".012"/>
    </pattern>"""


# ---------------------------------------------------------------- hero
def hero():
    W, H = 1280, 560
    cx, cy, R = 948, 262, 166
    alpha = math.radians(22)      # tilt: north pole leans toward viewer
    ROT = 36.0                    # seconds per full revolution
    N = 24                        # keyframes per revolution
    ca, sa = math.cos(alpha), math.sin(alpha)

    def project(lat, lon, u_off=0.0, lift=1.0):
        u = lon + u_off
        x0 = math.cos(lat) * math.sin(u)
        y0 = math.sin(lat)
        z0 = math.cos(lat) * math.cos(u)
        y = y0 * ca - z0 * sa
        z = y0 * sa + z0 * ca
        return cx + R * lift * x0, cy - R * lift * y, z

    def vec_project(v):
        x0, y0, z0 = v
        y = y0 * ca - z0 * sa
        z = y0 * sa + z0 * ca
        return cx + R * x0, cy - R * y, z

    out = []
    a = out.append

    # ---- defs + style
    a(f"""<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" width="{W}" height="{H}" role="img" aria-labelledby="t d">
  <title id="t">Ashish Kharbanda</title>
  <desc id="d">AI security research and applied AI R&amp;D: LLM honeypots, zero-shot aerial vision, agentic SOC models and live CVE intelligence.</desc>
  <style>
    .sans {{ font-family: {SANS}; }}
    .mono {{ font-family: {MONO}; }}
    .in  {{ animation: rise .9s cubic-bezier(.2,.7,.2,1) both; }}
    .d1 {{ animation-delay: .05s }} .d2 {{ animation-delay: .18s }} .d3 {{ animation-delay: .3s }}
    .d4 {{ animation-delay: .45s }} .d5 {{ animation-delay: .6s }} .d6 {{ animation-delay: .75s }} .d7 {{ animation-delay: .9s }}
    .globe-in {{ animation: zoom 1.6s cubic-bezier(.2,.7,.2,1) both; transform-origin: {cx}px {cy}px; }}
    .blink {{ animation: blink 1.05s steps(1) infinite; }}
    .pulse {{ animation: pulse 2.4s ease-in-out infinite; }}
    @keyframes rise {{ from {{ opacity: 0; transform: translateY(16px); }} to {{ opacity: 1; transform: none; }} }}
    @keyframes zoom {{ from {{ opacity: 0; transform: scale(.86); }} to {{ opacity: 1; transform: none; }} }}
    @keyframes blink {{ 0% {{ opacity: 1 }} 50% {{ opacity: 0 }} }}
    @keyframes pulse {{ 0%,100% {{ opacity: .35 }} 50% {{ opacity: 1 }} }}
    @media (prefers-reduced-motion: reduce) {{ .in, .globe-in {{ animation: none; }} }}
  </style>
  <defs>{card_defs("h")}
    <radialGradient id="glowC" cx="{cx}" cy="{cy}" r="420" gradientUnits="userSpaceOnUse">
      <stop offset="0" stop-color="{CYAN}" stop-opacity=".16"/><stop offset=".45" stop-color="{VIOLET}" stop-opacity=".06"/><stop offset="1" stop-color="{VIOLET}" stop-opacity="0"/>
    </radialGradient>
    <radialGradient id="glowL" cx="120" cy="40" r="520" gradientUnits="userSpaceOnUse">
      <stop offset="0" stop-color="{VIOLET}" stop-opacity=".12"/><stop offset="1" stop-color="{VIOLET}" stop-opacity="0"/>
    </radialGradient>
    <radialGradient id="sphere" cx=".36" cy=".3" r=".78">
      <stop offset="0" stop-color="#15244a"/><stop offset=".5" stop-color="#0a1330"/><stop offset="1" stop-color="#03060f"/>
    </radialGradient>
    <radialGradient id="terminator" cx=".72" cy=".78" r=".75">
      <stop offset="0" stop-color="#000" stop-opacity=".55"/><stop offset=".6" stop-color="#000" stop-opacity=".12"/><stop offset="1" stop-color="#000" stop-opacity="0"/>
    </radialGradient>
    <linearGradient id="rim" x1="0" y1="0" x2="1" y2="1">
      <stop offset="0" stop-color="{CYAN}" stop-opacity=".95"/><stop offset=".55" stop-color="{VIOLET}" stop-opacity=".35"/><stop offset="1" stop-color="{VIOLET}" stop-opacity=".1"/>
    </linearGradient>
    <linearGradient id="nameA" x1="0" y1="0" x2="0" y2="1">
      <stop offset="0" stop-color="#ffffff"/><stop offset="1" stop-color="#b8c4dc"/>
    </linearGradient>
    <linearGradient id="nameB" x1="72" y1="0" x2="470" y2="0" gradientUnits="userSpaceOnUse">
      <stop offset="0" stop-color="{CYAN}"/><stop offset=".55" stop-color="#818cf8"/><stop offset="1" stop-color="{VIOLET}"/>
      <animate attributeName="x1" values="72;-120;72" dur="9s" repeatCount="indefinite"/>
      <animate attributeName="x2" values="470;660;470" dur="9s" repeatCount="indefinite"/>
    </linearGradient>
    <linearGradient id="chip" x1="0" y1="0" x2="0" y2="1">
      <stop offset="0" stop-color="#ffffff" stop-opacity=".07"/><stop offset="1" stop-color="#ffffff" stop-opacity=".015"/>
    </linearGradient>
    <linearGradient id="shine" x1="0" y1="0" x2="1" y2="0">
      <stop offset="0" stop-color="#fff" stop-opacity="0"/><stop offset=".5" stop-color="#fff" stop-opacity=".09"/><stop offset="1" stop-color="#fff" stop-opacity="0"/>
    </linearGradient>
    <linearGradient id="scan" x1="0" y1="0" x2="0" y2="1">
      <stop offset="0" stop-color="{CYAN}" stop-opacity="0"/><stop offset=".85" stop-color="{CYAN}" stop-opacity=".10"/><stop offset="1" stop-color="{CYAN}" stop-opacity=".45"/>
    </linearGradient>
    <linearGradient id="floorFade" x1="0" y1="0" x2="0" y2="1">
      <stop offset="0" stop-color="#fff" stop-opacity="0"/><stop offset=".5" stop-color="#fff" stop-opacity=".7"/><stop offset="1" stop-color="#fff" stop-opacity="1"/>
    </linearGradient>
    <mask id="floorMask"><rect x="0" y="420" width="{W}" height="{H - 420}" fill="url(#floorFade)"/></mask>
    <clipPath id="card"><rect width="{W}" height="{H}" rx="24"/></clipPath>
    <clipPath id="globeClip"><circle cx="{cx}" cy="{cy}" r="{R}"/></clipPath>
    <filter id="blur8" x="-50%" y="-50%" width="200%" height="200%"><feGaussianBlur stdDeviation="8"/></filter>
    <filter id="blur3" x="-50%" y="-50%" width="200%" height="200%"><feGaussianBlur stdDeviation="3"/></filter>
    <filter id="glow" x="-50%" y="-50%" width="200%" height="200%">
      <feGaussianBlur stdDeviation="2.2" result="b"/><feMerge><feMergeNode in="b"/><feMergeNode in="SourceGraphic"/></feMerge>
    </filter>
  </defs>
  <g clip-path="url(#card)">
  <rect width="{W}" height="{H}" fill="url(#hbg)"/>
  <rect width="{W}" height="{H}" fill="url(#glowL)"/>
  <rect width="{W}" height="{H}" fill="url(#glowC)"/>
  <rect width="{W}" height="{H}" fill="url(#hnoise)"/>""")

    # ---- stars
    a('  <g fill="#cbd5e1">')
    for _ in range(80):
        x, y = random.uniform(10, W - 10), random.uniform(10, 420)
        r = random.choice([0.5, 0.6, 0.7, 0.9, 1.1])
        o = random.uniform(0.15, 0.6)
        d = random.uniform(2.5, 7)
        a(f'    <circle cx="{f(x)}" cy="{f(y)}" r="{r}" opacity="{o:.2f}"><animate attributeName="opacity" values="{o:.2f};{o*0.2:.2f};{o:.2f}" dur="{d:.1f}s" begin="-{random.uniform(0, d):.1f}s" repeatCount="indefinite"/></circle>')
    a("  </g>")

    # ---- perspective floor (lines stream toward the viewer)
    vx, vy, horizon = cx - 60, 330, 432
    a(f'  <g mask="url(#floorMask)" stroke="{CYAN}" stroke-width="1" fill="none">')
    for i in range(-16, 17):
        x_bottom = vx + i * 120
        x_top = vx + (x_bottom - vx) * (horizon - vy) / (H - vy)
        a(f'    <line x1="{f(x_top)}" y1="{horizon}" x2="{f(x_bottom)}" y2="{H}" opacity=".16"/>')
    nlines, dur_f = 8, 7.0
    for i in range(nlines):
        ys, ops = [], []
        for k in range(13):
            t = k / 12
            z = 10 - 9 * t                       # depth 10 -> 1
            y = horizon + (H - horizon) * (1 / z - 0.1) / 0.9
            ys.append(f"0,{f(y - horizon)}")
            ops.append(f"{0.05 + 0.3 * t:.2f}")
        a(f'    <line x1="0" y1="{horizon}" x2="{W}" y2="{horizon}" opacity=".05"><animateTransform attributeName="transform" type="translate" values="{";".join(ys)}" dur="{dur_f}s" begin="-{dur_f * i / nlines:.2f}s" repeatCount="indefinite"/><animate attributeName="opacity" values="{";".join(ops)}" dur="{dur_f}s" begin="-{dur_f * i / nlines:.2f}s" repeatCount="indefinite"/></line>')
    a("  </g>")
    # globe reflection on the floor
    a(f'  <ellipse cx="{cx}" cy="{horizon + 52}" rx="{R * 1.05:.0f}" ry="22" fill="{CYAN}" opacity=".10" filter="url(#blur8)"/>')
    a(f'  <ellipse cx="{cx}" cy="{horizon + 52}" rx="{R * 0.55:.0f}" ry="7" fill="{CYAN}" opacity=".14" filter="url(#blur3)"/>')

    # ---- orbit rings (3D circles), back halves drawn before the globe
    def ring(radius, beta_deg, gamma_deg):
        b, g = math.radians(beta_deg), math.radians(gamma_deg)
        e1 = (math.cos(b), math.sin(b), 0.0)
        perp = (-math.sin(b), math.cos(b), 0.0)
        e2 = (math.sin(g) * perp[0], math.sin(g) * perp[1], math.cos(g))

        def pt(th):
            x = radius * (math.cos(th) * e1[0] + math.sin(th) * e2[0])
            y = radius * (math.cos(th) * e1[1] + math.sin(th) * e2[1])
            z = radius * (math.sin(th) * e2[2])
            return cx + R * x, cy - R * y, z
        return pt

    def arc_path(pt, t0, t1, n=90):
        pts = [pt(t0 + (t1 - t0) * i / n) for i in range(n + 1)]
        return "M" + " L".join(f"{f(x)},{f(y)}" for x, y, _ in pts)

    ring1 = ring(1.34, -16, 16)
    ring2 = ring(1.62, 9, 7)
    a(f'  <path d="{arc_path(ring2, math.pi, 2 * math.pi)}" fill="none" stroke="{VIOLET}" stroke-width="1" stroke-dasharray="2 7" opacity=".35"><animate attributeName="stroke-dashoffset" values="0;-90" dur="6s" repeatCount="indefinite"/></path>')
    a(f'  <path d="{arc_path(ring1, math.pi, 2 * math.pi)}" fill="none" stroke="{CYAN}" stroke-width="1.1" opacity=".22"/>')

    a('  <g class="globe-in">')
    # atmosphere + body
    a(f'  <circle cx="{cx}" cy="{cy}" r="{R + 4}" fill="none" stroke="{CYAN}" stroke-width="10" opacity=".22" filter="url(#blur8)"/>')
    a(f'  <circle cx="{cx}" cy="{cy}" r="{R}" fill="url(#sphere)" opacity=".96"/>')

    # latitude rings: invariant under rotation, so static; split front/back by z
    lat_paths_front, lat_paths_back = [], []
    for deg in (-60, -30, 0, 30, 60):
        lat = math.radians(deg)
        segs = {True: [], False: []}
        prev = None
        cur = []
        for i in range(181):
            u = 2 * math.pi * i / 180
            x, y, z = project(lat, 0, u)
            front = z >= 0
            if prev is None or front == prev:
                cur.append((x, y))
            else:
                segs[prev].append(cur)
                cur = [cur[-1], (x, y)]
            prev = front
        segs[prev].append(cur)
        for front, lst in segs.items():
            for s in lst:
                if len(s) > 1:
                    d = "M" + " L".join(f"{f(x)},{f(y)}" for x, y in s)
                    (lat_paths_front if front else lat_paths_back).append(d)
    a(f'  <path d="{" ".join(lat_paths_back)}" fill="none" stroke="{VIOLET}" stroke-width=".8" opacity=".10"/>')

    # dot sphere (fibonacci lattice), each dot orbits on its exact projected ellipse
    ndots = 240
    golden = math.pi * (3 - math.sqrt(5))
    dots = []
    for i in range(ndots):
        lat = math.asin(1 - 2 * (i + 0.5) / ndots)
        lon = (i * golden) % (2 * math.pi)
        dots.append((lat, lon))
    a(f'  <g>')
    for lat, lon in dots:
        tr, op, rr = [], [], []
        for k in range(N + 1):
            x, y, z = project(lat, lon, 2 * math.pi * k / N)
            tr.append(f"{f(x)},{f(y)}")
            if z >= 0:
                o = 0.16 + 0.84 * z ** 0.9
                r = 1.0 + 1.0 * z
            else:
                o = 0.04 + 0.08 * (1 + z)
                r = 0.8
            op.append(f"{o:.2f}")
            rr.append(f(r))
        col = lerp_hex(CYAN, VIOLET, (math.sin(lat) + 1) / 2)
        x0, y0 = tr[0].split(",")
        a(f'    <circle r="{f(1.0 + 0.5 * max(0, math.sin(lat) * sa + math.cos(lat) * ca))}" fill="{col}" opacity="{op[0]}" transform="translate({x0},{y0})"><animateTransform attributeName="transform" type="translate" values="{";".join(tr)}" dur="{ROT}s" repeatCount="indefinite"/><animate attributeName="opacity" values="{";".join(op)}" dur="{ROT}s" repeatCount="indefinite"/></circle>')
    a("  </g>")

    # meridians: 10 evenly spaced, so the set repeats every 36 deg -> short seamless loop.
    # Points on the far side are clamped onto the limb so only the front arc shows.
    nmer, mframes = 10, 9
    mdur = ROT / nmer
    a(f'  <g fill="none" stroke="{CYAN}" stroke-width=".8" opacity=".32">')
    for m in range(nmer):
        lon = 2 * math.pi * m / nmer
        frames = []
        for k in range(mframes + 1):
            u_off = (2 * math.pi / nmer) * k / mframes
            pts = []
            for j in range(25):
                lat = math.radians(-90 + 7.5 * j)
                x, y, z = project(lat, lon, u_off)
                if z < 0:
                    dx, dy = x - cx, y - cy
                    n = math.hypot(dx, dy) or 1
                    x, y = cx + dx / n * R, cy + dy / n * R
                pts.append(f"{f(x)},{f(y)}")
            frames.append("M" + " L".join(pts))
        a(f'    <path d="{frames[0]}"><animate attributeName="d" values="{";".join(frames)}" dur="{mdur:.2f}s" repeatCount="indefinite"/></path>')
    a("  </g>")
    a(f'  <path d="{" ".join(lat_paths_front)}" fill="none" stroke="{CYAN}" stroke-width=".9" opacity=".30"/>')

    # shading, scanline, rim, specular
    a(f'  <circle cx="{cx}" cy="{cy}" r="{R}" fill="url(#terminator)"/>')
    a(f'''  <g clip-path="url(#globeClip)"><rect x="{cx - R}" y="{cy - R - 70}" width="{2 * R}" height="70" fill="url(#scan)"><animateTransform attributeName="transform" type="translate" values="0,0;0,{2 * R + 70}" dur="5.5s" repeatCount="indefinite"/></rect></g>''')
    a(f'  <circle cx="{cx}" cy="{cy}" r="{R}" fill="none" stroke="url(#rim)" stroke-width="1.4"/>')
    a(f'  <ellipse cx="{cx - R * 0.38:.0f}" cy="{cy - R * 0.48:.0f}" rx="{R * 0.34:.0f}" ry="{R * 0.16:.0f}" fill="#fff" opacity=".05" transform="rotate(-32 {cx - R * 0.38:.0f} {cy - R * 0.48:.0f})" filter="url(#blur8)"/>')

    # hotspots (7 deployment sites) + arcs between them
    sites = [(24.7, 46.7), (51.5, -0.1), (1.35, 103.8), (40.7, -74.0), (-33.9, 151.2), (35.7, 139.7), (-23.5, -46.6)]
    sites = [(math.radians(la), math.radians(lo)) for la, lo in sites]

    def unit(lat, lon):
        return (math.cos(lat) * math.sin(lon), math.sin(lat), math.cos(lat) * math.cos(lon))

    AF = 36
    arcs = [(0, 1, PINK), (0, 2, AMBER), (2, 5, PINK), (3, 6, AMBER), (1, 3, VIOLET), (5, 4, AMBER)]
    for ia, ib, col in arcs:
        frames, ops = [], []
        for k in range(AF + 1):
            uo = 2 * math.pi * k / AF
            p = unit(sites[ia][0], sites[ia][1] + uo)
            q = unit(sites[ib][0], sites[ib][1] + uo)
            om = math.acos(clamp(sum(x * y for x, y in zip(p, q)), -1, 1))
            pts, zs = [], []
            for j in range(13):
                s = j / 12
                w1 = math.sin((1 - s) * om) / math.sin(om)
                w2 = math.sin(s * om) / math.sin(om)
                lift = 1 + 0.32 * math.sin(math.pi * s) * (om / math.pi + 0.35)
                v = tuple((w1 * x + w2 * y) * lift for x, y in zip(p, q))
                X, Y, Z = vec_project(v)
                pts.append(f"{f(X)},{f(Y)}")
                zs.append(Z)
            frames.append("M" + " L".join(pts))
            _, _, za = vec_project(p)
            _, _, zb = vec_project(q)
            ops.append(f"{clamp(min(za, zb) * 3.5) * 0.85:.2f}")
        aid = f"arc{ia}{ib}"
        a(f'  <defs><path id="{aid}" d="{frames[0]}" pathLength="100"><animate attributeName="d" values="{";".join(frames)}" dur="{ROT}s" repeatCount="indefinite"/></path></defs>')
        a(f'  <g fill="none" stroke-linecap="round" opacity="{ops[0]}"><animate attributeName="opacity" values="{";".join(ops)}" dur="{ROT}s" repeatCount="indefinite"/>')
        a(f'    <use href="#{aid}" stroke="{col}" stroke-width="1"/>')
        pd = random.uniform(2.2, 3.4)
        a(f'    <use href="#{aid}" stroke="#fff" stroke-width="2" stroke-dasharray="6 120" filter="url(#glow)"><animate attributeName="stroke-dashoffset" values="106;0" dur="{pd:.1f}s" begin="-{random.uniform(0, pd):.1f}s" repeatCount="indefinite"/></use>')
        a("  </g>")

    for i, (lat, lon) in enumerate(sites):
        tr, op = [], []
        for k in range(AF + 1):
            x, y, z = project(lat, lon, 2 * math.pi * k / AF)
            tr.append(f"{f(x)},{f(y)}")
            op.append(f"{clamp(z * 5):.2f}")
        x0, y0 = tr[0].split(",")
        col = PINK if i % 2 == 0 else AMBER
        a(f'''  <g transform="translate({x0},{y0})" opacity="{op[0]}"><animateTransform attributeName="transform" type="translate" values="{";".join(tr)}" dur="{ROT}s" repeatCount="indefinite"/><animate attributeName="opacity" values="{";".join(op)}" dur="{ROT}s" repeatCount="indefinite"/>
    <circle r="4" fill="none" stroke="{col}" stroke-width="1.2"><animate attributeName="r" values="3;15" dur="2.4s" begin="-{i * 0.34:.2f}s" repeatCount="indefinite"/><animate attributeName="opacity" values=".9;0" dur="2.4s" begin="-{i * 0.34:.2f}s" repeatCount="indefinite"/></circle>
    <circle r="5" fill="{col}" opacity=".25" filter="url(#blur3)"/><circle r="2.4" fill="#fff"/><circle r="2.4" fill="none" stroke="{col}" stroke-width="1.4"/></g>''')
    a("  </g>")  # globe-in

    # front halves of rings + satellites
    a(f'  <path d="{arc_path(ring1, 0, math.pi)}" fill="none" stroke="{CYAN}" stroke-width="1.2" opacity=".55"/>')
    a(f'  <path d="{arc_path(ring2, 0, math.pi)}" fill="none" stroke="{VIOLET}" stroke-width="1" stroke-dasharray="2 7" opacity=".6"><animate attributeName="stroke-dashoffset" values="0;-90" dur="6s" repeatCount="indefinite"/></path>')
    for pt, dur, col, phase in ((ring1, 11, CYAN, 0.0), (ring2, 17, VIOLET, 2.1)):
        tr, op = [], []
        SF = 72
        for k in range(SF + 1):
            th = phase + 2 * math.pi * k / SF
            x, y, z = pt(th)
            tr.append(f"{f(x)},{f(y)}")
            hidden = z < 0 and math.hypot(x - cx, y - cy) < R
            op.append(".08" if hidden else ("1" if z >= 0 else ".55"))
        x0, y0 = tr[0].split(",")
        a(f'''  <g transform="translate({x0},{y0})"><animateTransform attributeName="transform" type="translate" values="{";".join(tr)}" dur="{dur}s" repeatCount="indefinite"/><animate attributeName="opacity" values="{";".join(op)}" dur="{dur}s" repeatCount="indefinite"/>
    <circle r="7" fill="{col}" opacity=".35" filter="url(#blur3)"/><rect x="-6" y="-1.2" width="12" height="2.4" rx="1" fill="{col}" opacity=".8"/><circle r="2.6" fill="#fff"/></g>''')

    # HUD: rotating tick ring, scanner arc, brackets, readouts
    a(f'''  <g opacity=".55">
    <circle cx="{cx}" cy="{cy}" r="{R + 14}" fill="none" stroke="#94a3b8" stroke-width="1" stroke-dasharray="1 5.5" opacity=".5"><animateTransform attributeName="transform" type="rotate" values="0 {cx} {cy};360 {cx} {cy}" dur="120s" repeatCount="indefinite"/></circle>
    <circle cx="{cx}" cy="{cy}" r="{R + 14}" fill="none" stroke="{CYAN}" stroke-width="2" pathLength="360" stroke-dasharray="38 322" stroke-linecap="round" filter="url(#glow)"><animateTransform attributeName="transform" type="rotate" values="0 {cx} {cy};360 {cx} {cy}" dur="8s" repeatCount="indefinite"/></circle>
  </g>''')
    bx0, by0, bx1, by1, L = cx - R - 44, cy - R - 34, cx + R + 44, cy + R + 34, 16
    a(f'  <path d="M{bx0},{by0 + L} V{by0} H{bx0 + L} M{bx1 - L},{by0} H{bx1} V{by0 + L} M{bx1},{by1 - L} V{by1} H{bx1 - L} M{bx0 + L},{by1} H{bx0} V{by1 - L}" fill="none" stroke="#94a3b8" stroke-width="1.2" opacity=".45"/>')
    a(f'''  <g class="mono" font-size="10.5" letter-spacing="1.6" fill="#94a3b8">
    <text x="{bx0 + 4}" y="{by0 - 10}"><tspan fill="{CYAN}">◉</tspan> SENSOR GRID · 07 SITES · 08 PROTOCOLS</text>
    <text x="{bx1 - 4}" y="{by1 + 20}" text-anchor="end">LIVE DECEPTION <tspan fill="{PINK}" class="blink">●</tspan> 5.7M REQS · 96.3% NON-LLM</text>
  </g>''')

    # ---- left column
    x0 = 72
    a(f'''  <g class="in d1">
    <circle cx="{x0 + 5}" cy="88" r="4.5" fill="{GREEN}" class="pulse"/>
    <circle cx="{x0 + 5}" cy="88" r="4.5" fill="none" stroke="{GREEN}"><animate attributeName="r" values="4.5;12" dur="2.4s" repeatCount="indefinite"/><animate attributeName="opacity" values=".7;0" dur="2.4s" repeatCount="indefinite"/></circle>
    <text x="{x0 + 20}" y="92.5" class="mono" font-size="13" letter-spacing="3" fill="#a5b4fc">AI SECURITY RESEARCH  ·  APPLIED AI R&amp;D</text>
  </g>
  <text x="{x0 - 3}" y="172" class="sans in d2" font-size="80" font-weight="800" letter-spacing="-2.5" fill="url(#nameA)">Ashish</text>
  <text x="{x0 - 3}" y="252" class="sans in d3" font-size="80" font-weight="800" letter-spacing="-2.5" fill="url(#nameB)">Kharbanda</text>
  <g class="sans in d4" font-size="19" fill="#94a3b8">
    <text x="{x0}" y="300">I pull hard problems apart until a <tspan fill="#e2e8f0">simpler, leaner,</tspan></text>
    <text x="{x0}" y="327">or <tspan fill="#e2e8f0">more honest</tspan> way to solve them shows up.</text>
  </g>''')

    # typing line
    phrases = [
        "LLM honeypots that deceive live attackers",
        "zero-shot weapon detection on 8×H200",
        "agentic SOC models with hard guardrails",
        "live CVE attention ranking · vulnsocial",
        "mechanistic interpretability of refusal",
    ]
    fs, cw = 16, 16 * 0.602
    px = x0 + 82
    S = 4.4
    T = S * len(phrases)
    times, widths = [], []
    for i, ph in enumerate(phrases):
        t0 = S * i
        L_ = len(ph)
        for c in range(L_ + 1):
            times.append(t0 + 0.05 + c * (1.25 / L_))
            widths.append(c * cw)
        hold_end = t0 + 3.75
        for c in range(L_ - 1, -1, -3):
            hold_end += 0.03
            times.append(hold_end)
            widths.append(c * cw)
        times.append(hold_end + 0.03)
        widths.append(0)
    times = [0.0] + times
    widths = [0.0] + widths
    kt = ";".join(f"{t / T:.4f}" for t in times)
    wv = ";".join(f(w) for w in widths)
    cv = ";".join(f(px + w + 1) for w in widths)
    w0 = len(phrases[0]) * cw
    a(f'''  <g class="in d5">
    <rect x="{x0 - 10}" y="352" width="{px - x0 + 440}" height="34" rx="8" fill="#0b1226" stroke="#1e293b"/>
    <text x="{x0 + 2}" y="374" class="mono" font-size="{fs}" fill="{GREEN}">~/now ›</text>
    <clipPath id="typeClip"><rect x="{px}" y="356" width="{f(w0)}" height="26"><animate attributeName="width" values="{wv}" keyTimes="{kt}" calcMode="discrete" dur="{T}s" repeatCount="indefinite"/></rect></clipPath>
    <g clip-path="url(#typeClip)" class="mono" font-size="{fs}" fill="#e2e8f0">''')
    for i, ph in enumerate(phrases):
        if i == 0:
            anim = f'<animate attributeName="opacity" values="1;0" keyTimes="0;{S / T:.4f}" calcMode="discrete" dur="{T}s" repeatCount="indefinite"/>'
            o = 1
        else:
            anim = f'<animate attributeName="opacity" values="0;1;0" keyTimes="0;{S * i / T:.4f};{S * (i + 1) / T:.4f}" calcMode="discrete" dur="{T}s" repeatCount="indefinite"/>'
            o = 0
        a(f'      <text x="{px}" y="374" opacity="{o}">{ph}{anim}</text>')
    a(f'''    </g>
    <rect x="{f(px + w0 + 1)}" y="360" width="9" height="18" rx="1.5" fill="{CYAN}" class="blink"><animate attributeName="x" values="{cv}" keyTimes="{kt}" calcMode="discrete" dur="{T}s" repeatCount="indefinite"/></rect>
  </g>''')

    # stat chips
    chips = [("5.7M", "attacker reqs", "deceived", PINK), ("8×H200", "air-gapped", "VLM lab", AMBER),
             ("3B–20B", "security LLMs", "trained", VIOLET), ("100k+", "VulnSocial", "organic views", CYAN)]
    cwid, gap, cy0 = 136, 12, 410
    for i, (v, l1, l2, col) in enumerate(chips):
        x = x0 - 10 + i * (cwid + gap)
        a(f'''  <g class="in d{6 if i < 2 else 7}">
    <rect x="{x}" y="{cy0}" width="{cwid}" height="78" rx="12" fill="url(#chip)" stroke="#ffffff" stroke-opacity=".08"/>
    <rect x="{x + 14}" y="{cy0}" width="28" height="2" rx="1" fill="{col}"/>
    <text x="{x + 14}" y="{cy0 + 34}" class="sans" font-size="25" font-weight="700" fill="#f8fafc" letter-spacing="-.5">{v}</text>
    <text x="{x + 14}" y="{cy0 + 53}" class="mono" font-size="10.5" letter-spacing=".6" fill="#94a3b8">{l1.upper()}</text>
    <text x="{x + 14}" y="{cy0 + 67}" class="mono" font-size="10.5" letter-spacing=".6" fill="#64748b">{l2.upper()}</text>
  </g>''')
    a(f'''  <clipPath id="chipsClip"><rect x="{x0 - 10}" y="{cy0}" width="{4 * cwid + 3 * gap}" height="78"/></clipPath>
  <g clip-path="url(#chipsClip)"><rect x="-200" y="{cy0}" width="160" height="78" fill="url(#shine)" transform="skewX(-20)"><animateTransform attributeName="transform" type="translate" values="0,0;900,0;900,0" keyTimes="0;.35;1" dur="7s" repeatCount="indefinite"/></rect></g>''')

    a(f'''  <text x="{x0}" y="528" class="mono in d7" font-size="11" letter-spacing="2.2" fill="#64748b">NAUSS  ·  MSc SOUTHAMPTON, TOP OF COHORT  ·  OSINT TRAINER FOR INTERPOL</text>''')

    a("  </g>")
    a(f'  <rect x=".5" y=".5" width="{W - 1}" height="{H - 1}" rx="23.5" fill="none" stroke="url(#hborder)"/>')
    a("</svg>")
    return "\n".join(out)


# ---------------------------------------------------------------- pillars
def pillars():
    W, H = 1280, 520
    out = []
    a = out.append
    a(f"""<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" width="{W}" height="{H}" role="img" aria-labelledby="t d">
  <title id="t">What I build</title>
  <desc id="d">LLM honeypots, zero-shot aerial weapon vision, agentic SOC models and live threat intelligence.</desc>
  <style>
    .sans {{ font-family: {SANS}; }}
    .mono {{ font-family: {MONO}; }}
    .blink {{ animation: blink 1.05s steps(1) infinite; }}
    .in {{ animation: rise .9s cubic-bezier(.2,.7,.2,1) both; }}
    @keyframes blink {{ 0% {{ opacity: 1 }} 50% {{ opacity: 0 }} }}
    @keyframes rise {{ from {{ opacity: 0; transform: translateY(18px); }} to {{ opacity: 1; transform: none; }} }}
    @media (prefers-reduced-motion: reduce) {{ .in {{ animation: none; }} }}
  </style>
  <defs>{card_defs("p")}
    <clipPath id="pcard"><rect width="{W}" height="{H}" rx="24"/></clipPath>
    <filter id="pblur" x="-50%" y="-50%" width="200%" height="200%"><feGaussianBlur stdDeviation="7"/></filter>
    <filter id="pglow" x="-50%" y="-50%" width="200%" height="200%"><feGaussianBlur stdDeviation="2" result="b"/><feMerge><feMergeNode in="b"/><feMergeNode in="SourceGraphic"/></feMerge></filter>
    <linearGradient id="bus" x1="0" y1="0" x2="1" y2="0">
      <stop offset="0" stop-color="{CYAN}" stop-opacity="0"/><stop offset=".15" stop-color="{CYAN}" stop-opacity=".5"/><stop offset=".85" stop-color="{VIOLET}" stop-opacity=".5"/><stop offset="1" stop-color="{VIOLET}" stop-opacity="0"/>
    </linearGradient>
    <radialGradient id="pglowTop" cx=".5" cy="0" r=".9"><stop offset="0" stop-color="{VIOLET}" stop-opacity=".10"/><stop offset="1" stop-color="{VIOLET}" stop-opacity="0"/></radialGradient>
  </defs>
  <g clip-path="url(#pcard)">
  <rect width="{W}" height="{H}" fill="url(#pbg)"/>
  <rect width="{W}" height="{H}" fill="url(#pglowTop)"/>
  <rect width="{W}" height="{H}" fill="url(#pnoise)"/>
  <text x="72" y="66" class="mono" font-size="13" letter-spacing="3" fill="{CYAN}">// WHAT I BUILD</text>
  <text x="{W - 72}" y="66" class="mono" font-size="11" letter-spacing="2" fill="#64748b" text-anchor="end">AI SECURITY SYSTEMS THAT HOLD UP IN THE REAL WORLD</text>
  <line x1="72" y1="84" x2="{W - 72}" y2="84" stroke="#fff" stroke-opacity=".06"/>""")

    cols = [
        ("01", "DECEPTION", "LLM Honeypots", PINK, "hive",
         ["An LLM that impersonates a live OS", "across 8 protocols. 7 sites, 5.7M", "attacker requests, $300k → $5k."]),
        ("02", "PERCEPTION", "Aerial Weapon Vision", AMBER, "reticle",
         ["Air-gapped frontier VLMs label drone", "RGB + thermal feeds, distilling a", "60 FPS detector every hour."]),
        ("03", "AUTONOMY", "Agentic SOC", VIOLET, "shield",
         ["3B–20B security models trained on", "real analyst SOPs, every action", "behind deterministic guardrails."]),
        ("04", "INTELLIGENCE", "Threat Intel", CYAN, "radar",
         ["VulnSocial ranks CVEs by live exploit", "momentum. OSINT flows into STIX 2.1", "graphs. 100k+ organic views."]),
    ]
    colw = (W - 144) / 4
    bus_y = 300

    # data bus behind blocks
    a(f'  <line x1="80" y1="{bus_y}" x2="{W - 80}" y2="{bus_y}" stroke="url(#bus)" stroke-width="1"/>')
    for k in range(3):
        a(f'  <rect x="0" y="{bus_y - 1}" width="70" height="2" rx="1" fill="#fff" opacity=".7" filter="url(#pglow)"><animateTransform attributeName="transform" type="translate" values="40,0;{W - 110},0" dur="4.5s" begin="-{k * 1.5:.1f}s" repeatCount="indefinite"/><animate attributeName="opacity" values="0;.8;.8;0" keyTimes="0;.1;.9;1" dur="4.5s" begin="-{k * 1.5:.1f}s" repeatCount="indefinite"/></rect>')

    for i, (num, kicker, title, col, icon, desc) in enumerate(cols):
        cx = 72 + colw * (i + 0.5)
        ty, hw = 170, 92
        hh = hw * math.tan(math.radians(30))
        d = 38
        k1, k2 = hw / 100, hh / 100
        mtx = f"matrix({k1:.4f} {k2:.4f} {-k1:.4f} {k2:.4f} {f(cx)} {ty})"
        fb = -1.25 * i
        a(f'  <g class="in" style="animation-delay:{0.1 + i * 0.12:.2f}s">')
        # bus node
        a(f'  <circle cx="{f(cx)}" cy="{bus_y}" r="3.5" fill="#0a0f1f" stroke="{col}" stroke-width="1.2"/>')
        # shadow
        a(f'  <ellipse cx="{f(cx)}" cy="{f(ty + hh + d + 34)}" rx="78" ry="13" fill="{col}" opacity=".16" filter="url(#pblur)"><animate attributeName="rx" values="78;66;78" dur="5s" begin="{fb}s" repeatCount="indefinite"/><animate attributeName="opacity" values=".18;.09;.18" dur="5s" begin="{fb}s" repeatCount="indefinite"/></ellipse>')
        a(f'  <g><animateTransform attributeName="transform" type="translate" values="0,0;0,-9;0,0" dur="5s" begin="{fb}s" keySplines=".45 0 .55 1;.45 0 .55 1" calcMode="spline" repeatCount="indefinite"/>')
        # light beam
        a(f'''    <defs><linearGradient id="beam{i}" x1="0" y1="1" x2="0" y2="0"><stop offset="0" stop-color="{col}" stop-opacity=".28"/><stop offset="1" stop-color="{col}" stop-opacity="0"/></linearGradient>
      <linearGradient id="top{i}" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="{lerp_hex('#1c2747', col, .18)}"/><stop offset="1" stop-color="#0c1328"/></linearGradient>
      <linearGradient id="lf{i}" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="{lerp_hex('#111a33', col, .10)}"/><stop offset="1" stop-color="#090e1d"/></linearGradient>
      <linearGradient id="rf{i}" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#0a1022"/><stop offset="1" stop-color="#05080f"/></linearGradient></defs>''')
        a(f'    <path d="M{f(cx - 34)},{ty} L{f(cx - 22)},{ty - 72} L{f(cx + 22)},{ty - 72} L{f(cx + 34)},{ty} Z" fill="url(#beam{i})"><animate attributeName="opacity" values=".8;1;.6;1;.8" dur="3.3s" begin="{fb}s" repeatCount="indefinite"/></path>')
        for pidx in range(5):
            px = cx + random.uniform(-22, 22)
            pdur = random.uniform(2.6, 4.2)
            a(f'    <circle cx="{f(px)}" cy="{ty}" r="{random.choice([1, 1.3, 1.6])}" fill="{col}"><animate attributeName="cy" values="{ty};{ty - 72}" dur="{pdur:.1f}s" begin="-{random.uniform(0, pdur):.1f}s" repeatCount="indefinite"/><animate attributeName="opacity" values="0;.9;0" dur="{pdur:.1f}s" begin="-{random.uniform(0, pdur):.1f}s" repeatCount="indefinite"/></circle>')
        # faces
        top = f"M{f(cx)},{f(ty - hh)} L{f(cx + hw)},{ty} L{f(cx)},{f(ty + hh)} L{f(cx - hw)},{ty} Z"
        left = f"M{f(cx - hw)},{ty} L{f(cx)},{f(ty + hh)} L{f(cx)},{f(ty + hh + d)} L{f(cx - hw)},{ty + d} Z"
        right = f"M{f(cx + hw)},{ty} L{f(cx)},{f(ty + hh)} L{f(cx)},{f(ty + hh + d)} L{f(cx + hw)},{ty + d} Z"
        a(f'    <path d="{left}" fill="url(#lf{i})"/>')
        a(f'    <path d="{right}" fill="url(#rf{i})"/>')
        # side-face detail: vent slots + status LED
        for s in range(4):
            a(f'    <path d="M{f(cx + 14 + s * 9)},{f(ty + hh - 7 - s * 5.2 + 12)} l0,{d - 22}" stroke="#fff" stroke-opacity=".06" stroke-width="3" stroke-linecap="round"/>')
        a(f'    <circle cx="{f(cx - hw + 16)}" cy="{f(ty + 20 + 9.2)}" r="2" fill="{col}" class="blink" style="animation-delay:{i * 0.3:.1f}s"/>')
        a(f'    <path d="{top}" fill="url(#top{i})"/>')
        # top-face grid + icon in local [-50,50] space
        a(f'    <g transform="{mtx}">')
        grid = " ".join(f"M{g},-50 V50 M-50,{g} H50" for g in range(-30, 31, 20))
        a(f'      <path d="{grid}" stroke="#fff" stroke-opacity=".05" stroke-width="1.1" fill="none"/>')
        a(icon_svg(icon, col))
        a("    </g>")
        # edges
        a(f'    <path d="{top}" fill="none" stroke="{col}" stroke-opacity=".75" stroke-width="1.2" stroke-linejoin="round"/>')
        a(f'    <path d="M{f(cx - hw)},{ty} V{ty + d} L{f(cx)},{f(ty + hh + d)} L{f(cx + hw)},{ty + d} V{ty} M{f(cx)},{f(ty + hh)} V{f(ty + hh + d)}" fill="none" stroke="#fff" stroke-opacity=".10" stroke-width="1" stroke-linejoin="round"/>')
        a(f'    <path d="M{f(cx - hw)},{ty} L{f(cx)},{f(ty + hh)} L{f(cx + hw)},{ty}" fill="none" stroke="{col}" stroke-opacity=".9" stroke-width="1.4" filter="url(#pglow)"/>')
        a("  </g>")
        # text
        tx = cx - colw / 2 + 22
        a(f'''  <text x="{f(tx)}" y="348" class="mono" font-size="12" letter-spacing="2.4" fill="{col}">{num} — {kicker}</text>
  <text x="{f(tx)}" y="380" class="sans" font-size="23" font-weight="700" letter-spacing="-.4" fill="#f8fafc">{title}</text>''')
        for j, line in enumerate(desc):
            a(f'  <text x="{f(tx)}" y="{410 + j * 21}" class="sans" font-size="14.5" fill="#94a3b8">{line}</text>')
        a("  </g>")

    # NOW strip
    a(f'''  <line x1="72" y1="478" x2="{W - 72}" y2="478" stroke="#fff" stroke-opacity=".06"/>
  <g class="mono" font-size="12" letter-spacing="1.8">
    <circle cx="78" cy="498" r="4" fill="{GREEN}" class="blink"/>
    <text x="92" y="502" fill="{GREEN}">NOW</text>
    <text x="134" y="502" fill="#cbd5e1">MECHANISTIC INTERPRETABILITY  <tspan fill="#64748b">— WHY MODELS REFUSE, ONE LAYER AT A TIME</tspan></text>
    <text x="{W - 72}" y="502" fill="#64748b" text-anchor="end">ASHISH.VULNSOCIAL.COM ↗</text>
  </g>''')
    a("  </g>")
    a(f'  <rect x=".5" y=".5" width="{W - 1}" height="{H - 1}" rx="23.5" fill="none" stroke="url(#pborder)"/>')
    a("</svg>")
    return "\n".join(out)


def icon_svg(kind, col):
    if kind == "hive":
        s = 13
        parts = []
        cells = [(0, 0), (1, 0), (-1, 0), (0.5, 0.866), (-0.5, 0.866), (0.5, -0.866), (-0.5, -0.866)]
        for n, (qx, qy) in enumerate(cells):
            hx, hy = qx * s * 1.9, qy * s * 1.9
            pts = " ".join(f"{f(hx + s * math.cos(math.radians(60 * k + 30)))},{f(hy + s * math.sin(math.radians(60 * k + 30)))}" for k in range(6))
            if n == 0:
                parts.append(f'<polygon points="{pts}" fill="{col}" fill-opacity=".85"><animate attributeName="fill-opacity" values=".85;.35;.85" dur="2.2s" repeatCount="indefinite"/></polygon>')
            else:
                parts.append(f'<polygon points="{pts}" fill="{col}" fill-opacity=".08" stroke="{col}" stroke-width="1.6"><animate attributeName="fill-opacity" values=".06;.4;.06" dur="2.2s" begin="{n * 0.25:.2f}s" repeatCount="indefinite"/></polygon>')
        return "      " + "".join(parts)
    if kind == "reticle":
        return f'''      <circle r="34" fill="none" stroke="{col}" stroke-width="1.6" stroke-opacity=".7"/>
      <circle r="20" fill="none" stroke="{col}" stroke-width="1.4" stroke-dasharray="4 4"><animateTransform attributeName="transform" type="rotate" values="0;-360" dur="10s" repeatCount="indefinite"/></circle>
      <path d="M-44,0 H-26 M26,0 H44 M0,-44 V-26 M0,26 V44" stroke="{col}" stroke-width="2"/>
      <path d="M0,0 L34,0 A34,34 0 0,0 24,-24 Z" fill="{col}" fill-opacity=".25"><animateTransform attributeName="transform" type="rotate" values="0;360" dur="3s" repeatCount="indefinite"/></path>
      <rect x="6" y="8" width="16" height="12" fill="none" stroke="#fff" stroke-width="1.4"><animate attributeName="opacity" values="0;1;1;0" keyTimes="0;.2;.8;1" dur="3s" repeatCount="indefinite"/></rect>
      <circle r="3" fill="{col}"/>'''
    if kind == "shield":
        orb = "".join(f'<circle r="3.2" fill="{col}" transform="rotate({k * 72}) translate(40 0)"/>' for k in range(5))
        return f'''      <path d="M0,-30 L24,-20 V2 C24,18 12,27 0,32 C-12,27 -24,18 -24,2 V-20 Z" fill="{col}" fill-opacity=".14" stroke="{col}" stroke-width="2" stroke-linejoin="round"/>
      <path d="M-10,1 L-2,9 L12,-8" fill="none" stroke="#fff" stroke-width="2.6" stroke-linecap="round" stroke-linejoin="round" pathLength="1" stroke-dasharray="1 1"><animate attributeName="stroke-dashoffset" values="1;0;0;1" keyTimes="0;.25;.85;1" dur="3.6s" repeatCount="indefinite"/></path>
      <circle r="40" fill="none" stroke="{col}" stroke-opacity=".3" stroke-dasharray="2 4"/>
      <g>{orb}<animateTransform attributeName="transform" type="rotate" values="0;360" dur="14s" repeatCount="indefinite"/></g>'''
    if kind == "radar":
        blips = "".join(
            f'<circle cx="{x}" cy="{y}" r="2.6" fill="#fff"><animate attributeName="opacity" values="0;1;0" dur="3s" begin="{b}s" repeatCount="indefinite"/></circle>'
            for x, y, b in ((18, -14, 0.35), (-22, 10, 1.6), (8, 26, 2.3), (-12, -26, 0.9)))
        return f'''      <circle r="40" fill="none" stroke="{col}" stroke-opacity=".6" stroke-width="1.4"/>
      <circle r="27" fill="none" stroke="{col}" stroke-opacity=".4"/>
      <circle r="14" fill="none" stroke="{col}" stroke-opacity=".3"/>
      <path d="M-40,0 H40 M0,-40 V40" stroke="{col}" stroke-opacity=".25"/>
      <g><path d="M0,0 L40,0 A40,40 0 0,0 28.3,-28.3 Z" fill="{col}" fill-opacity=".35"/><line x2="40" stroke="{col}" stroke-width="2"/><animateTransform attributeName="transform" type="rotate" values="0;360" dur="3s" repeatCount="indefinite"/></g>
      {blips}
      <circle r="3" fill="{col}"/>'''
    return ""


# ---------------------------------------------------------------- vulnsocial showcase
def showcase():
    import base64
    W, H = 1280, 600
    jpg = os.path.join(ASSETS, "src", "vulnsocial.jpg")
    b64 = base64.b64encode(open(jpg, "rb").read()).decode()
    ww, ih, bar = 720, 450, 34          # window width, image height, title bar
    wh = ih + bar
    out = []
    a = out.append
    a(f"""<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" width="{W}" height="{H}" role="img" aria-labelledby="t d">
  <title id="t">VulnSocial</title>
  <desc id="d">VulnSocial.com: live CVEs ranked by researcher velocity, public PoC drops, active exploitation and patch availability.</desc>
  <style>
    .sans {{ font-family: {SANS}; }}
    .mono {{ font-family: {MONO}; }}
    .in {{ animation: rise .9s cubic-bezier(.2,.7,.2,1) both; }}
    .d1 {{ animation-delay: .05s }} .d2 {{ animation-delay: .18s }} .d3 {{ animation-delay: .3s }} .d4 {{ animation-delay: .45s }} .d5 {{ animation-delay: .6s }}
    .win {{ animation: winIn 1.4s cubic-bezier(.2,.7,.2,1) both; }}
    .blink {{ animation: blink 1.05s steps(1) infinite; }}
    @keyframes rise {{ from {{ opacity: 0; transform: translateY(16px); }} to {{ opacity: 1; transform: none; }} }}
    @keyframes winIn {{ from {{ opacity: 0; transform: translate(40px, 30px); }} to {{ opacity: 1; transform: none; }} }}
    @keyframes blink {{ 0% {{ opacity: 1 }} 50% {{ opacity: 0 }} }}
    @media (prefers-reduced-motion: reduce) {{ .in, .win {{ animation: none; }} }}
  </style>
  <defs>{card_defs("s")}
    <clipPath id="scard"><rect width="{W}" height="{H}" rx="24"/></clipPath>
    <clipPath id="winClip"><rect width="{ww}" height="{wh}" rx="14"/></clipPath>
    <radialGradient id="sglow" cx="930" cy="300" r="520" gradientUnits="userSpaceOnUse"><stop offset="0" stop-color="{AMBER}" stop-opacity=".10"/><stop offset=".5" stop-color="{VIOLET}" stop-opacity=".05"/><stop offset="1" stop-color="{VIOLET}" stop-opacity="0"/></radialGradient>
    <linearGradient id="gloss" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="#fff" stop-opacity=".10"/><stop offset=".35" stop-color="#fff" stop-opacity="0"/></linearGradient>
    <linearGradient id="wedge" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="{CYAN}" stop-opacity=".9"/><stop offset=".5" stop-color="#fff" stop-opacity=".1"/><stop offset="1" stop-color="{AMBER}" stop-opacity=".7"/></linearGradient>
    <linearGradient id="sweep" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#fff" stop-opacity="0"/><stop offset=".9" stop-color="#fff" stop-opacity=".05"/><stop offset="1" stop-color="{CYAN}" stop-opacity=".35"/></linearGradient>
    <filter id="sblur" x="-50%" y="-50%" width="200%" height="200%"><feGaussianBlur stdDeviation="16"/></filter>
    <filter id="sglowf" x="-50%" y="-50%" width="200%" height="200%"><feGaussianBlur stdDeviation="2" result="b"/><feMerge><feMergeNode in="b"/><feMergeNode in="SourceGraphic"/></feMerge></filter>
  </defs>
  <g clip-path="url(#scard)">
  <rect width="{W}" height="{H}" fill="url(#sbg)"/>
  <rect width="{W}" height="{H}" fill="url(#sglow)"/>
  <rect width="{W}" height="{H}" fill="url(#snoise)"/>""")

    # dotted backdrop grid on the right
    a(f'  <g fill="#94a3b8" opacity=".10">' + "".join(
        f'<circle cx="{x}" cy="{y}" r="1"/>' for x in range(600, W, 28) for y in range(28, H, 28)) + "</g>")

    # left column
    x0 = 72
    a(f"""  <text x="{x0}" y="92" class="mono in d1" font-size="13" letter-spacing="3" fill="{AMBER}">// SOLO PRODUCT · LIVE</text>
  <text x="{x0 - 2}" y="160" class="sans in d2" font-size="60" font-weight="800" letter-spacing="-2" fill="#f8fafc">Vuln<tspan fill="{AMBER}">Social</tspan></text>
  <text x="{x0}" y="198" class="sans in d2" font-size="21" fill="#e2e8f0">See what&#8217;s weaponizing across your stack.</text>
  <g class="sans in d3" font-size="16" fill="#94a3b8">
    <text x="{x0}" y="244">Static CVSS treats a theoretical 9.8 the same</text>
    <text x="{x0}" y="268">as a 5.5 being exploited right now. VulnSocial</text>
    <text x="{x0}" y="292">ranks CVEs by live PoC momentum, active</text>
    <text x="{x0}" y="316">exploitation and attacker attention.</text>
  </g>""")
    feats = [(PINK, "Actively exploited · CISA KEV"), (AMBER, "Public PoC drops &amp; exploit tooling"),
             (CYAN, "Researcher velocity &amp; chatter"), (GREEN, "Patch readiness per vendor / stack")]
    for i, (col, txt) in enumerate(feats):
        y = 360 + i * 30
        a(f'  <g class="in d4"><rect x="{x0}" y="{y - 11}" width="12" height="12" rx="3" fill="{col}" fill-opacity=".18" stroke="{col}"/><text x="{x0 + 24}" y="{y}" class="mono" font-size="13" letter-spacing=".5" fill="#cbd5e1">{txt}</text></g>')
    a(f"""  <g class="in d5">
    <rect x="{x0}" y="490" width="228" height="46" rx="23" fill="{AMBER}" fill-opacity=".12" stroke="{AMBER}" stroke-opacity=".7"/>
    <text x="{x0 + 24}" y="519" class="sans" font-size="16" font-weight="700" fill="#fde68a">Open vulnsocial.com ↗</text>
    <text x="{x0 + 250}" y="511" class="mono" font-size="12" letter-spacing="1.5" fill="#64748b">100K+ ORGANIC VIEWS</text>
    <text x="{x0 + 250}" y="529" class="mono" font-size="12" letter-spacing="1.5" fill="#64748b">ZERO LOGIN</text>
  </g>""")

    # 3D window: stacked ghost layers give it depth, skew gives the angle
    a(f'  <ellipse cx="930" cy="560" rx="300" ry="26" fill="#000" opacity=".55" filter="url(#sblur)"/>')
    a(f'  <ellipse cx="930" cy="556" rx="240" ry="10" fill="{AMBER}" opacity=".12" filter="url(#sblur)"/>')
    a('  <g class="win"><g>')
    a('    <animateTransform attributeName="transform" type="translate" values="0,0;0,-8;0,0" dur="6s" calcMode="spline" keySplines=".45 0 .55 1;.45 0 .55 1" repeatCount="indefinite"/>')
    a('    <g transform="translate(598 136) skewY(-6) scale(.86)">')
    for k, (col, op) in enumerate(((VIOLET, .10), (CYAN, .16), (AMBER, .22))):
        off = (3 - k) * 18
        a(f'      <rect x="{-off}" y="{off}" width="{ww}" height="{wh}" rx="14" fill="#0a0f1f" fill-opacity=".9" stroke="{col}" stroke-opacity="{op + .2:.2f}"/>')
    a(f"""      <g clip-path="url(#winClip)">
        <rect width="{ww}" height="{wh}" fill="#0b0b0f"/>
        <image href="data:image/jpeg;base64,{b64}" x="0" y="{bar}" width="{ww}" height="{ih}" preserveAspectRatio="xMidYMin slice"/>
        <rect width="{ww}" height="{bar}" fill="#16161c"/>
        <line x1="0" y1="{bar}" x2="{ww}" y2="{bar}" stroke="#fff" stroke-opacity=".06"/>
        <circle cx="20" cy="17" r="5.5" fill="#ff5f57"/><circle cx="38" cy="17" r="5.5" fill="#febc2e"/><circle cx="56" cy="17" r="5.5" fill="#28c840"/>
        <rect x="{ww / 2 - 130}" y="8" width="260" height="19" rx="9.5" fill="#0c0c10" stroke="#fff" stroke-opacity=".06"/>
        <text x="{ww / 2}" y="21.5" text-anchor="middle" class="sans" font-size="11.5" fill="#a1a1aa">&#128274; vulnsocial.com</text>
        <rect x="0" y="{bar}" width="{ww}" height="90" fill="url(#sweep)"><animateTransform attributeName="transform" type="translate" values="0,-90;0,{ih};0,{ih}" keyTimes="0;.55;1" dur="6.5s" repeatCount="indefinite"/></rect>
        <rect width="{ww}" height="{wh}" fill="url(#gloss)"/>
      </g>
      <rect x=".5" y=".5" width="{ww - 1}" height="{wh - 1}" rx="13.5" fill="none" stroke="url(#wedge)" stroke-width="1.4"/>
    </g>
  </g></g>""")

    # floating signal chips (outside the skew so text stays crisp)
    chips = [(1056, 112, PINK, "ACTIVELY EXPLOITED", 0), (566, 300, AMBER, "PUBLIC PoC DROP", -2), (1062, 476, GREEN, "PATCH READY", -4)]
    for x, y, col, txt, b in chips:
        w = 36 + len(txt) * 8.4
        a(f"""  <g class="in d5"><g><animateTransform attributeName="transform" type="translate" values="0,0;0,-6;0,0" dur="4.5s" begin="{b}s" calcMode="spline" keySplines=".45 0 .55 1;.45 0 .55 1" repeatCount="indefinite"/>
    <rect x="{x}" y="{y}" width="{f(w)}" height="30" rx="15" fill="#0a0f1f" fill-opacity=".92" stroke="{col}" stroke-opacity=".8"/>
    <circle cx="{x + 16}" cy="{y + 15}" r="4" fill="{col}" class="blink"/>
    <text x="{x + 28}" y="{y + 19.5}" class="mono" font-size="11.5" letter-spacing="1.2" fill="#e2e8f0">{txt}</text></g></g>""")

    a("  </g>")
    a(f'  <rect x=".5" y=".5" width="{W - 1}" height="{H - 1}" rx="23.5" fill="none" stroke="url(#sborder)"/>')
    a("</svg>")
    return "\n".join(out)


# ---------------------------------------------------------------- link pills
def pill(label, sub, glyph, col):
    w = int(74 + len(label) * 8.7)
    h = 48
    return f"""<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w} {h}" width="{w}" height="{h}" role="img" aria-label="{label}">
  <defs>
    <linearGradient id="b" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="{col}" stop-opacity=".8"/><stop offset="1" stop-color="#ffffff" stop-opacity=".08"/></linearGradient>
    <linearGradient id="s" x1="0" y1="0" x2="1" y2="0"><stop offset="0" stop-color="#fff" stop-opacity="0"/><stop offset=".5" stop-color="#fff" stop-opacity=".12"/><stop offset="1" stop-color="#fff" stop-opacity="0"/></linearGradient>
    <clipPath id="c"><rect width="{w}" height="{h}" rx="{h / 2}"/></clipPath>
  </defs>
  <g clip-path="url(#c)">
    <rect width="{w}" height="{h}" fill="#0a0f1f"/>
    <rect x="-80" width="60" height="{h}" fill="url(#s)" transform="skewX(-20)"><animateTransform attributeName="transform" type="translate" values="0,0;{w + 160},0;{w + 160},0" keyTimes="0;.4;1" dur="5s" repeatCount="indefinite"/></rect>
  </g>
  <rect x=".75" y=".75" width="{w - 1.5}" height="{h - 1.5}" rx="{h / 2 - .75}" fill="none" stroke="url(#b)" stroke-width="1.5"/>
  <circle cx="24" cy="24" r="14" fill="{col}" fill-opacity=".14" stroke="{col}" stroke-opacity=".6"/>
  <text x="24" y="28.5" text-anchor="middle" font-family="{SANS}" font-size="13" font-weight="800" fill="{col}">{glyph}</text>
  <text x="48" y="29" font-family="{SANS}" font-size="15" font-weight="600" fill="#f1f5f9">{label}</text>
</svg>"""


def main():
    files = {
        "hero.svg": hero(),
        "pillars.svg": pillars(),
        "vulnsocial.svg": showcase(),
        "link-site.svg": pill("ashish.vulnsocial.com", "", "↗", CYAN),
        "link-vulnsocial.svg": pill("VulnSocial", "", "⚡", AMBER),
        "link-linkedin.svg": pill("LinkedIn", "", "in", "#60a5fa"),
        "link-medium.svg": pill("Medium", "", "M", "#e2e8f0"),
    }
    for name, svg in files.items():
        p = os.path.join(ASSETS, name)
        with open(p, "w", encoding="utf-8") as fh:
            fh.write(svg)
        print(f"{name:22s} {len(svg.encode()) / 1024:7.1f} KB")


if __name__ == "__main__":
    main()
