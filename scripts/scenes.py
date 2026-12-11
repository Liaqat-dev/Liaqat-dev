"""Project scenes: one animated replay per project, built from each project's real flow.

Each scene shows the device (phone or browser), the API log and the data that changes, with the
steps listed on the left lighting up in sync. Shares the drawing helpers in banner.py.
Usage: python scripts/scenes.py assets
"""
import sys

import banner as B
from banner import D, FADE, Scene, animate, flash, opacity_for, packet, text, translate

T = B.T
W, H = 1280, 520
RED = "#e5484d"


# ------------------------------------------------------------------ shared pieces
def head(title, desc):
    return [f'<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}" role="img" aria-labelledby="t d">',
            f'<title id="t">{title}</title>', f'<desc id="d">{desc}</desc>',
            '<style>.still{display:none}@media (prefers-reduced-motion:reduce){.anim{display:none}.still{display:inline}}</style>',
            '<defs><filter id="sh" x="-20%" y="-20%" width="140%" height="150%"><feDropShadow dx="0" dy="10" stdDeviation="14" '
            'flood-color="#1b1f24" flood-opacity="0.16"/></filter>'
            '<clipPath id="scr"><rect x="340" y="20" width="216" height="480" rx="28"/></clipPath>'
            '<clipPath id="brw"><rect x="301" y="48" width="538" height="451" rx="11"/></clipPath></defs>']


def finish(o, s):
    o.append('<g class="anim">' + "".join(s.anim) + '</g>')
    o.append('<g class="still">' + "".join(s.still) + '</g>')
    o.append("</svg>")
    return "\n".join(o)


def clip(body):
    return f'<g clip-path="url(#brw)">{body}</g>'


def timed(s, items):
    """items: (on, off, body). on 0 / off T keep the item solid across the loop seam."""
    for on, off, body in items:
        s.show(body, [(on, off)])


def steps(s, c, items):
    s.base(text("What you are watching", 8, 112, "sans", 15, c["faint"]))
    for i, (label, on, off) in enumerate(items):
        y = 160 + i * 46
        dim = text(str(i + 1), 14, y, "mono", 14, c["faint"]) + text(label, 38, y, "sans", 15, c["muted"])
        s.raw(f'<g>{animate("opacity", [(0, 1), (on - 0.001, 1), (on + FADE, 0), (off - 0.05, 0), (off + FADE, 1)])}{dim}</g>')
        if not (on <= B.STILL_AT <= off - 0.05):
            s.still.append(dim)
        lit = (f'<rect x="8" y="{y - 19}" width="3" height="26" rx="1.5" fill="{c["accent"]}"/>'
               + text(str(i + 1), 14, y, "mono", 14, c["accent"]) + text(label, 38, y, "sans500", 15, c["title"]))
        s.show(lit, [(on, off - 0.05)])


def window(s, c, x, y, w, h, left, right, bar=36):
    sh = ' filter="url(#sh)"' if c["shadow"] else ""
    s.base(f'<g{sh}><rect x="{x}" y="{y}" width="{w}" height="{h}" rx="14" fill="{D["screen"]}" stroke="{D["line"]}"/></g>')
    s.base(f'<path d="M{x} {y + 14} a14 14 0 0 1 14 -14 h{w - 28} a14 14 0 0 1 14 14 v{bar - 14} h-{w} z" fill="{D["card"]}"/>')
    s.base(text(left, x + 18, y + bar / 2 + 5, "mono", 13, D["text"]))
    s.base(text(right, x + w - 18, y + bar / 2 + 5, "mono", 12, D["faint"], anchor="end"))


def log_panel(s, c, x, y, w, h, title, tech, lines, size=12.5):
    window(s, c, x, y, w, h, title, tech, 34)
    for i, (at, method, path, code) in enumerate(lines):
        ly = y + 60 + i * 24
        body = (text(method, x + 16, ly, "mono", size, D["accent"] if at else D["faint"])
                + text(path, x + 76, ly, "mono", size, D["body"] if at else D["faint"])
                + text(code, x + w - 16, ly, "mono", size, (RED if code in ("401", "ERR") else D["green"]) if at else D["faint"], anchor="end"))
        if at is None:
            s.base(body)
        else:
            s.show(body, [(at, T - 0.6)])
            s.raw(flash(f'<rect x="{x + 6}" y="{ly - 16}" width="{w - 12}" height="23" rx="6" fill="{D["accent"]}"/>', [at], 1.0, 0.12))


def data_panel(s, c, x, y, w, h, title, tech, cols, rows, size=12.5, row_h=30):
    """cols: [(label, dx)]; rows: [(cells, flash_times)], a cell is (text, colour) or [(on, off, text, colour)]."""
    window(s, c, x, y, w, h, title, tech, 34)
    for label, dx in cols:
        s.base(text(label, x + dx, y + 60, "mono", 12, D["muted"]))
    s.base(f'<line x1="{x + 10}" x2="{x + w - 10}" y1="{y + 70}" y2="{y + 70}" stroke="{D["line"]}"/>')
    for r, (cells, flashes) in enumerate(rows):
        ry = y + 96 + r * row_h
        if flashes:
            s.raw(flash(f'<rect x="{x + 6}" y="{ry - 19}" width="{w - 12}" height="{row_h - 2}" rx="6" fill="{D["accent"]}"/>', flashes, 1.2, 0.16))
        for (label, dx), cell in zip(cols, cells):
            if isinstance(cell, tuple):
                s.base(text(cell[0], x + dx, ry, "mono", size, cell[1]))
            else:
                timed(s, [(on, off, text(t_, x + dx, ry, "mono", size, col)) for on, off, t_, col in cell])


def wire(s, c, d):
    s.base(f'<path d="{d}" fill="none" stroke="{c["line"]}" stroke-width="1.5" stroke-dasharray="3 5"/>')


def chip(x, y, label, fg, bg, stroke=None, size=11, h=22, pad=10):
    w = B.text_width(label, "sans500", size) + pad * 2
    st = f' stroke="{stroke}"' if stroke else ""
    return (f'<rect x="{x:.1f}" y="{y}" width="{w:.1f}" height="{h}" rx="{h / 2}" fill="{bg}"{st}/>'
            + text(label, x + pad, y + h / 2 + size * 0.36, "sans500", size, fg))


def button(x, y, w, h, label, fg, bg, stroke=None, size=13):
    st = f' stroke="{stroke}"' if stroke else ""
    return (f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="9" fill="{bg}"{st}/>'
            + text(label, x + w / 2, y + h / 2 + size * 0.36, "sans500", size, fg, anchor="middle"))


def tap(s, x, y, t0):
    s.raw(f'<circle cx="{x}" cy="{y}" r="6" fill="none" stroke="{D["text"]}" stroke-width="2" opacity="0">'
          + animate("r", [(0, 6), (t0 - 0.001, 6), (t0 + 0.55, 36), (t0 + 0.56, 6)])
          + animate("opacity", [(0, 0), (t0 - 0.001, 0), (t0, 0.8), (t0 + 0.55, 0)]) + '</circle>')
    s.raw(f'<circle cx="{x}" cy="{y}" r="10" fill="{D["text"]}" opacity="0">'
          + animate("opacity", [(0, 0), (t0 - 0.2, 0), (t0 - 0.03, 0.35), (t0 + 0.25, 0)]) + '</circle>')


def cursor(s, moves, clicks):
    """moves: [(t, x, y)] positions over the loop; clicks: [(t, x, y)]."""
    pts = [(t_, f"{x} {y}") for t_, x, y in moves]
    arrow = (f'<path d="M0 0 L0 17 L4.5 13 L7.5 20 L10.5 18.8 L7.6 12 L13 12 Z" fill="{D["text"]}" '
             f'stroke="{D["ink"]}" stroke-width="1.2" stroke-linejoin="round"/>')
    for t0, x, y in clicks:
        tap(s, x, y, t0)
    s.raw(f'<g>{translate(pts)}{arrow}</g>')


def phone(s, c):
    sh = ' filter="url(#sh)"' if c["shadow"] else ""
    s.base(f'<g{sh}><rect x="330" y="10" width="236" height="500" rx="38" fill="{D["frame"]}" stroke="{D["frame_hi"]}"/></g>')
    s.base(f'<rect x="340" y="20" width="216" height="480" rx="28" fill="{D["screen"]}"/>')
    return 340, 20


def notch(s):
    s.base(f'<rect x="416" y="28" width="64" height="18" rx="9" fill="{D["frame"]}"/>')


def status_bar(x0, y0, right_label=None):
    out = (text("9:41", x0 + 22, y0 + 24, "sans500", 12, D["text"])
           + f'<rect x="{x0 + 172}" y="{y0 + 14}" width="22" height="11" rx="3" fill="none" stroke="{D["muted"]}"/>'
           f'<rect x="{x0 + 174}" y="{y0 + 16}" width="14" height="7" rx="1.5" fill="{D["text"]}"/>')
    return out


def browser(s, c, x, y, w, h, urls):
    sh = ' filter="url(#sh)"' if c["shadow"] else ""
    s.base(f'<g{sh}><rect x="{x}" y="{y}" width="{w}" height="{h}" rx="12" fill="{D["screen"]}" stroke="{D["frame_hi"]}"/></g>')
    s.base(f'<path d="M{x} {y + 12} a12 12 0 0 1 12 -12 h{w - 24} a12 12 0 0 1 12 12 v28 h-{w} z" fill="{D["frame"]}"/>')
    for i in range(3):
        s.base(f'<circle cx="{x + 18 + i * 14}" cy="{y + 20}" r="4.5" fill="{D["faint"]}"/>')
    s.base(f'<rect x="{x + 72}" y="{y + 8}" width="{w - 90}" height="24" rx="12" fill="{D["screen"]}"/>')
    timed(s, [(on, off, text(u, x + 88, y + 24.5, "mono", 11.5, D["muted"])) for on, off, u in urls])
    return x, y + 40


# ------------------------------------------------------------------ 1. Dispatch Engine: the dispatcher console
def dispatch(c):
    o = head("Dispatch Engine: a dispatcher publishes an order",
             "In the Angular dispatcher console, order 1043 is published. FastAPI sets published to true and Celery runs "
             "notify_online_drivers_of_offer. A driver accepts it in the app, which sets driver_id, un-publishes the order "
             "and moves it to pickup_initiated, then the customer opens the public tracking page.")
    s = Scene()
    PUB, LOG_PUB, DB_PUB, TASK, ACC, DB_ACC, TRACK = 1.4, 1.9, 2.2, 2.7, 5.0, 5.4, 7.6
    steps(s, c, [("Dispatcher publishes order #1043", PUB, LOG_PUB),
                 ("FastAPI marks it published", LOG_PUB, TASK),
                 ("Celery offers it to online drivers", TASK, ACC),
                 ("A driver accepts it in the app", ACC, TRACK),
                 ("The customer tracks it live", TRACK, T - 0.6)])
    bx, by = browser(s, c, 300, 20, 540, 480,
                     [(0, TRACK - 0.1, "localhost:4200/orders"), (TRACK, T - 0.6, "localhost:4300/track/k7q2f9"),
                      (T - 0.6, T, "localhost:4200/orders")])
    # console
    con = [f'<rect x="{bx}" y="{by}" width="124" height="440" fill="{D["card"]}"/>',
           f'<path d="M{bx} {by + 428} v0 a12 12 0 0 0 12 12 h112 v-12 z" fill="{D["card"]}"/>',
           text("Dispatch", bx + 18, by + 30, "sans600", 15, D["text"])]
    for i, lab in enumerate(["Orders", "Drivers", "Live map", "Payroll", "Settings"]):
        yy = by + 64 + i * 34
        if i == 0:
            con.append(f'<rect x="{bx + 8}" y="{yy - 17}" width="108" height="28" rx="7" fill="{D["card_hi"]}"/>'
                       f'<rect x="{bx + 8}" y="{yy - 11}" width="3" height="16" rx="1.5" fill="{D["accent"]}"/>')
        con.append(text(lab, bx + 22, yy + 1, "sans", 13, D["text"] if i == 0 else D["muted"]))
    mx = bx + 142
    con.append(text("Orders", mx, by + 34, "sans500", 18, D["text"]))
    con.append(text("Today, Lahore", mx, by + 54, "sans", 12, D["muted"]))
    for lab, dx in (("Order", 0), ("Route", 58), ("Fare", 222), ("Status", 280)):
        con.append(text(lab, mx + dx, by + 90, "sans", 11, D["faint"]))
    con.append(f'<line x1="{mx}" x2="{bx + 528}" y1="{by + 100}" y2="{by + 100}" stroke="{D["line"]}"/>')
    rows = [("#1042", "Gulberg III to DHA 5", "Rs 450"), ("#1043", "Model Town to Johar Town", "Rs 620"),
            ("#1044", "Liberty to Cantt", "Rs 380")]
    for i, (oid, route, fare) in enumerate(rows):
        ry = by + 130 + i * 50
        con.append(text(oid, mx, ry, "mono", 12, D["text"]))
        con.append(text(route, mx + 58, ry, "sans", 12, D["body"]))
        con.append(text(fare, mx + 222, ry, "sans", 12, D["body"]))
        con.append(f'<line x1="{mx}" x2="{bx + 528}" y1="{ry + 22}" y2="{ry + 22}" stroke="{D["line"]}"/>')
    con.append(chip(mx + 280, by + 115, "Picked up", D["accent"], D["accent_soft"]))
    con.append(button(mx + 280, by + 213, 74, 24, "Publish", D["muted"], D["screen"], D["line"], 11))
    con_body = "".join(con)
    s.show(clip(con_body), [(0, TRACK - 0.1), (T - 0.6, T)])
    r2 = by + 163
    timed(s, [(0, PUB + 0.3, button(mx + 280, r2, 74, 24, "Publish", D["ink"], D["accent"], None, 11)),
              (PUB + 0.3, ACC + 0.3, chip(mx + 280, r2 + 1, "Offered", D["accent"], D["screen"], D["accent"])),
              (ACC + 0.3, TRACK - 0.1, chip(mx + 280, r2 + 1, "Driver 31", D["green"], D["green_soft"])),
              (T - 0.6, T, button(mx + 280, r2, 74, 24, "Publish", D["ink"], D["accent"], None, 11))])
    toast = (f'<rect x="{mx}" y="{by + 380}" width="240" height="40" rx="10" fill="{D["card_hi"]}" stroke="{D["line"]}"/>'
             f'<circle cx="{mx + 18}" cy="{by + 400}" r="4" fill="{D["green"]}"/>'
             + text("Offer sent to online drivers", mx + 32, by + 404.5, "sans", 12, D["text"]))
    timed(s, [(TASK, ACC - 0.4, toast)])
    # public tracking page, opened by the customer
    tr = [f'<rect x="{bx}" y="{by}" width="540" height="440" fill="{D["map"]}"/>']
    for yy in (60, 140, 230, 320, 400):
        tr.append(f'<line x1="{bx}" x2="{bx + 540}" y1="{by + yy}" y2="{by + yy}" stroke="{D["road"]}" stroke-width="8"/>')
    for xx in (70, 190, 300, 420):
        tr.append(f'<line x1="{bx + xx}" x2="{bx + xx}" y1="{by}" y2="{by + 440}" stroke="{D["road"]}" stroke-width="8"/>')
    route = f"M{bx + 70} {by + 320} L{bx + 190} {by + 320} L{bx + 190} {by + 140} L{bx + 420} {by + 140}"
    tr.append(f'<path d="{route}" fill="none" stroke="{D["accent"]}" stroke-width="4" stroke-linejoin="round"/>')
    tr.append(f'<circle cx="{bx + 70}" cy="{by + 320}" r="6" fill="{D["green"]}"/><circle cx="{bx + 420}" cy="{by + 140}" r="7" fill="{D["map"]}" stroke="{D["accent"]}" stroke-width="3"/>')
    tr.append(f'<rect x="{bx + 16}" y="{by + 16}" width="250" height="78" rx="12" fill="{D["card"]}" stroke="{D["line"]}"/>')
    tr.append(text("Order #1043 is on its way", bx + 32, by + 44, "sans500", 14, D["text"]))
    tr.append(text("Driver 31, pickup started", bx + 32, by + 66, "sans", 12, D["muted"]))
    tr.append(text("Model Town to Johar Town", bx + 32, by + 84, "sans", 11, D["faint"]))
    s.show(clip("".join(tr) + f'<g><circle r="7" fill="{D["text"]}" stroke="{D["accent"]}" stroke-width="3"/>'
           f'<animateMotion dur="{B.f(T)}s" repeatCount="indefinite" path="{route}" keyTimes="0;{B.f((TRACK + 0.4) / T)};{B.f((T - 0.8) / T)};1" '
           f'keyPoints="0;0;0.55;0.55" calcMode="linear"/></g>'), [(TRACK, T - 0.6)])
    cursor(s, [(0, bx + 470, by + 400), (0.4, bx + 470, by + 400), (1.2, mx + 318, r2 + 13), (1.9, mx + 318, r2 + 13),
               (2.6, bx + 500, by + 300), (T, bx + 500, by + 300)], [(PUB, mx + 317, r2 + 12)])
    # API log and the orders table
    wire(s, c, "M840 210 C856 210 856 130 872 130")
    wire(s, c, "M1220 254 L1220 278")
    log_panel(s, c, 872, 20, 400, 234, "api + worker", "FastAPI, Celery", [
        (None, "GET", "/api/v1/orders", "200"),
        (LOG_PUB, "POST", "/api/v1/orders/1043/publish", "200"),
        (TASK, "TASK", "notify_online_drivers_of_offer", "ok"),
        (ACC, "POST", "/api/v1/orders/1043/accept", "200"),
        (TRACK, "GET", "/api/v1/tracking/k7q2f9/order", "200"),
        (9.6, "POST", "/api/v1/drivers/me/location", "204")], size=11.5)
    cols = [("id", 16), ("published", 62), ("driver_id", 152), ("activity_status", 232)]
    rows = [([("1042", D["body"]), ("false", D["faint"]), ("27", D["body"]), ("picked_up", D["accent"])], None),
            ([("1043", D["text"]),
              [(0, DB_PUB - 0.1, "false", D["faint"]), (DB_PUB, DB_ACC - 0.1, "true", D["accent"]), (DB_ACC, T - 0.6, "false", D["faint"]), (T - 0.6, T, "false", D["faint"])],
              [(0, DB_ACC - 0.1, "null", D["faint"]), (DB_ACC, T - 0.6, "31", D["text"]), (T - 0.6, T, "null", D["faint"])],
              [(0, DB_ACC - 0.1, "driver_not_assigned", D["muted"]), (DB_ACC, T - 0.6, "pickup_initiated", D["body"]), (T - 0.6, T, "driver_not_assigned", D["muted"])]],
             [DB_PUB, DB_ACC]),
            ([("1044", D["body"]), ("false", D["faint"]), ("null", D["faint"]), ("driver_not_assigned", D["muted"])], None)]
    data_panel(s, c, 872, 278, 400, 222, "orders", "PostgreSQL", cols, rows, size=11.5)
    s.raw(packet("M840 210 C856 210 856 130 872 130", PUB + 0.05, LOG_PUB, D["accent"]))
    s.raw(packet("M1220 254 L1220 278", LOG_PUB + 0.05, DB_PUB, D["accent"]))
    s.raw(packet("M1220 254 L1220 278", ACC + 0.05, DB_ACC, D["accent"]))
    return finish(o, s)


# ------------------------------------------------------------------ 2. GuardGo: check in, confirm, start
def guardgo(c):
    o = head("GuardGo: a guard checks in and starts a shift",
             "The guard reaches the site geofence and checks in with the phone position through POST /api/shift-slots/318/check-in. "
             "The slot waits for the client, the client confirms the arrival, and the guard starts the shift, which moves the slot to in_progress.")
    s = Scene()
    INSIDE, CHECK, LOG_IN, DB_IN, CONF, DB_CONF, START, LOG_START, DB_START = 1.0, 1.6, 2.1, 2.5, 4.6, 5.0, 6.8, 7.2, 7.6
    steps(s, c, [("Guard reaches the site's geofence", 0.3, CHECK),
                 ("Checks in with the phone's GPS position", CHECK, DB_IN + 0.2),
                 ("The client confirms the arrival", CONF - 0.4, START),
                 ("Guard starts the shift", START, DB_START),
                 ("The slot is in progress", DB_START, T - 0.6)])
    x0, y0 = phone(s, c)
    base = [status_bar(x0, y0), text("Today's shift", x0 + 16, y0 + 62, "sans500", 18, D["text"]),
            f'<rect x="{x0 + 12}" y="{y0 + 78}" width="192" height="86" rx="12" fill="{D["card"]}" stroke="{D["line"]}"/>',
            text("Emporium Mall, Gate 2", x0 + 24, y0 + 100, "sans500", 13, D["text"]),
            text("08:00 to 20:00, Johar Town", x0 + 24, y0 + 118, "sans", 11, D["muted"])]
    # mini map with the geofence
    mxx, myy = x0 + 12, y0 + 174
    base.append(f'<rect x="{mxx}" y="{myy}" width="192" height="126" rx="12" fill="{D["map"]}"/>')
    for yy in (24, 74, 112):
        base.append(f'<line x1="{mxx}" x2="{mxx + 192}" y1="{myy + yy}" y2="{myy + yy}" stroke="{D["road"]}" stroke-width="6"/>')
    for xx in (40, 120, 170):
        base.append(f'<line x1="{mxx + xx}" x2="{mxx + xx}" y1="{myy}" y2="{myy + 126}" stroke="{D["road"]}" stroke-width="6"/>')
    gx, gy = mxx + 120, myy + 62
    base.append(f'<circle cx="{gx}" cy="{gy}" r="40" fill="{D["green_soft"]}" stroke="{D["green"]}" stroke-dasharray="4 4"/>')
    base.append(f'<rect x="{gx - 6}" y="{gy - 6}" width="12" height="12" rx="3" fill="{D["green"]}"/>')
    for i, lab in enumerate(["Shifts", "Jobs", "Invoices", "Account"]):
        tx = x0 + 32 + i * 51
        base.append(f'<circle cx="{tx}" cy="{y0 + 440}" r="3" fill="{D["accent"] if i == 0 else D["faint"]}"/>')
        base.append(text(lab, tx, y0 + 460, "sans", 10, D["text"] if i == 0 else D["muted"], anchor="middle"))
    s.base(f'<g clip-path="url(#scr)">{"".join(base)}</g>')
    s.raw(f'<g clip-path="url(#scr)"><g><circle r="11" fill="{D["accent_soft"]}"/><circle r="5.5" fill="{D["text"]}" stroke="{D["accent"]}" stroke-width="2.5"/>'
          f'<animateMotion dur="{B.f(T)}s" repeatCount="indefinite" path="M{mxx + 40} {myy + 122} L{mxx + 40} {myy + 74} L{gx - 14} {myy + 74}" '
          f'keyTimes="0;{B.f(0.2 / T)};{B.f(INSIDE / T)};1" keyPoints="0;0;1;1" calcMode="linear"/></g></g>')
    s.still.append(f'<circle cx="{gx - 14}" cy="{myy + 74}" r="5.5" fill="{D["text"]}" stroke="{D["accent"]}" stroke-width="2.5"/>')
    # status chip, message, button
    cx_, cy_ = x0 + 24, y0 + 136
    timed(s, [(0, DB_IN + 0.3, chip(cx_, cy_ - 4, "Guard assigned", D["muted"], D["card"], D["line"])),
              (DB_IN + 0.3, DB_START, chip(cx_, cy_ - 4, "Waiting for client", D["accent"], D["accent_soft"])),
              (DB_START, T - 0.6, chip(cx_, cy_ - 4, "In progress", D["green"], D["green_soft"])),
              (T - 0.6, T, chip(cx_, cy_ - 4, "Guard assigned", D["muted"], D["card"], D["line"]))])
    msg = lambda a, b: text(a, x0 + 16, y0 + 326, "sans", 11.5, D["body"]) + text(b, x0 + 16, y0 + 343, "sans", 11.5, D["body"])
    timed(s, [(0, INSIDE, msg("Head to the site to check in.", "Check-in opens inside the site area.")),
              (INSIDE, DB_IN + 0.3, msg("You are inside the site area.", "You can check in now.")),
              (DB_IN + 0.3, CONF + 0.4, msg("You are checked in. You can start", "once the client confirms your arrival.")),
              (CONF + 0.4, DB_START, msg("The client confirmed your arrival.", "You can start the shift.")),
              (DB_START, T - 0.6, msg("You are on duty. Check out when", "the shift ends.")),
              (T - 0.6, T, msg("Head to the site to check in.", "Check-in opens inside the site area."))])
    bx_, by_ = x0 + 16, y0 + 362
    timed(s, [(0, INSIDE, button(bx_, by_, 184, 36, "Check in", D["faint"], D["card"], D["line"])),
              (INSIDE, DB_IN + 0.3, button(bx_, by_, 184, 36, "Check in", D["ink"], D["accent"])),
              (DB_IN + 0.3, CONF + 0.4, button(bx_, by_, 184, 36, "Start shift", D["faint"], D["card"], D["line"])),
              (CONF + 0.4, DB_START, button(bx_, by_, 184, 36, "Start shift", D["ink"], D["accent"])),
              (DB_START, T - 0.6, button(bx_, by_, 184, 36, "Check out", D["text"], D["card"], D["line"])),
              (T - 0.6, T, button(bx_, by_, 184, 36, "Check in", D["faint"], D["card"], D["line"]))])
    tap(s, bx_ + 92, by_ + 18, CHECK)
    tap(s, bx_ + 92, by_ + 18, START)
    # push notification from the client's confirmation
    note = (f'<rect x="{x0 + 8}" y="{y0 + 32}" width="200" height="58" rx="14" fill="{D["card_hi"]}" stroke="{D["line"]}"/>'
            f'<rect x="{x0 + 18}" y="{y0 + 44}" width="16" height="16" rx="4" fill="{D["accent"]}"/>'
            + text("GuardGo", x0 + 42, y0 + 56, "sans500", 11, D["text"])
            + text("Arrival confirmed by the client", x0 + 18, y0 + 78, "sans", 11, D["body"]))
    s.raw(f'<g clip-path="url(#scr)"><g opacity="0">{animate("opacity", opacity_for([(CONF + 0.4, START - 0.5)]))}'
          f'<g>{translate([(0, "0 -70"), (CONF + 0.399, "0 -70"), (CONF + 0.75, "0 0"), (START - 0.5, "0 0"), (START - 0.2, "0 -70")])}{note}</g></g></g>')
    notch(s)
    # API log and the slot
    wire(s, c, "M566 260 C604 260 604 130 640 130")
    wire(s, c, "M1200 254 L1200 278")
    log_panel(s, c, 640, 20, 632, 234, "api", "REST API", [
        (None, "GET", "/api/shifts?status=upcoming", "200"),
        (LOG_IN, "POST", "/api/shift-slots/318/check-in", "200"),
        (CONF, "POST", "/api/shift-slots/318/client-confirm", "200"),
        (LOG_START, "POST", "/api/shift-slots/318/start", "200")])
    cols = [("field", 18), ("value", 230)]
    rows = [([("slot_status", D["muted"]),
              [(0, DB_IN - 0.1, "rostered", D["body"]), (DB_IN, DB_START - 0.1, "client_confirmation_pending", D["accent"]),
               (DB_START, T - 0.6, "in_progress", D["green"]), (T - 0.6, T, "rostered", D["body"])]], [DB_IN, DB_START]),
            ([("arrived_at", D["muted"]), [(0, DB_IN - 0.1, "null", D["faint"]), (DB_IN, T - 0.6, "2026-12-11T07:58", D["text"]), (T - 0.6, T, "null", D["faint"])]], [DB_IN]),
            ([("client_confirmed_at", D["muted"]), [(0, DB_CONF - 0.1, "null", D["faint"]), (DB_CONF, T - 0.6, "2026-12-11T08:01", D["text"]), (T - 0.6, T, "null", D["faint"])]], [DB_CONF]),
            ([("started_at", D["muted"]), [(0, DB_START - 0.1, "null", D["faint"]), (DB_START, T - 0.6, "2026-12-11T08:02", D["text"]), (T - 0.6, T, "null", D["faint"])]], [DB_START])]
    data_panel(s, c, 640, 278, 632, 222, "shift slot 318", "API response", cols, rows)
    s.raw(packet("M566 260 C604 260 604 130 640 130", CHECK + 0.05, LOG_IN, D["accent"]))
    s.raw(packet("M566 260 C604 260 604 130 640 130", START + 0.05, LOG_START, D["accent"]))
    s.raw(packet("M1200 254 L1200 278", LOG_IN + 0.05, DB_IN, D["accent"]))
    s.raw(packet("M1200 254 L1200 278", CONF + 0.05, DB_CONF, D["accent"]))
    s.raw(packet("M1200 254 L1200 278", LOG_START + 0.05, DB_START, D["accent"]))
    s.raw(packet("M566 260 C604 260 604 130 640 130", CONF + 0.05, CONF + 0.45, D["green"], reverse=True))
    return finish(o, s)


# ------------------------------------------------------------------ 3. Orion Intelligence Mobile: sign-in, 2FA, refresh
def orion(c):
    o = head("Orion Intelligence Mobile: two-factor sign-in and a silent token refresh",
             "The user signs in through POST /api/token, which asks for a two-factor code. The code goes to POST /api/token/2fa/verify, "
             "the token is saved in the Keychain, and POST /api/token/refresh renews it before the 30-minute expiry.")
    s = Scene()
    SIGN, LOG1, CODE_IN, PASTE, VERIFY, SAVED, HOME, REFRESH, RENEWED = 1.5, 2.0, 2.5, 3.1, 4.3, 4.7, 5.1, 8.8, 9.2
    steps(s, c, [("Sign in with username and password", 0.2, LOG1),
                 ("The server asks for a 2FA code", LOG1, VERIFY),
                 ("Token saved to the Keychain", VERIFY, 6.2),
                 ("Refreshed before the 30 minutes run out", 8.4, RENEWED + 0.3),
                 ("Still signed in, nothing interrupted", RENEWED + 0.3, T - 0.6)])
    x0, y0 = phone(s, c)
    scr = lambda inner: f'<g clip-path="url(#scr)"><rect x="{x0}" y="{y0}" width="216" height="480" fill="{D["screen"]}"/>{status_bar(x0, y0)}{inner}</g>'
    # screen 1: sign in
    field = lambda y, label: (text(label, x0 + 18, y, "sans", 11, D["muted"])
                              + f'<rect x="{x0 + 16}" y="{y + 8}" width="184" height="36" rx="9" fill="{D["card"]}" stroke="{D["line"]}"/>')
    sign = scr(f'<circle cx="{x0 + 108}" cy="{y0 + 92}" r="18" fill="none" stroke="{D["accent"]}" stroke-width="2"/>'
               f'<circle cx="{x0 + 108}" cy="{y0 + 92}" r="5" fill="{D["accent"]}"/>'
               + text("Orion Intelligence", x0 + 108, y0 + 140, "sans600", 17, D["text"], anchor="middle")
               + text("Sign in to continue", x0 + 108, y0 + 160, "sans", 12, D["muted"], anchor="middle")
               + field(y0 + 196, "Username") + field(y0 + 262, "Password")
               + button(x0 + 16, y0 + 330, 184, 38, "Sign in", D["ink"], D["accent"])
               + text("Use a recovery key", x0 + 108, y0 + 396, "sans", 11, D["muted"], anchor="middle"))
    s.show(sign, [(0, CODE_IN), (T - 0.6, T)])
    user = "analyst.k"
    for i in range(1, len(user) + 1):
        on = 0.2 + (i - 1) * 0.07
        off = on + 0.07 if i < len(user) else CODE_IN
        s.show(text(user[:i], x0 + 28, y0 + 231, "sans", 13, D["text"]), [(on, off)])
    for i in range(1, 9):
        on = 0.9 + (i - 1) * 0.05
        off = on + 0.05 if i < 8 else CODE_IN
        s.show(text("•" * i, x0 + 28, y0 + 298, "sans", 14, D["text"], track=2), [(on, off)])
    tap(s, x0 + 108, y0 + 349, SIGN)
    # screen 2: the 2FA code
    boxes = "".join(f'<rect x="{x0 + 16 + i * 31}" y="{y0 + 196}" width="26" height="36" rx="7" fill="{D["card"]}" stroke="{D["line"]}"/>' for i in range(6))
    code = scr(text("Two-factor code", x0 + 16, y0 + 92, "sans600", 18, D["text"])
               + text("Enter the 6-digit code from", x0 + 16, y0 + 118, "sans", 12, D["muted"])
               + text("your authenticator app.", x0 + 16, y0 + 135, "sans", 12, D["muted"])
               + boxes + button(x0 + 16, y0 + 256, 184, 36, "Paste code", D["text"], D["card"], D["line"]))
    s.show(code, [(CODE_IN, HOME)])
    for i, dgt in enumerate("482916"):
        s.show(text(dgt, x0 + 29 + i * 31, y0 + 219.5, "mono", 15, D["text"], anchor="middle"), [(PASTE + 0.25 + i * 0.07, HOME)])
    tap(s, x0 + 108, y0 + 274, PASTE)
    # screen 3: signed in, account tab
    tabs = "".join(f'<circle cx="{x0 + 24 + i * 42}" cy="{y0 + 440}" r="3" fill="{D["accent"] if i == 4 else D["faint"]}"/>'
                   + text(lab, x0 + 24 + i * 42, y0 + 460, "sans", 8.5, D["text"] if i == 4 else D["muted"], anchor="middle")
                   for i, lab in enumerate(["Home", "Intel", "Vault", "Alerts", "Account"]))
    acct = scr(text("Account", x0 + 16, y0 + 62, "sans600", 18, D["text"])
               + f'<rect x="{x0 + 12}" y="{y0 + 78}" width="192" height="108" rx="12" fill="{D["card"]}" stroke="{D["line"]}"/>'
               + text("analyst.k", x0 + 26, y0 + 104, "sans500", 14, D["text"])
               + chip(x0 + 26, y0 + 114, "analyst", D["accent"], D["accent_soft"], size=10, h=20, pad=8)
               + chip(x0 + 90, y0 + 114, "active", D["green"], D["green_soft"], size=10, h=20, pad=8)
               + text("Verified 3 Mar 2026", x0 + 26, y0 + 156, "sans", 11, D["muted"])
               + text("Licence: General Intelligence", x0 + 26, y0 + 174, "sans", 11, D["muted"])
               + "".join(f'<rect x="{x0 + 12}" y="{y0 + 200 + i * 46}" width="192" height="38" rx="10" fill="{D["card"]}"/>'
                         + text(lab, x0 + 26, y0 + 223 + i * 46, "sans", 12, D["body"])
                         + text(val, x0 + 192, y0 + 223 + i * 46, "sans", 11, D["green"] if val == "On" else D["muted"], anchor="end")
                         for i, (lab, val) in enumerate([("Update password", ""), ("Two-factor sign-in", "On"), ("Delete account", "")]))
               + tabs)
    s.show(acct, [(HOME, T - 0.6)])
    # the session indicator on the phone, refreshing quietly
    sess = lambda lab, col: (f'<rect x="{x0 + 98}" y="{y0 + 48}" width="104" height="22" rx="11" fill="{D["card"]}" stroke="{D["line"]}"/>'
                             f'<circle cx="{x0 + 110}" cy="{y0 + 59}" r="3.5" fill="{col}"/>' + text(lab, x0 + 119, y0 + 63, "sans", 10, D["body"]))
    timed(s, [(HOME + 0.2, REFRESH - 0.1, sess("Session 30 min", D["green"])),
              (REFRESH - 0.1, RENEWED + 0.2, sess("Refreshing", D["accent"])),
              (RENEWED + 0.2, T - 0.6, sess("Session 30 min", D["green"]))])
    notch(s)
    wire(s, c, "M566 260 C604 260 604 130 640 130")
    wire(s, c, "M1200 254 L1200 278")
    log_panel(s, c, 640, 20, 632, 234, "api", "Orion API", [
        (LOG1, "POST", "/api/token", "200"),
        (LOG1 + 0.3, "", "two_factor_required, temp_token issued", ""),
        (VERIFY, "POST", "/api/token/2fa/verify", "200"),
        (REFRESH, "POST", "/api/token/refresh", "200")])
    cols = [("key", 18), ("value", 200)]
    rows = [([("session", D["muted"]),
              [(0, LOG1 - 0.1, "signed_out", D["faint"]), (LOG1, SAVED - 0.1, "two_factor_required", D["accent"]),
               (SAVED, T - 0.6, "signed_in", D["green"]), (T - 0.6, T, "signed_out", D["faint"])]], [LOG1, SAVED]),
            ([("access_token", D["muted"]),
              [(0, SAVED - 0.1, "null", D["faint"]), (SAVED, RENEWED - 0.1, "eyJhbGciOiJIUzI1NiJ9.eyJzdWIi…Qf3", D["text"]),
               (RENEWED, T - 0.6, "eyJhbGciOiJIUzI1NiJ9.eyJzdWIi…w8K", D["green"]), (T - 0.6, T, "null", D["faint"])]], [SAVED, RENEWED]),
            ([("expires_in", D["muted"]),
              [(0, SAVED - 0.1, "null", D["faint"]), (SAVED, 6.4, "30:00", D["text"]), (6.4, 7.6, "15:00", D["text"]),
               (7.6, RENEWED - 0.1, "02:00", D["accent"]), (RENEWED, T - 0.6, "30:00", D["green"]), (T - 0.6, T, "null", D["faint"])]], [RENEWED]),
            ([("stored_in", D["muted"]), ("iOS Keychain / Android Keystore", D["body"])], None)]
    data_panel(s, c, 640, 278, 632, 222, "session", "secure storage", cols, rows)
    timed(s, [(6.2, RENEWED, text("time-lapse", 1254, 397, "mono", 11, D["faint"], anchor="end"))])
    s.raw(packet("M566 260 C604 260 604 130 640 130", SIGN + 0.05, LOG1, D["accent"]))
    s.raw(packet("M566 260 C604 260 604 130 640 130", PASTE + 0.7, VERIFY, D["accent"]))
    s.raw(packet("M566 260 C604 260 604 130 640 130", REFRESH - 0.4, REFRESH, D["accent"]))
    s.raw(packet("M1200 254 L1200 278", VERIFY + 0.05, SAVED, D["green"]))
    s.raw(packet("M1200 254 L1200 278", REFRESH + 0.05, RENEWED, D["green"]))
    return finish(o, s)


# ------------------------------------------------------------------ 4. SubKeyStore: order on WhatsApp
def subkeystore(c):
    o = head("SubKeyStore: a customer orders on WhatsApp",
             "On the Canva Pro page the customer picks the 1 year plan and clicks Order on WhatsApp. GET /order/canva-pro counts the "
             "click by incrementing orderClicks and redirects to WhatsApp with the order message filled in, and the seller panel shows the click.")
    s = Scene()
    PICK, ORDER, LOG_O, DB_O, CHAT, SENT, PANEL = 1.0, 2.4, 2.9, 3.2, 3.8, 5.0, 6.8
    steps(s, c, [("Customer picks the 1 year plan", 0.4, ORDER),
                 ("Clicks Order on WhatsApp", ORDER, LOG_O),
                 ("Server counts the click and redirects", LOG_O, CHAT),
                 ("WhatsApp opens with the order", CHAT, PANEL),
                 ("The seller sees the click in the panel", PANEL, T - 0.6)])
    bx, by = browser(s, c, 300, 20, 540, 480,
                     [(0, CHAT - 0.1, "localhost:3000/p/canva-pro"),
                      (CHAT, PANEL - 0.1, "wa.me/923001234567?text=Hi%20Apex%20PLUS%2C%20I'd…"),
                      (PANEL, T - 0.6, "localhost:3000/panel"), (T - 0.6, T, "localhost:3000/p/canva-pro")])
    # product page
    pg = [f'<rect x="{bx}" y="{by}" width="540" height="440" fill="{D["screen"]}"/>',
          text("Apex PLUS", bx + 24, by + 34, "sans600", 15, D["text"])]
    for i, lab in enumerate(["Tools", "Guides", "How to order"]):
        pg.append(text(lab, bx + 300 + i * 70, by + 34, "sans", 12, D["muted"]))
    pg.append(f'<line x1="{bx}" x2="{bx + 540}" y1="{by + 52}" y2="{by + 52}" stroke="{D["line"]}"/>')
    pg.append(f'<rect x="{bx + 24}" y="{by + 76}" width="200" height="200" rx="16" fill="{D["card"]}" stroke="{D["line"]}"/>')
    pg.append(f'<rect x="{bx + 84}" y="{by + 136}" width="80" height="80" rx="20" fill="#2a5bd7"/>')
    pg.append(text("CP", bx + 124, by + 186, "sans600", 28, "#ffffff", anchor="middle"))
    px = bx + 248
    pg.append(text("Design tools", px, by + 92, "sans", 11, D["muted"]))
    pg.append(text("Canva Pro", px, by + 120, "sans600", 22, D["text"]))
    pg.append(text("Private account, delivered on WhatsApp", px, by + 142, "sans", 12, D["body"]))
    pg.append(text("Plan", px, by + 176, "sans", 11, D["muted"]))
    pg.append(button(px + 140, by + 186, 120, 34, "1 year", D["muted"], D["screen"], D["line"], 12))
    pg.append(text("Order on WhatsApp opens a chat", px, by + 330, "sans", 11, D["faint"]))
    pg.append(text("with your order already written.", px, by + 346, "sans", 11, D["faint"]))
    s.show(clip("".join(pg)), [(0, CHAT - 0.1), (T - 0.6, T)])
    timed(s, [(0, PICK, button(px, by + 186, 130, 34, "1 month", D["text"], D["card_hi"], D["accent"], 12)),
              (PICK, CHAT - 0.1, button(px, by + 186, 130, 34, "1 month", D["muted"], D["screen"], D["line"], 12)),
              (PICK, CHAT - 0.1, button(px + 140, by + 186, 120, 34, "1 year", D["text"], D["card_hi"], D["accent"], 12)),
              (T - 0.6, T, button(px, by + 186, 130, 34, "1 month", D["text"], D["card_hi"], D["accent"], 12)),
              (0, PICK, text("Rs 350", px, by + 260, "sans600", 22, D["accent"])),
              (PICK, CHAT - 0.1, text("Rs 1,500", px, by + 260, "sans600", 22, D["accent"])),
              (T - 0.6, T, text("Rs 350", px, by + 260, "sans600", 22, D["accent"]))])
    s.show(button(px, by + 280, 260, 40, "Order on WhatsApp", D["ink"], D["green"], None, 14), [(0, CHAT - 0.1), (T - 0.6, T)])
    # WhatsApp chat
    msg = "Hi Apex PLUS, I'd like Canva Pro (1 year) for Rs 1,500."
    ch = [f'<rect x="{bx}" y="{by}" width="540" height="440" fill="#0b141a"/>',
          f'<rect x="{bx}" y="{by}" width="540" height="56" fill="#202c33"/>',
          f'<circle cx="{bx + 36}" cy="{by + 28}" r="16" fill="{D["accent"]}"/>', text("A", bx + 36, by + 34, "sans600", 15, D["ink"], anchor="middle"),
          text("Apex PLUS", bx + 62, by + 26, "sans500", 14, D["text"]), text("Business account", bx + 62, by + 43, "sans", 11, D["muted"]),
          f'<rect x="{bx}" y="{by + 392}" width="540" height="48" fill="#202c33"/>',
          f'<rect x="{bx + 14}" y="{by + 400}" width="460" height="32" rx="16" fill="#2a3942"/>',
          f'<circle cx="{bx + 506}" cy="{by + 416}" r="17" fill="{D["green"]}"/>',
          f'<path d="M{bx + 499} {by + 409} l15 7 l-15 7 l3 -7 z" fill="{D["ink"]}"/>']
    s.show(clip("".join(ch)), [(CHAT, PANEL - 0.1)])
    s.show(text(msg, bx + 28, by + 421, "sans", 12.5, D["text"]), [(CHAT + 0.3, SENT)])
    bubble = (f'<rect x="{bx + 170}" y="{by + 318}" width="352" height="54" rx="10" fill="#005c4b"/>'
              + text(msg, bx + 184, by + 342, "sans", 12, "#e9edef")
              + text("10:42", bx + 470, by + 362, "sans", 10, "#8fb5ab")
              + f'<path d="M{bx + 499} {by + 358} l3 3 l6 -7 M{bx + 504} {by + 358} l3 3 l6 -7" fill="none" stroke="#53bdeb" stroke-width="1.6"/>')
    s.show(bubble, [(SENT, PANEL - 0.1)])
    tap(s, bx + 506, by + 416, SENT - 0.15)
    # seller panel
    pn = [f'<rect x="{bx}" y="{by}" width="540" height="440" fill="{D["screen"]}"/>',
          f'<rect x="{bx}" y="{by}" width="124" height="440" fill="{D["card"]}"/>', text("Apex PLUS", bx + 18, by + 30, "sans600", 14, D["text"])]
    for i, lab in enumerate(["Dashboard", "Products", "Leads", "Suppliers", "Ledger", "Team"]):
        yy = by + 64 + i * 34
        if i == 0:
            pn.append(f'<rect x="{bx + 8}" y="{yy - 17}" width="108" height="28" rx="7" fill="{D["card_hi"]}"/>'
                      f'<rect x="{bx + 8}" y="{yy - 11}" width="3" height="16" rx="1.5" fill="{D["accent"]}"/>')
        pn.append(text(lab, bx + 22, yy + 1, "sans", 13, D["text"] if i == 0 else D["muted"]))
    mx = bx + 144
    pn.append(text("Dashboard", mx, by + 34, "sans500", 18, D["text"]))
    pn.append(text("Most clicked products", mx, by + 74, "sans", 12, D["muted"]))
    items = [("Canva Pro", 42, D["accent"]), ("Microsoft 365", 37, D["muted"]), ("Grammarly Premium", 21, D["muted"])]
    for i, (name, n, col) in enumerate(items):
        yy = by + 108 + i * 44
        pn.append(text(name, mx, yy, "sans", 13, D["text"] if i == 0 else D["body"]))
        pn.append(text(f"{n} clicks", bx + 520, yy, "mono", 12, col, anchor="end"))
        pn.append(f'<rect x="{mx}" y="{yy + 10}" width="376" height="4" rx="2" fill="{D["line"]}"/>'
                  f'<rect x="{mx}" y="{yy + 10}" width="{376 * n / 42:.0f}" height="4" rx="2" fill="{col}"/>')
    s.show(clip("".join(pn)), [(PANEL, T - 0.6)])
    s.raw(flash(f'<rect x="{mx - 8}" y="{by + 88}" width="392" height="34" rx="6" fill="{D["accent"]}"/>', [PANEL + 0.3], 1.4, 0.14))
    cursor(s, [(0, bx + 460, by + 400), (0.3, bx + 460, by + 400), (0.9, px + 200, by + 203), (1.5, px + 200, by + 203),
               (2.2, px + 130, by + 300), (3.4, px + 130, by + 300), (4.3, bx + 506, by + 416), (T - 0.6, bx + 506, by + 416),
               (T, bx + 460, by + 400)], [(PICK, px + 200, by + 203), (ORDER, px + 130, by + 300)])
    wire(s, c, "M840 210 C856 210 856 130 872 130")
    wire(s, c, "M1220 254 L1220 278")
    log_panel(s, c, 872, 20, 400, 234, "server.js", "Express, React Router", [
        (None, "GET", "/p/canva-pro", "200"),
        (LOG_O, "GET", "/order/canva-pro?v=9d1e", "302"),
        (LOG_O + 0.3, "", "redirect to wa.me with the order", ""),
        (PANEL + 0.1, "GET", "/panel", "200")], size=11.5)
    cols = [("slug", 16), ("price", 150), ("orderClicks", 216), ("stock", 316)]
    rows = [([("canva-pro", D["text"]), ("35000", D["body"]),
              [(0, DB_O - 0.1, "41", D["body"]), (DB_O, T - 0.6, "42", D["accent"]), (T - 0.6, T, "41", D["body"])], ("AVAILABLE", D["green"])], [DB_O]),
            ([("microsoft-365", D["body"]), ("99900", D["body"]), ("37", D["body"]), ("AVAILABLE", D["green"])], None),
            ([("grammarly", D["body"]), ("80000", D["body"]), ("21", D["body"]), ("SOLD_OUT", RED)], None)]
    data_panel(s, c, 872, 278, 400, 222, "Product", "Prisma, PostgreSQL", cols, rows, size=11.5)
    s.raw(packet("M840 210 C856 210 856 130 872 130", ORDER + 0.05, LOG_O, D["accent"]))
    s.raw(packet("M1220 254 L1220 278", LOG_O + 0.05, DB_O, D["accent"]))
    s.raw(packet("M840 210 C856 210 856 130 872 130", LOG_O + 0.3, CHAT, D["green"], reverse=True))
    return finish(o, s)


# ------------------------------------------------------------------ 5. Al-Hamd CMS: attendance
def alhamd(c):
    o = head("Al-Hamd CMS: a teacher marks attendance",
             "In the staff portal the teacher marks each student in ICS 11 and saves. POST /api/attendance/mark upserts one Attendance "
             "row per student and answers Attendance marked successfully, and a student then sees it through GET /api/attendance/my-attendance.")
    s = Scene()
    MARKS = [0.7, 1.1, 1.5, 1.9, 2.3]
    SAVE, LOG_S, ROWS0, TOAST, STUDENT, LOG_ST = 3.0, 3.5, 3.8, 4.8, 7.6, 7.9
    steps(s, c, [("Teacher opens class ICS 11", 0.2, MARKS[0]),
                 ("Marks each student", MARKS[0], SAVE),
                 ("Saves the register", SAVE, ROWS0),
                 ("Express upserts one row per student", ROWS0, STUDENT),
                 ("The student sees it on their portal", STUDENT, T - 0.6)])
    bx, by = browser(s, c, 300, 20, 540, 480,
                     [(0, STUDENT - 0.1, "localhost:5173/attendance"), (STUDENT, T - 0.6, "localhost:5174/my-attendance"),
                      (T - 0.6, T, "localhost:5173/attendance")])
    st = [f'<rect x="{bx}" y="{by}" width="540" height="440" fill="{D["screen"]}"/>',
          f'<rect x="{bx}" y="{by}" width="124" height="440" fill="{D["card"]}"/>', text("Al-Hamd", bx + 18, by + 30, "sans600", 15, D["text"])]
    for i, lab in enumerate(["Dashboard", "Attendance", "Fee challans", "Salaries", "Students"]):
        yy = by + 64 + i * 34
        if i == 1:
            st.append(f'<rect x="{bx + 8}" y="{yy - 17}" width="108" height="28" rx="7" fill="{D["card_hi"]}"/>'
                      f'<rect x="{bx + 8}" y="{yy - 11}" width="3" height="16" rx="1.5" fill="{D["accent"]}"/>')
        st.append(text(lab, bx + 22, yy + 1, "sans", 13, D["text"] if i == 1 else D["muted"]))
    mx = bx + 144
    st.append(text("Mark attendance", mx, by + 34, "sans500", 18, D["text"]))
    st.append(chip(mx, by + 48, "ICS 11", D["text"], D["card"], D["line"]))
    st.append(chip(mx + 70, by + 48, "Thu, 11 Dec 2026", D["muted"], D["card"], D["line"]))
    students = [("24-ICS-01", "Ahmed Raza", "P"), ("24-ICS-02", "Fatima Noor", "P"), ("24-ICS-03", "Hamza Ali", "A"),
                ("24-ICS-04", "Zainab Khan", "P"), ("24-ICS-05", "Usman Tariq", "L")]
    pill_x = {"P": mx + 290, "A": mx + 318, "L": mx + 346}
    pill_c = {"P": D["green"], "A": RED, "L": D["accent"]}
    for i, (roll, name, _) in enumerate(students):
        ry = by + 106 + i * 46
        st.append(text(roll, mx, ry, "mono", 11, D["muted"]))
        st.append(text(name, mx + 88, ry, "sans", 13, D["text"]))
        for k, px in pill_x.items():
            st.append(f'<rect x="{px - 12}" y="{ry - 16}" width="24" height="22" rx="6" fill="{D["card"]}" stroke="{D["line"]}"/>'
                      + text(k, px, ry - 0.5, "sans500", 11, D["muted"], anchor="middle"))
        st.append(f'<line x1="{mx}" x2="{bx + 524}" y1="{ry + 16}" y2="{ry + 16}" stroke="{D["line"]}"/>')
    st.append(button(mx, by + 352, 160, 36, "Save attendance", D["ink"], D["accent"]))
    s.show(clip("".join(st)), [(0, STUDENT - 0.1), (T - 0.6, T)])
    for i, (roll, name, mark) in enumerate(students):
        ry = by + 106 + i * 46
        px = pill_x[mark]
        s.show(f'<rect x="{px - 12}" y="{ry - 16}" width="24" height="22" rx="6" fill="{pill_c[mark]}"/>'
               + text(mark, px, ry - 0.5, "sans600", 11, D["ink"], anchor="middle"), [(MARKS[i], STUDENT - 0.1)])
    toast = (f'<rect x="{mx + 176}" y="{by + 352}" width="200" height="36" rx="10" fill="{D["green_soft"]}" stroke="{D["green"]}"/>'
             + text("Attendance marked successfully", mx + 188, by + 374.5, "sans", 11.5, D["green"]))
    s.show(toast, [(TOAST, STUDENT - 0.1)])
    # the student portal
    sp = [f'<rect x="{bx}" y="{by}" width="540" height="440" fill="{D["screen"]}"/>',
          text("Student portal", bx + 24, by + 34, "sans600", 15, D["text"]),
          f'<line x1="{bx}" x2="{bx + 540}" y1="{by + 52}" y2="{by + 52}" stroke="{D["line"]}"/>',
          text("My attendance", bx + 24, by + 88, "sans500", 18, D["text"]),
          text("Hamza Ali, ICS 11, December 2026", bx + 24, by + 108, "sans", 12, D["muted"])]
    for i, (lab, n, col) in enumerate([("Present", "8", D["green"]), ("Absent", "1", RED), ("Leave", "0", D["accent"])]):
        x = bx + 24 + i * 112
        sp.append(f'<rect x="{x}" y="{by + 124}" width="100" height="64" rx="12" fill="{D["card"]}" stroke="{D["line"]}"/>')
        sp.append(text(n, x + 14, by + 158, "sans600", 22, col))
        sp.append(text(lab, x + 14, by + 178, "sans", 11, D["muted"]))
    days = [(1, "P"), (2, "P"), (3, "P"), (4, "P"), (7, "P"), (8, "P"), (9, "P"), (10, "P"), (11, "A")]
    sp.append(text("School days in December", bx + 24, by + 206, "sans", 11, D["muted"]))
    for i, (day, d) in enumerate(days):
        x = bx + 24 + (i % 7) * 50
        y = by + 220 + (i // 7) * 50
        col = {"P": D["green"], "A": RED}[d]
        sp.append(f'<rect x="{x}" y="{y}" width="42" height="42" rx="9" fill="{D["card"]}" stroke="{col}"/>')
        sp.append(text(str(day), x + 21, y + 26, "mono", 12, D["text"], anchor="middle"))
    sp.append(text("Thu 11 Dec: Absent", bx + 24 + 2 * 50 + 10, by + 296, "sans", 12, RED))
    s.show(clip("".join(sp)), [(STUDENT, T - 0.6)])
    cursor(s, [(0, bx + 470, by + 420)] + [p for i, t0 in enumerate(MARKS) for p in
               [(t0 - 0.3, pill_x[students[i][2]], by + 106 + i * 46 - 5), (t0 + 0.05, pill_x[students[i][2]], by + 106 + i * 46 - 5)]]
           + [(2.8, mx + 80, by + 370), (SAVE + 0.1, mx + 80, by + 370), (4.2, bx + 470, by + 420), (T, bx + 470, by + 420)],
           [(t0, pill_x[students[i][2]], by + 106 + i * 46 - 5) for i, t0 in enumerate(MARKS)] + [(SAVE, mx + 80, by + 370)])
    wire(s, c, "M840 210 C856 210 856 130 872 130")
    wire(s, c, "M1220 254 L1220 278")
    log_panel(s, c, 872, 20, 400, 234, "backend", "Express", [
        (None, "GET", "/api/attendance/class/11/grid", "200"),
        (LOG_S, "POST", "/api/attendance/mark", "200"),
        (LOG_S + 0.3, "", "5 rows, Attendance marked", ""),
        (LOG_ST, "GET", "/api/attendance/my-attendance", "200")], size=11.5)
    cols = [("studentId", 16), ("classId", 112), ("date", 186), ("status", 300)]
    rows = []
    for i, (roll, name, mark) in enumerate(students):
        t0 = ROWS0 + i * 0.18
        status = {"P": ("PRESENT", D["green"]), "A": ("ABSENT", RED), "L": ("LEAVE", D["accent"])}[mark]
        rows.append(([[(t0, T - 0.6, str(141 + i), D["text"])], [(t0, T - 0.6, "11", D["body"])],
                      [(t0, T - 0.6, "2026-12-11", D["body"])], [(t0, T - 0.6, status[0], status[1])]], [t0]))
    data_panel(s, c, 872, 278, 400, 222, "Attendance", "Prisma, PostgreSQL", cols, rows, size=11.5, row_h=25)
    s.raw(packet("M840 210 C856 210 856 130 872 130", SAVE + 0.05, LOG_S, D["accent"]))
    s.raw(packet("M1220 254 L1220 278", LOG_S + 0.05, ROWS0, D["accent"]))
    s.raw(packet("M840 210 C856 210 856 130 872 130", LOG_S + 0.4, TOAST, D["green"], reverse=True))
    return finish(o, s)


SCENES = {"dispatch": dispatch, "guardgo": guardgo, "orion": orion, "subkeystore": subkeystore, "alhamd": alhamd}

if __name__ == "__main__":
    out = sys.argv[1] if len(sys.argv) > 1 else "assets"
    only = sys.argv[2:] or list(SCENES)
    for key in only:
        for name, colors in B.THEMES.items():
            with open(f"{out}/scene-{key}-{name}.svg", "w", encoding="utf-8", newline="\n") as fh:
                fh.write(SCENES[key](colors))
        print("built", key)
