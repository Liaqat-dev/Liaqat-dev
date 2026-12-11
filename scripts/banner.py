"""Profile banner: a replay of one real flow from Dispatch Engine.

A driver accepts order #1042 on the phone, the FastAPI log shows each call, the PostgreSQL
row updates, then the map tracks the delivery. Text is converted to paths so it renders the
same everywhere. Needs fonttools and local IBM Plex Sans and Cascadia Mono (both SIL OFL).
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


# ---------------------------------------------------------------- palette
# Page colours follow the GitHub theme; the three devices are dark screens in both.
THEMES = {
    "dark": dict(title="#f0f3f6", body="#c4ccd5", muted="#8a939e", faint="#5b636d",
                 line="#2a313b", accent="#e8a93f", shadow=False),
    "light": dict(title="#1b1f24", body="#3d454e", muted="#636c76", faint="#9aa3ad",
                  line="#d6dce2", accent="#9a6100", shadow=True),
}
D = dict(frame="#1d232b", frame_hi="#323b46", screen="#0e1217", card="#171d25", card_hi="#1c242e",
         text="#e8edf2", body="#b9c2cc", muted="#7d8794", faint="#4d5663", line="#262e38",
         accent="#e8a93f", accent_soft="#e8a93f30", green="#3fb68b", green_soft="#3fb68b2e",
         map="#141b23", block="#18212b", road="#232c37", canal="#1d4a4a", ink="#1b1f24")

W, H = 1280, 560
T = 12.0          # one loop, seconds
FADE = 0.25
STILL_AT = 3.9    # the moment shown when motion is reduced


def f(v):
    return ("%.4f" % v).rstrip("0").rstrip(".")


def _pts(points):
    pts = sorted(points, key=lambda p: p[0])
    if pts[0][0] > 0:
        pts.insert(0, (0, pts[0][1]))
    if pts[-1][0] < T:
        pts.append((T, pts[-1][1]))
    return (";".join(f(min(max(p[0] / T, 0), 1)) for p in pts), ";".join(str(p[1]) for p in pts))


def animate(attr, points):
    kt, vs = _pts(points)
    return f'<animate attributeName="{attr}" dur="{f(T)}s" repeatCount="indefinite" keyTimes="{kt}" values="{vs}"/>'


def translate(points):
    kt, vs = _pts(points)
    return (f'<animateTransform attributeName="transform" type="translate" dur="{f(T)}s" '
            f'repeatCount="indefinite" keyTimes="{kt}" values="{vs}"/>')


def opacity_for(spans, peak=1):
    """Fade in at each start and out at each end; a span from 0 or to T stays solid across the loop seam."""
    pts = []
    for on, off in spans:
        pts += [(0, peak)] if on <= 0 else [(on - 0.001, 0), (min(on + FADE, T), peak)]
        pts += [(T, peak)] if off >= T else [(off, peak), (min(off + FADE, T), 0)]
    if not pts or pts[0][0] > 0:
        pts.insert(0, (0, 0))
    return pts


class Scene:
    """Collects elements twice: animated, and as a still frame at STILL_AT."""

    def __init__(self):
        self.anim, self.still = [], []

    def base(self, body):
        self.anim.append(body)
        self.still.append(body)

    def show(self, body, spans, peak=1):
        self.anim.append(f'<g opacity="0">{animate("opacity", opacity_for(spans, peak))}{body}</g>')
        if any(on <= STILL_AT <= off for on, off in spans):
            self.still.append(f'<g opacity="{peak}">{body}</g>')

    def raw(self, body):
        self.anim.append(body)


def packet(path, t0, t1, color, r=5, reverse=False):
    a, b = ("1", "0") if reverse else ("0", "1")
    kt = f'0;{f(t0 / T)};{f(t1 / T)};1'
    motion = (f'<animateMotion dur="{f(T)}s" repeatCount="indefinite" path="{path}" calcMode="spline" '
              f'keyTimes="{kt}" keyPoints="{a};{a};{b};{b}" keySplines="0 0 1 1;.45 0 .25 1;0 0 1 1"/>')
    vis = animate("opacity", [(0, 0), (t0 - 0.001, 0), (t0, 1), (t1, 1), (t1 + 0.12, 0)])
    return (f'<g opacity="0">{vis}<circle r="{r * 2.2}" fill="{color}" opacity="0.22"/>'
            f'<circle r="{r}" fill="{color}"/>{motion}</g>')


def flash(body_fn, times, dur=0.9, peak=1):
    pts = [(0, 0)]
    for t0 in times:
        pts += [(t0 - 0.001, 0), (t0 + 0.12, peak), (t0 + dur, 0)]
    return f'<g opacity="0">{animate("opacity", pts)}{body_fn}</g>'


# ---------------------------------------------------------------- the flow (seconds)
TAP = 1.0
TO_API = (1.15, 1.95)
ACCEPT_LOG = 1.95
TO_DB = (2.1, 2.7)
DB_ASSIGN = 2.7
BACK = (2.85, 3.6)
ACCEPTED = 3.6
SLIDE = (4.3, 4.85)
PICKUP_LOG = 5.2
PICKUP_DB = 5.75
DRIVE = (5.9, 10.2)
PINGS = [6.7, 8.2, 9.5]
DELIVER_LOG = 10.35
DELIVER_DB = 10.85
RESET = 11.45

STEPS = [
    ("Driver taps Accept on the phone", TAP, ACCEPT_LOG),
    ("FastAPI assigns the order", ACCEPT_LOG, DB_ASSIGN),
    ("PostgreSQL saves the driver", DB_ASSIGN, SLIDE[0]),
    ("The map tracks the drive", SLIDE[0], DELIVER_LOG),
    ("Delivered, and the row says so", DELIVER_LOG, RESET),
]


def build(c):
    s = Scene()
    o = [f'<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}" role="img" aria-labelledby="t d">',
         '<title id="t">Liaqat Ali, full-stack developer in Lahore</title>',
         '<desc id="d">A replay of a real flow from Dispatch Engine. A driver accepts order 1042 in the React Native app, '
         'FastAPI logs POST /api/v1/orders/1042/accept, the orders row in PostgreSQL gets a driver, the map tracks '
         'the drive from Gulberg III to DHA Phase 5 while location pings arrive, and the row ends as delivered.</desc>',
         '<style>.still{display:none}@media (prefers-reduced-motion:reduce){.anim{display:none}.still{display:inline}}</style>',
         '<defs>',
         '<filter id="sh" x="-20%" y="-20%" width="140%" height="150%"><feDropShadow dx="0" dy="10" stdDeviation="14" '
         'flood-color="#1b1f24" flood-opacity="0.16"/></filter>',
         '<clipPath id="scr"><rect x="490" y="34" width="216" height="480" rx="28"/></clipPath>',
         '</defs>']
    sh = ' filter="url(#sh)"' if c["shadow"] else ""

    # ------------------------------------------------ left: name, line, the five steps
    lx = 8
    s.base(text("Liaqat Ali", lx, 120, "sans600", 80, c["title"], track=-2))
    s.base(text("Full-stack developer in Lahore", lx, 164, "sans", 24, c["muted"]))
    s.base(text("From the tap on a phone to the row in the", lx, 218, "sans", 19, c["body"]))
    s.base(text("database, I build every layer of what I ship.", lx, 246, "sans", 19, c["body"]))
    s.base(f'<line x1="{lx}" x2="{lx + 380}" y1="282" y2="282" stroke="{c["line"]}"/>')
    for i, (label, on, off) in enumerate(STEPS):
        y = 318 + i * 34
        dim = text(str(i + 1), lx + 6, y, "mono", 14, c["faint"]) + text(label, lx + 32, y, "sans", 16, c["muted"])
        s.raw(f'<g>{animate("opacity", [(0, 1), (on - 0.001, 1), (on + FADE, 0), (off - 0.05, 0), (off + FADE, 1)])}{dim}</g>')
        if not (on <= STILL_AT <= off - 0.05):
            s.still.append(dim)
        lit = (f'<rect x="{lx}" y="{y - 18}" width="3" height="24" rx="1.5" fill="{c["accent"]}"/>'
               + text(str(i + 1), lx + 6, y, "mono", 14, c["accent"])
               + text(label, lx + 32, y, "sans500", 16, c["title"]))
        s.show(lit, [(on, off - 0.05)])
    s.base(text("Replaying a real flow from Dispatch Engine", lx, 512, "sans", 14, c["faint"]))

    # ------------------------------------------------ connectors
    p_api = "M716 300 C752 300 744 150 780 150"
    p_db = "M1210 256 L1210 296"
    s.base(f'<path d="{p_api}" fill="none" stroke="{c["line"]}" stroke-width="1.5" stroke-dasharray="3 5"/>')
    s.base(f'<path d="{p_db}" fill="none" stroke="{c["line"]}" stroke-width="1.5" stroke-dasharray="3 5"/>')

    # ------------------------------------------------ phone
    x0, y0 = 490, 34
    s.base(f'<g{sh}><rect x="480" y="24" width="236" height="500" rx="38" fill="{D["frame"]}" stroke="{D["frame_hi"]}"/></g>')
    s.base(f'<rect x="{x0}" y="{y0}" width="216" height="480" rx="28" fill="{D["screen"]}"/>')

    # screen A: the order list
    A = []
    A.append(text("9:41", x0 + 22, y0 + 24, "sans500", 12, D["text"]))
    A.append(f'<rect x="{x0 + 172}" y="{y0 + 14}" width="22" height="11" rx="3" fill="none" stroke="{D["muted"]}"/>'
             f'<rect x="{x0 + 174}" y="{y0 + 16}" width="14" height="7" rx="1.5" fill="{D["text"]}"/>')
    A.append(text("Nearby orders", x0 + 16, y0 + 62, "sans500", 18, D["text"]))
    A.append(text("2 waiting near Gulberg", x0 + 16, y0 + 82, "sans", 12, D["muted"]))
    cy = y0 + 100
    A.append(f'<rect x="{x0 + 12}" y="{cy}" width="192" height="160" rx="14" fill="{D["card"]}" stroke="{D["accent"]}" stroke-opacity="0.55"/>')
    A.append(text("Order #1042", x0 + 26, cy + 28, "sans500", 14, D["text"]))
    A.append(text("Rs 450", x0 + 190, cy + 28, "sans500", 14, D["accent"], anchor="end"))
    A.append(f'<circle cx="{x0 + 31}" cy="{cy + 50}" r="4" fill="{D["green"]}"/>'
             f'<line x1="{x0 + 31}" x2="{x0 + 31}" y1="{cy + 56}" y2="{cy + 66}" stroke="{D["faint"]}" stroke-dasharray="2 2"/>'
             f'<circle cx="{x0 + 31}" cy="{cy + 72}" r="4" fill="none" stroke="{D["accent"]}" stroke-width="2"/>')
    A.append(text("Gulberg III", x0 + 44, cy + 54, "sans", 12, D["body"]))
    A.append(text("DHA Phase 5", x0 + 44, cy + 76, "sans", 12, D["body"]))
    A.append(text("4.2 km, about 15 min", x0 + 26, cy + 102, "sans", 11, D["muted"]))
    bx, by, bw, bh = x0 + 24, cy + 116, 168, 32
    A.append(f'<rect x="{bx}" y="{by}" width="{bw}" height="{bh}" rx="9" fill="{D["accent"]}"/>')
    c2 = y0 + 272
    A.append(f'<rect x="{x0 + 12}" y="{c2}" width="192" height="112" rx="14" fill="{D["card"]}" stroke="{D["line"]}"/>')
    A.append(text("Order #1043", x0 + 26, c2 + 28, "sans500", 14, D["body"]))
    A.append(text("Rs 620", x0 + 190, c2 + 28, "sans500", 14, D["muted"], anchor="end"))
    A.append(f'<circle cx="{x0 + 31}" cy="{c2 + 50}" r="4" fill="{D["faint"]}"/>'
             f'<circle cx="{x0 + 31}" cy="{c2 + 72}" r="4" fill="none" stroke="{D["faint"]}" stroke-width="2"/>')
    A.append(text("Model Town", x0 + 44, c2 + 54, "sans", 12, D["muted"]))
    A.append(text("Johar Town", x0 + 44, c2 + 76, "sans", 12, D["muted"]))
    A.append(text("6.8 km, about 22 min", x0 + 26, c2 + 100, "sans", 11, D["faint"]))
    # tab bar
    for i, lab in enumerate(["Orders", "Map", "Account"]):
        tx = x0 + 40 + i * 68
        A.append(f'<circle cx="{tx}" cy="{y0 + 440}" r="3" fill="{D["accent"] if i == 0 else D["faint"]}"/>')
        A.append(text(lab, tx, y0 + 460, "sans", 10, D["text"] if i == 0 else D["muted"], anchor="middle"))

    # button states: "Accept order" until accepted, then green "Accepted"
    accept_lbl = text("Accept order", bx + bw / 2, by + 21, "sans500", 13, D["ink"], anchor="middle")
    accepted = (f'<rect x="{bx}" y="{by}" width="{bw}" height="{bh}" rx="9" fill="{D["green"]}"/>'
                f'<path d="M{bx + 52} {by + 16} l5 5 l9 -10" fill="none" stroke="{D["ink"]}" stroke-width="2.2" '
                f'stroke-linecap="round" stroke-linejoin="round"/>'
                + text("Accepted", bx + 72, by + 21, "sans500", 13, D["ink"]))
    a_anim = "".join(A)
    a_anim += f'<g>{animate("opacity", [(0, 1), (ACCEPTED - 0.001, 1), (ACCEPTED, 0), (RESET + 0.3, 0), (RESET + 0.31, 1)])}{accept_lbl}</g>'
    a_anim += f'<g opacity="0">{animate("opacity", [(0, 0), (ACCEPTED - 0.001, 0), (ACCEPTED + 0.2, 1), (RESET + 0.3, 1), (RESET + 0.31, 0)])}{accepted}</g>'
    # the tap: a press flash and a ripple from the finger
    tcx, tcy = bx + bw / 2, by + bh / 2
    a_anim += flash(f'<rect x="{bx}" y="{by}" width="{bw}" height="{bh}" rx="9" fill="#ffffff"/>', [TAP], 0.45, 0.35)
    a_anim += (f'<circle cx="{tcx}" cy="{tcy}" r="6" fill="none" stroke="{D["text"]}" stroke-width="2" opacity="0">'
               + animate("r", [(0, 6), (TAP - 0.001, 6), (TAP + 0.6, 46), (TAP + 0.61, 6)])
               + animate("opacity", [(0, 0), (TAP - 0.001, 0), (TAP, 0.8), (TAP + 0.6, 0)]) + '</circle>')
    a_anim += (f'<circle cx="{tcx}" cy="{tcy}" r="11" fill="{D["text"]}" opacity="0">'
               + animate("opacity", [(0, 0), (TAP - 0.25, 0), (TAP - 0.05, 0.35), (TAP + 0.25, 0)]) + '</circle>')
    slide_a = translate([(0, "0 0"), (SLIDE[0], "0 0"), (SLIDE[1], "-216 0"), (RESET, "-216 0"), (RESET + 0.45, "0 0")])
    s.raw(f'<g clip-path="url(#scr)"><g>{slide_a}{a_anim}</g></g>')
    s.still.append(f'<g clip-path="url(#scr)">{"".join(A)}{accepted}</g>')

    # screen B: the live map
    B = []
    B.append(f'<rect x="{x0}" y="{y0}" width="216" height="480" fill="{D["map"]}"/>')
    for yy in (88, 124, 196, 300, 352, 420):
        B.append(f'<line x1="{x0}" x2="{x0 + 216}" y1="{y0 + yy}" y2="{y0 + yy}" stroke="{D["road"]}" stroke-width="7"/>')
    for xx in (40, 96, 128, 184):
        B.append(f'<line x1="{x0 + xx}" x2="{x0 + xx}" y1="{y0}" y2="{y0 + 480}" stroke="{D["road"]}" stroke-width="7"/>')
    B.append(f'<path d="M{x0 - 10} {y0 + 268} C{x0 + 70} {y0 + 236} {x0 + 140} {y0 + 182} {x0 + 230} {y0 + 150}" '
             f'fill="none" stroke="{D["canal"]}" stroke-width="9" stroke-linecap="round"/>')
    B.append(text("Canal Rd", x0 + 150, y0 + 156, "mono", 9, "#5f9c98"))
    route = (f"M{x0 + 40} {y0 + 300} L{x0 + 40} {y0 + 196} L{x0 + 128} {y0 + 196} "
             f"L{x0 + 128} {y0 + 124} L{x0 + 184} {y0 + 124} L{x0 + 184} {y0 + 88}")
    rlen = 104 + 88 + 72 + 56 + 36
    B.append(f'<path d="{route}" fill="none" stroke="{D["accent"]}" stroke-opacity="0.25" stroke-width="5" stroke-linejoin="round"/>')
    B.append(f'<path d="{route}" fill="none" stroke="{D["accent"]}" stroke-width="4" stroke-linejoin="round" stroke-linecap="round" '
             f'stroke-dasharray="{rlen} {rlen}" stroke-dashoffset="{rlen}">'
             + animate("stroke-dashoffset", [(0, rlen), (SLIDE[1], rlen), (SLIDE[1] + 0.9, 0), (RESET + 0.5, 0), (RESET + 0.51, rlen)])
             + '</path>')
    B.append(f'<circle cx="{x0 + 40}" cy="{y0 + 300}" r="6" fill="{D["green"]}" stroke="{D["map"]}" stroke-width="2"/>')
    B.append(f'<circle cx="{x0 + 184}" cy="{y0 + 88}" r="7" fill="{D["map"]}" stroke="{D["accent"]}" stroke-width="3"/>')
    B.append(text("Gulberg III", x0 + 50, y0 + 318, "sans500", 10, D["body"]))
    B.append(text("DHA Phase 5", x0 + 172, y0 + 108, "sans500", 10, D["body"], anchor="end"))
    # the driver, moving along the route
    B.append(f'<g><circle r="13" fill="{D["accent_soft"]}"/><circle r="6.5" fill="{D["text"]}" stroke="{D["accent"]}" stroke-width="3"/>'
             f'<animateMotion dur="{f(T)}s" repeatCount="indefinite" path="{route}" calcMode="spline" '
             f'keyTimes="0;{f(DRIVE[0] / T)};{f(DRIVE[1] / T)};1" keyPoints="0;0;1;1" '
             f'keySplines="0 0 1 1;.4 0 .3 1;0 0 1 1"/></g>')
    # top chip and bottom sheet
    B.append(f'<rect x="{x0 + 12}" y="{y0 + 36}" width="192" height="28" rx="14" fill="{D["card"]}" stroke="{D["line"]}"/>')
    B.append(f'<circle cx="{x0 + 28}" cy="{y0 + 50}" r="4" fill="{D["green"]}"/>')
    B.append(text("On duty, order #1042", x0 + 40, y0 + 54, "sans500", 11, D["text"]))
    B.append(f'<rect x="{x0}" y="{y0 + 372}" width="216" height="108" rx="20" fill="{D["card"]}"/>')
    B.append(f'<rect x="{x0 + 92}" y="{y0 + 380}" width="32" height="4" rx="2" fill="{D["faint"]}"/>')
    b_anim = "".join(B)
    sheet = [("Picking up at Gulberg III", "Customer: Ayesha, Rs 450", SLIDE[0], DRIVE[0] + 0.3, D["text"]),
             ("12 min to DHA Phase 5", "4.2 km left", DRIVE[0] + 0.3, 7.5, D["text"]),
             ("7 min to DHA Phase 5", "2.4 km left", 7.5, 8.9, D["text"]),
             ("2 min to DHA Phase 5", "0.6 km left", 8.9, DELIVER_LOG, D["text"]),
             ("Delivered", "Order #1042 complete", DELIVER_LOG, RESET + 0.4, D["green"])]
    for big, small, on, off, col in sheet:
        b_anim += (f'<g opacity="0">{animate("opacity", opacity_for([(on, off - 0.2)]))}'
                   + text(big, x0 + 18, y0 + 414, "sans500", 15, col)
                   + text(small, x0 + 18, y0 + 436, "sans", 11, D["muted"]) + '</g>')
    slide_b = translate([(0, "216 0"), (SLIDE[0], "216 0"), (SLIDE[1], "0 0"), (RESET, "0 0"), (RESET + 0.45, "216 0")])
    s.raw(f'<g clip-path="url(#scr)"><g transform="translate(216 0)">{slide_b}{b_anim}</g></g>')
    s.base(f'<rect x="{x0 + 76}" y="{y0 + 8}" width="64" height="18" rx="9" fill="{D["frame"]}"/>')  # the notch
    s.base(text("React Native app", 598, 550, "mono", 13, c["muted"], anchor="middle"))

    # ------------------------------------------------ API log
    tx, ty, tw, th = 780, 40, 492, 216
    s.base(f'<g{sh}><rect x="{tx}" y="{ty}" width="{tw}" height="{th}" rx="14" fill="{D["screen"]}" stroke="{D["line"]}"/></g>')
    s.base(f'<path d="M{tx} {ty + 14} a14 14 0 0 1 14 -14 h{tw - 28} a14 14 0 0 1 14 14 v18 h-{tw} z" fill="{D["card"]}"/>')
    for i in range(3):
        s.base(f'<circle cx="{tx + 20 + i * 16}" cy="{ty + 16}" r="5" fill="{D["faint"]}"/>')
    s.base(text("uvicorn app.main:app", tx + tw / 2, ty + 21, "mono", 12, D["muted"], anchor="middle"))
    logs = [(None, "GET", "/api/v1/orders?published=true", "200"),
            (ACCEPT_LOG, "POST", "/api/v1/orders/1042/accept", "200"),
            (PICKUP_LOG, "PATCH", "/api/v1/orders/1042/activity-status", "200"),
            (PINGS[0] + 0.45, "POST", "/api/v1/drivers/me/location", "204"),
            (PINGS[1] + 0.45, "POST", "/api/v1/drivers/me/location", "204"),
            (DELIVER_LOG, "PATCH", "/api/v1/orders/1042/activity-status", "200")]
    for i, (at, method, path, code) in enumerate(logs):
        y = ty + 62 + i * 25
        body = (text(method, tx + 18, y, "mono", 13, D["accent"] if at else D["faint"])
                + text(path, tx + 78, y, "mono", 13, D["body"] if at else D["faint"])
                + text(code, tx + tw - 18, y, "mono", 13, D["green"] if at else D["faint"], anchor="end"))
        if at is None:
            s.base(body)
        else:
            s.show(body, [(at, RESET + 0.2)])
            s.raw(flash(f'<rect x="{tx + 8}" y="{y - 17}" width="{tw - 16}" height="24" rx="6" fill="{D["accent"]}"/>', [at], 1.0, 0.12))
    s.base(text("FastAPI", tx, 282, "mono", 13, c["muted"]))

    # ------------------------------------------------ PostgreSQL table
    dx, dy, dw, dh = 780, 296, 492, 220
    s.base(f'<g{sh}><rect x="{dx}" y="{dy}" width="{dw}" height="{dh}" rx="14" fill="{D["screen"]}" stroke="{D["line"]}"/></g>')
    s.base(f'<path d="M{dx} {dy + 14} a14 14 0 0 1 14 -14 h{dw - 28} a14 14 0 0 1 14 14 v26 h-{dw} z" fill="{D["card"]}"/>')
    s.base(text("orders", dx + 18, dy + 26, "mono", 13, D["text"]))
    s.base(text("SELECT id, activity_status, driver_id", dx + dw - 18, dy + 26, "mono", 11, D["faint"], anchor="end"))
    cols = [dx + 18, dx + 96, dx + 316, dx + 400]
    for cx_, h in zip(cols, ["id", "activity_status", "driver_id", "updated"]):
        s.base(text(h, cx_, dy + 66, "mono", 12, D["muted"]))
    s.base(f'<line x1="{dx + 12}" x2="{dx + dw - 12}" y1="{dy + 76}" y2="{dy + 76}" stroke="{D["line"]}"/>')
    rows = [("1040", "delivered", D["green"], "12", "9 min ago"),
            ("1041", "delivery_in_progress", D["accent"], "19", "2 min ago"),
            ("1042", None, None, None, None),
            ("1043", "driver_not_assigned", D["muted"], "null", "just now")]
    for i, (rid, st, col, drv, upd) in enumerate(rows):
        y = dy + 102 + i * 32
        if rid == "1042":
            s.raw(flash(f'<rect x="{dx + 8}" y="{y - 21}" width="{dw - 16}" height="30" rx="6" fill="{D["accent"]}"/>',
                        [DB_ASSIGN, PICKUP_DB, DELIVER_DB], 1.3, 0.16))
            s.base(text(rid, cols[0], y, "mono", 13, D["text"]))
            states = [("driver_not_assigned", D["muted"], 0, DB_ASSIGN - 0.15),
                      ("pickup_initiated", D["body"], DB_ASSIGN, PICKUP_DB - 0.15),
                      ("picked_up", D["accent"], PICKUP_DB, DELIVER_DB - 0.15),
                      ("delivered", D["green"], DELIVER_DB, RESET)]
            for label, colr, on, off in states:
                spans = [(0, off)] if on == 0 else [(on, off)]
                if on == 0:
                    spans.append((RESET + 0.3, T))
                s.show(text(label, cols[1], y, "mono", 13, colr), spans)
            s.show(text("null", cols[2], y, "mono", 13, D["faint"]), [(0, DB_ASSIGN - 0.15), (RESET + 0.3, T)])
            s.show(text("27", cols[2], y, "mono", 13, D["text"]), [(DB_ASSIGN, RESET)])
            s.show(text("1 min ago", cols[3], y, "mono", 13, D["muted"]), [(0, DB_ASSIGN - 0.15), (RESET + 0.3, T)])
            s.show(text("just now", cols[3], y, "mono", 13, D["text"]), [(DB_ASSIGN, RESET)])
        else:
            s.base(text(rid, cols[0], y, "mono", 13, D["body"]))
            s.base(text(st, cols[1], y, "mono", 13, col))
            s.base(text(drv, cols[2], y, "mono", 13, D["faint"] if drv == "null" else D["body"]))
            s.base(text(upd, cols[3], y, "mono", 13, D["muted"]))
    s.base(text("PostgreSQL", dx, 550, "mono", 13, c["muted"]))

    # ------------------------------------------------ packets between the three
    s.raw(packet(p_api, *TO_API, D["accent"]))
    s.raw(packet(p_db, *TO_DB, D["accent"]))
    s.raw(packet(p_db, PICKUP_LOG + 0.05, PICKUP_DB, D["accent"]))
    s.raw(packet(p_db, DELIVER_LOG + 0.05, DELIVER_DB, D["accent"]))
    s.raw(packet(p_api, *BACK, D["green"], reverse=True))
    s.raw(packet(p_api, PICKUP_LOG - 0.7, PICKUP_LOG, D["accent"]))
    s.raw(packet(p_api, DELIVER_LOG - 0.7, DELIVER_LOG, D["accent"]))
    for p in PINGS:
        s.raw(packet(p_api, p, p + 0.45, D["text"], r=3.5))

    o.append('<g class="anim">' + "".join(s.anim) + '</g>')
    o.append('<g class="still">' + "".join(s.still) + '</g>')
    o.append("</svg>")
    return "\n".join(o)


if __name__ == "__main__":
    out = sys.argv[1] if len(sys.argv) > 1 else "assets"
    for name, colors in THEMES.items():
        with open(f"{out}/banner-{name}.svg", "w", encoding="utf-8", newline="\n") as fh:
            fh.write(build(colors))
    print("ok")
