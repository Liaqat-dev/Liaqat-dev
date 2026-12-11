"""Build the contribution activity chart (dark and light SVG) from the public GitHub calendar.

Usage: python scripts/activity.py [username] [output_dir]
Standard library only, so it runs in GitHub Actions without installing anything.
"""
import html
import re
import sys
import urllib.request
from datetime import date, timedelta

USER = sys.argv[1] if len(sys.argv) > 1 else "Liaqat-dev"
OUT = sys.argv[2] if len(sys.argv) > 2 else "assets"

THEMES = {
    "dark": dict(title="#f0f3f6", body="#c4ccd5", muted="#8a939e", faint="#5b636d",
                 band="#161b22", line="#2a313b", bar="#3a424d", accent="#e8a93f"),
    "light": dict(title="#1b1f24", body="#3d454e", muted="#636c76", faint="#9aa3ad",
                  band="#f6f8fa", line="#d6dce2", bar="#c9d1d9", accent="#a86a00"),
}
SANS = "'IBM Plex Sans','Segoe UI',-apple-system,BlinkMacSystemFont,Helvetica,Arial,sans-serif"
MONO = "ui-monospace,'Cascadia Mono',SFMono-Regular,Consolas,Menlo,monospace"
WEEKDAYS = ["Sunday", "Monday", "Tuesday", "Wednesday", "Thursday", "Friday", "Saturday"]


def fetch(user):
    req = urllib.request.Request(f"https://github.com/users/{user}/contributions",
                                 headers={"User-Agent": "profile-activity-chart"})
    page = urllib.request.urlopen(req, timeout=30).read().decode("utf-8")
    dates = dict(re.findall(r'data-date="(\d{4}-\d{2}-\d{2})"\s+id="([^"]+)"', page))
    dates = {v: k for k, v in dates.items()}  # id -> date
    days = {}
    for cell_id, label in re.findall(r'<tool-tip[^>]*for="([^"]+)"[^>]*>([^<]*)</tool-tip>', page):
        if cell_id not in dates:
            continue
        m = re.match(r"(\d[\d,]*|No) contributions?", label)
        if m:
            days[date.fromisoformat(dates[cell_id])] = 0 if m.group(1) == "No" else int(m.group(1).replace(",", ""))
    if len(days) < 300:
        raise SystemExit(f"calendar looks wrong: only {len(days)} days parsed")
    return dict(sorted(days.items()))


def stats(days):
    ds = list(days)
    total = sum(days.values())
    longest = run = 0
    for d in ds:
        run = run + 1 if days[d] else 0
        longest = max(longest, run)
    # current streak: today may still be empty, so start from yesterday in that case
    i = len(ds) - 1
    if days[ds[i]] == 0:
        i -= 1
    current = 0
    while i >= 0 and days[ds[i]]:
        current += 1
        i -= 1
    active = sum(1 for v in days.values() if v)
    best_day = max(ds, key=lambda d: days[d])
    # weeks start on Sunday, like the GitHub calendar
    weeks = {}
    for d, v in days.items():
        start = d - timedelta(days=(d.weekday() + 1) % 7)
        weeks[start] = weeks.get(start, 0) + v
    weekday = [0] * 7
    for d, v in days.items():
        weekday[(d.weekday() + 1) % 7] += v
    return dict(total=total, longest=longest, current=current, active=active,
                best_day=best_day, best_day_n=days[best_day], weeks=weeks, weekday=weekday,
                first=ds[0], last=ds[-1])


def esc(s):
    return html.escape(str(s), quote=True)


def t(x, y, s, size, fill, weight=400, anchor="start", mono=False, track=0):
    fam = MONO if mono else SANS
    ls = f' letter-spacing="{track}"' if track else ""
    return (f'<text x="{x:.1f}" y="{y:.1f}" font-family="{esc(fam)}" font-size="{size}" '
            f'font-weight="{weight}" fill="{fill}" text-anchor="{anchor}"{ls}>{esc(s)}</text>')


def nice_max(v):
    for step in (5, 10, 20, 25, 50, 100, 200, 250, 500, 1000):
        if v <= step * 4:
            return step * 4, step
    return v, v // 4


def build(s, c):
    W, H = 1280, 468
    o = [f'<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}" role="img" aria-labelledby="t d">',
         f'<title id="t">{s["total"]} contributions in the last year</title>',
         f'<desc id="d">Weekly contributions from {s["first"]:%B %Y} to {s["last"]:%B %Y}. '
         f'Longest streak {s["longest"]} days, current streak {s["current"]} days, '
         f'{s["active"]} active days.</desc>']

    # ---- header: total on the left, three figures on the right
    o.append(t(0, 64, f'{s["total"]:,}', 64, c["title"], 600, track=-1.5))
    o.append(t(0, 100, f'contributions from {s["first"]:%b %Y} to {s["last"]:%b %Y}', 20, c["muted"]))
    def days_n(n):
        return f"{n} day" if n == 1 else f"{n} days"
    figs = [("Active days", f'{s["active"]}'),
            ("Longest streak", days_n(s["longest"])),
            ("Current streak", days_n(s["current"])),
            ("Best day", f'{s["best_day_n"]} on {s["best_day"]:%b} {s["best_day"].day}')]
    for i, (label, val) in enumerate(figs):
        fx = 440 + i * 180
        o.append(t(fx, 64, val, 26, c["title"], 500))
        o.append(t(fx, 96, label, 16, c["muted"]))

    # ---- main chart: one bar per week
    cx, cy, cw, ch = 40, 156, 860, 236
    weeks = list(s["weeks"].items())
    peak = max(v for _, v in weeks) or 1
    top, step = nice_max(peak)
    for k in range(5):
        gy = cy + ch - ch * k / 4
        o.append(f'<line x1="{cx}" x2="{cx + cw}" y1="{gy:.1f}" y2="{gy:.1f}" stroke="{c["line"]}" stroke-width="1"'
                 f'{"" if k == 0 else " stroke-dasharray=\"2 4\""}/>')
        o.append(t(cx - 12, gy + 4, step * k, 12, c["faint"], anchor="end", mono=True))
    slot = cw / len(weeks)
    bw = max(slot - 4, 2)
    best_week = max(weeks, key=lambda w: w[1])[0]
    last_month = None
    for i, (start, v) in enumerate(weeks):
        x = cx + i * slot + (slot - bw) / 2
        h = ch * v / top
        if v:
            fill = c["accent"] if start == best_week else c["bar"]
            o.append(f'<rect x="{x:.1f}" y="{cy + ch - h:.1f}" width="{bw:.1f}" height="{max(h, 2):.1f}" rx="2" fill="{fill}"/>')
        mid = start + timedelta(days=3)
        if mid.month != last_month and mid.day <= 7:
            o.append(t(x, cy + ch + 28, f"{mid:%b}", 13, c["muted"], mono=True))
            last_month = mid.month
        if start == best_week:
            label = f"Busiest week: {v}"
            anchor = "end" if i > len(weeks) * 0.7 else "start"
            lx = x + bw if anchor == "end" else x
            o.append(t(lx, cy + ch - h - 12, label, 14, c["accent"], 500, anchor=anchor))

    # ---- side: contributions by weekday, as a ranked list with thin bars
    sx, sy, sw = 980, 164, 300
    o.append(t(sx, sy, "By day of the week", 16, c["title"], 500))
    wmax = max(s["weekday"]) or 1
    for i, name in enumerate(WEEKDAYS):
        y = sy + 34 + i * 30
        v = s["weekday"][i]
        o.append(t(sx, y, name, 14, c["body"]))
        o.append(t(sx + sw, y, v, 13, c["muted"], anchor="end", mono=True))
        o.append(f'<rect x="{sx}" y="{y + 7}" width="{sw}" height="3" rx="1.5" fill="{c["line"]}"/>')
        o.append(f'<rect x="{sx}" y="{y + 7}" width="{sw * v / wmax:.1f}" height="3" rx="1.5" '
                 f'fill="{c["accent"] if v == wmax else c["muted"]}"/>')

    o.append(t(0, H - 4, f'Updated {s["last"]:%B} {s["last"].day}, {s["last"]:%Y}', 12, c["faint"], mono=True))
    o.append("</svg>")
    return "\n".join(o)


if __name__ == "__main__":
    data = stats(fetch(USER))
    for name, colors in THEMES.items():
        with open(f"{OUT}/activity-{name}.svg", "w", encoding="utf-8", newline="\n") as fh:
            fh.write(build(data, colors))
    print(f'{data["total"]} contributions, longest streak {data["longest"]}, current {data["current"]}')
