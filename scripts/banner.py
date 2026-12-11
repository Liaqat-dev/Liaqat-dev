"""Profile banner: an animated replay of real requests through the stack.

Text is converted to paths so it renders the same everywhere. Needs fonttools and
local copies of IBM Plex Sans and Cascadia Mono (both SIL OFL); edit the paths below.
Usage: python scripts/banner.py assets
"""
import sys
from fontTools.ttLib import TTFont
from fontTools.pens.svgPathPen import SVGPathPen
from fontTools.pens.transformPen import TransformPen

PLEX = "C:/Users/liaqa/Desktop/guardgo-mobile/node_modules/@expo-google-fonts/ibm-plex-sans/{w}/IBMPlexSans_{w}.ttf"
FONTS = {
    "sans": TTFont(PLEX.format(w="400Regular")),
    "sans500": TTFont(PLEX.format(w="500Medium")),
    "sans600": TTFont(PLEX.format(w="600SemiBold")),
    "mono": TTFont("C:/Windows/Fonts/CascadiaMono.ttf"),
}

def kern_pairs(font):
    pairs = {}
    if "GPOS" not in font:
        return pairs
    gpos = font["GPOS"].table
    for lookup in gpos.LookupList.Lookup:
        if lookup.LookupType not in (2, 9):
            continue
        for st in lookup.SubTable:
            if lookup.LookupType == 9:
                st = st.ExtSubTable
                if st.LookupType != 2:
                    continue
            cov = st.Coverage.glyphs
            if st.Format == 1:
                for i, first in enumerate(cov):
                    for pvr in st.PairSet[i].PairValueRecord:
                        v = getattr(pvr.Value1, "XAdvance", 0) if pvr.Value1 else 0
                        if v:
                            pairs.setdefault((first, pvr.SecondGlyph), v)
            elif st.Format == 2:
                cd1 = st.ClassDef1.classDefs
                cd2 = st.ClassDef2.classDefs
                for first in cov:
                    c1 = cd1.get(first, 0)
                    rec = st.Class1Record[c1]
                    for second, c2 in cd2.items():
                        vr = rec.Class2Record[c2].Value1
                        v = getattr(vr, "XAdvance", 0) if vr else 0
                        if v:
                            pairs.setdefault((first, second), v)
    return pairs

KERN = {k: kern_pairs(f) for k, f in FONTS.items()}

def text_width(s, font="sans", size=16, track=0):
    f = FONTS[font]; cmap = f.getBestCmap(); hmtx = f["hmtx"]; upm = f["head"].unitsPerEm
    names = [cmap.get(ord(c), ".notdef") for c in s]
    w = 0
    for i, g in enumerate(names):
        w += hmtx[g][0]
        if i + 1 < len(names):
            w += KERN[font].get((g, names[i + 1]), 0)
    return w * size / upm + track * (len(s) - 1)

def text(s, x, y, font="sans", size=16, fill="#000", anchor="start", track=0, cls=""):
    f = FONTS[font]; cmap = f.getBestCmap(); gs = f.getGlyphSet(); hmtx = f["hmtx"]
    upm = f["head"].unitsPerEm; sc = size / upm
    if anchor == "end":
        x -= text_width(s, font, size, track)
    elif anchor == "middle":
        x -= text_width(s, font, size, track) / 2
    pen = SVGPathPen(gs, ntos=lambda v: ("%.1f" % v).rstrip("0").rstrip("."))
    names = [cmap.get(ord(c), ".notdef") for c in s]
    cx = 0.0
    for i, g in enumerate(names):
        tp = TransformPen(pen, (sc, 0, 0, -sc, x + cx, y))
        gs[g].draw(tp)
        adv = hmtx[g][0]
        if i + 1 < len(names):
            adv += KERN[font].get((g, names[i + 1]), 0)
        cx += adv * sc + track
    d = pen.getCommands()
    c = f' class="{cls}"' if cls else ""
    return f'<path{c} fill="{fill}" d="{d}"/>'


THEMES = {
    "dark": dict(title="#f0f3f6", body="#c4ccd5", muted="#8a939e", faint="#5b636d",
                 band="#161b22", band2="#1b2129", line="#2a313b", accent="#e8a93f",
                 accent_soft="#e8a93f2e", accent_chip="#e8a93f1f"),
    "light": dict(title="#1b1f24", body="#3d454e", muted="#636c76", faint="#9aa3ad",
                  band="#f6f8fa", band2="#eef1f4", line="#d6dce2", accent="#9a6100",
                  accent_soft="#9a610026", accent_chip="#9a61001a"),
}

W, H = 1280, 480
LAYERS = [
    ("Interface", ["React", "Angular", "React Native", "Tailwind"]),
    ("API", ["Node.js", "Express", "FastAPI", "Laravel"]),
    ("Data", ["PostgreSQL", "MongoDB", "Prisma", "Redis", "Firebase"]),
]

# Real flows from my projects. Each scene: project, what happens, then per layer the
# tools that light up and the call shown, and the response shown back in the interface.
SCENES = [
    dict(project="Dispatch Engine", what="A driver accepts an order",
         ui=(["React Native"], "tap Accept on order #1042"),
         api=(["FastAPI"], "POST /api/v1/orders/1042/accept"),
         data=(["PostgreSQL"], "UPDATE orders SET driver_id = :me"),
         response="200 OK, order accepted"),
    dict(project="SubKeyStore", what="A customer opens a product",
         ui=(["React"], "open Microsoft 365 plan"),
         api=(["Express"], "GET /p/microsoft-365"),
         data=(["Prisma", "PostgreSQL"], "prisma.product.findUnique(...)"),
         response="200 OK, page rendered"),
    dict(project="Al-Hamd CMS", what="A teacher marks attendance",
         ui=(["React"], "submit Class 7 attendance"),
         api=(["Express"], "POST /api/attendance/mark"),
         data=(["Prisma", "PostgreSQL"], "prisma.attendance.upsert(...)"),
         response="200 OK, attendance marked"),
]
SCENE = 6.0                      # seconds per scene
T = SCENE * len(SCENES)          # one full loop

# Beats inside a scene (seconds from its start)
TAP, LEAVE_UI, AT_API, LEAVE_API, AT_DATA, LEAVE_DATA, BACK_UI, END = 0.2, 0.8, 1.6, 2.0, 2.8, 3.2, 4.4, 5.6
FADE = 0.3


def f(v):
    return ("%.4f" % v).rstrip("0").rstrip(".")


def timeline(points):
    """points: [(t, value)] in seconds over the loop -> keyTimes, values."""
    pts = sorted(points, key=lambda p: p[0])
    if pts[0][0] > 0:
        pts.insert(0, (0, pts[0][1]))
    if pts[-1][0] < T:
        pts.append((T, pts[-1][1]))
    kt = ";".join(f(min(max(p[0] / T, 0), 1)) for p in pts)
    vs = ";".join(str(p[1]) for p in pts)
    return kt, vs


def animate(attr, points):
    kt, vs = timeline(points)
    return f'<animate attributeName="{attr}" dur="{f(T)}s" repeatCount="indefinite" keyTimes="{kt}" values="{vs}"/>'


def windows(spans, peak=1):
    """Opacity points for a list of (on, off) times, fading over FADE."""
    pts = [(0, 0)]
    for on, off in spans:
        pts += [(max(on - 0.001, 0), 0), (on + FADE, peak), (off, peak), (min(off + FADE, T), 0)]
    return pts


def build(c, animated=True):
    o = [f'<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}" role="img" aria-labelledby="t d">',
         '<title id="t">Liaqat Ali, full-stack developer in Lahore</title>',
         '<desc id="d">A replay of real requests from my projects travelling through the stack. '
         + " ".join(f'{s["project"]}: {s["what"]}, {s["ui"][1]}, then {s["api"][1]}, then {s["data"][1]}, answered with {s["response"]}.' for s in SCENES)
         + '</desc>',
         '<style>.still{display:none}@media (prefers-reduced-motion:reduce){.anim{display:none}.still{display:inline}}</style>']

    # ---------------- left column
    lx = 8
    o.append(text("Liaqat Ali", lx, 142, "sans600", 84, c["title"], track=-2.2))
    o.append(text("Full-stack developer in Lahore", lx, 190, "sans", 26, c["muted"]))
    for i, ln in enumerate(["I build the whole request: the screen you", "tap, the API it calls, and the database", "that answers."]):
        o.append(text(ln, lx, 246 + i * 30, "sans", 21, c["body"]))

    # scene indicator: three segments that fill while their scene plays
    seg_w, seg_gap, seg_y = 96, 8, 352
    o.append(text("Replaying a request from", lx, 392, "sans", 16, c["muted"]))
    anim, still = [], []
    for i, s in enumerate(SCENES):
        x = lx + i * (seg_w + seg_gap)
        o.append(f'<rect x="{x}" y="{seg_y}" width="{seg_w}" height="3" rx="1.5" fill="{c["line"]}"/>')
        st = i * SCENE
        anim.append(f'<rect x="{x}" y="{seg_y}" width="0" height="3" rx="1.5" fill="{c["accent"]}">'
                    + animate("width", [(0, 0), (st, 0), (st + SCENE - 0.05, seg_w), (st + SCENE, 0)]) + '</rect>')
        span = [(st, st + END)]
        anim.append(f'<g opacity="0">{animate("opacity", windows(span))}'
                    + text(s["project"], lx, 424, "sans500", 22, c["title"])
                    + text(s["what"], lx, 452, "sans", 17, c["body"]) + '</g>')
        if i == 0:
            still.append(f'<rect x="{x}" y="{seg_y}" width="{seg_w}" height="3" rx="1.5" fill="{c["accent"]}"/>')
            still.append(text(s["project"], lx, 424, "sans500", 22, c["title"]))
            still.append(text(s["what"], lx, 452, "sans", 17, c["body"]))

    # ---------------- right column: the three layers
    bx, bw = 664, 608
    by0, bh, gap = 40, 120, 18
    route_x = bx + bw - 56
    event_x = bx + 150
    chips, nodes = {}, []
    for li, (name, tools) in enumerate(LAYERS):
        y = by0 + li * (bh + gap)
        o.append(f'<rect x="{bx}" y="{y}" width="{bw}" height="{bh}" rx="14" fill="{c["band"]}" stroke="{c["line"]}"/>')
        o.append(text(name, bx + 28, y + 44, "sans500", 20, c["title"]))
        cx = bx + 28
        for tool in tools:
            tw = text_width(tool, "mono", 15) + 20
            o.append(f'<rect x="{cx:.1f}" y="{y + 70}" width="{tw:.1f}" height="28" rx="6" fill="{c["band2"]}" stroke="{c["line"]}"/>')
            o.append(text(tool, cx + 10, y + 89, "mono", 15, c["muted"]))
            chips[(li, tool)] = (cx, y + 70, tw, tool)
            cx += tw + 8
        nodes.append((route_x, y + 44 - 6))
        o.append(f'<line x1="{event_x - 20}" x2="{event_x - 20}" y1="{y + 26}" y2="{y + 50}" stroke="{c["line"]}"/>')

    top_y, bot_y = nodes[0][1], nodes[-1][1]
    length = bot_y - top_y
    o.append(f'<line x1="{route_x}" x2="{route_x}" y1="{top_y}" y2="{bot_y}" stroke="{c["line"]}" stroke-width="2"/>')

    def lit_chip(li, tool, on, off, store):
        x, y, w, name = chips[(li, tool)]
        body = (f'<rect x="{x:.1f}" y="{y}" width="{w:.1f}" height="28" rx="6" fill="{c["accent_chip"]}" stroke="{c["accent"]}"/>'
                + text(name, x + 10, y + 19, "mono", 15, c["accent"]))
        if store is anim:
            store.append(f'<g opacity="0">{animate("opacity", windows([(on, off)]))}{body}</g>')
        else:
            store.append(body)

    def event(li, s, on, off, fill, store):
        y = by0 + li * (bh + gap) + 44
        body = text(s, event_x, y - 1, "mono", 15, fill)
        if store is anim:
            store.append(f'<g opacity="0">{animate("opacity", windows([(on, off)]))}{body}</g>')
        else:
            store.append(body)

    for i, s in enumerate(SCENES):
        st = i * SCENE
        for tool in s["ui"][0]:
            lit_chip(0, tool, st + TAP, st + END, anim)
        for tool in s["api"][0]:
            lit_chip(1, tool, st + AT_API, st + END, anim)
        for tool in s["data"][0]:
            lit_chip(2, tool, st + AT_DATA, st + END, anim)
        event(0, s["ui"][1], st + TAP, st + BACK_UI - FADE, c["body"], anim)
        event(0, s["response"], st + BACK_UI, st + END, c["accent"], anim)
        event(1, s["api"][1], st + AT_API, st + END, c["body"], anim)
        event(2, s["data"][1], st + AT_DATA, st + END, c["body"], anim)
        if i == 0:
            for li, key in ((0, "ui"), (1, "api"), (2, "data")):
                for tool in s[key][0]:
                    lit_chip(li, tool, 0, 0, still)
            event(0, s["response"], 0, 0, c["accent"], still)
            event(1, s["api"][1], 0, 0, c["body"], still)
            event(2, s["data"][1], 0, 0, c["body"], still)

    # trail: the route draws itself behind the request, then clears for the next scene
    dash, trail_op = [(0, length)], []
    for i in range(len(SCENES)):
        st = i * SCENE
        dash += [(st, length), (st + LEAVE_UI, length), (st + AT_API, length / 2),
                 (st + LEAVE_API, length / 2), (st + AT_DATA, 0), (st + SCENE - 0.01, 0)]
        trail_op += [(st + LEAVE_UI, st + END)]
    anim.append(f'<line x1="{route_x}" x2="{route_x}" y1="{top_y}" y2="{bot_y}" stroke="{c["accent"]}" stroke-width="2" '
                f'stroke-dasharray="{length} {length}" stroke-dashoffset="{length}" opacity="0">'
                + animate("stroke-dashoffset", dash) + animate("opacity", windows(trail_op)) + '</line>')
    still.append(f'<line x1="{route_x}" x2="{route_x}" y1="{top_y}" y2="{bot_y}" stroke="{c["accent"]}" stroke-width="2"/>')

    # nodes, with a pulse each time the request or response arrives
    arrivals = {0: [], 1: [], 2: []}
    for i in range(len(SCENES)):
        st = i * SCENE
        arrivals[0] += [st + TAP, st + BACK_UI]
        arrivals[1] += [st + AT_API]
        arrivals[2] += [st + AT_DATA]
    for li, (nx, ny) in enumerate(nodes):
        r_pts, o_pts = [(0, 9)], [(0, 0)]
        for a in arrivals[li]:
            r_pts += [(a - 0.001, 9), (a, 9), (a + 0.7, 28), (a + 0.701, 9)]
            o_pts += [(a - 0.001, 0), (a, 0.8), (a + 0.7, 0)]
        anim.append(f'<circle cx="{nx}" cy="{ny}" r="9" fill="none" stroke="{c["accent"]}" stroke-width="1.5" opacity="0">'
                    + animate("r", r_pts) + animate("opacity", o_pts) + '</circle>')
        o.append(f'<circle cx="{nx}" cy="{ny}" r="8" fill="{c["band"]}" stroke="{c["accent"]}" stroke-width="2"/>')
        o.append(f'<circle cx="{nx}" cy="{ny}" r="3" fill="{c["accent"]}"/>')

    # the request (solid) goes down, the response (ring) comes back up
    path = f"M{route_x} {top_y} L{route_x} {bot_y}"
    kp, kt_pts = [], []
    for i in range(len(SCENES)):
        st = i * SCENE
        kt_pts += [(st, 0), (st + LEAVE_UI, 0), (st + AT_API, 0.5), (st + LEAVE_API, 0.5),
                   (st + AT_DATA, 1), (st + LEAVE_DATA, 1), (st + BACK_UI, 0)]
    kt_pts.append((T, 0))
    keytimes = ";".join(f(t / T) for t, _ in kt_pts)
    keypoints = ";".join(f(p) for _, p in kt_pts)
    splines = ";".join(".45 0 .25 1" for _ in range(len(kt_pts) - 1))
    motion = (f'<animateMotion dur="{f(T)}s" repeatCount="indefinite" path="{path}" calcMode="spline" '
              f'keyTimes="{keytimes}" keyPoints="{keypoints}" keySplines="{splines}"/>')
    req_spans = [(i * SCENE + LEAVE_UI - FADE, i * SCENE + AT_DATA) for i in range(len(SCENES))]
    res_spans = [(i * SCENE + AT_DATA + 0.1, i * SCENE + BACK_UI - 0.1) for i in range(len(SCENES))]
    anim.append(f'<g opacity="0">{animate("opacity", windows(req_spans))}'
                f'<circle r="13" fill="{c["accent_soft"]}"/><circle r="6" fill="{c["accent"]}"/>{motion}</g>')
    anim.append(f'<g opacity="0">{animate("opacity", windows(res_spans))}'
                f'<circle r="7" fill="{c["band"]}" stroke="{c["accent"]}" stroke-width="2.5"/>{motion}</g>')

    o.append('<g class="anim">' + "".join(anim) + '</g>')
    o.append('<g class="still">' + "".join(still) + '</g>')
    o.append("</svg>")
    return "\n".join(o)


if __name__ == "__main__":
    out = sys.argv[1] if len(sys.argv) > 1 else "assets"
    for name, colors in THEMES.items():
        with open(f"{out}/banner-{name}.svg", "w", encoding="utf-8", newline="\n") as fh:
            fh.write(build(colors))
    print("ok")
