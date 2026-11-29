"""Draw the last year of contributions as a scope trace: dist/activity-{dark,light}.svg.

Run daily by .github/workflows/activity.yml. With GITHUB_TOKEN set it reads the
GraphQL contribution calendar; without one it reads the public calendar page,
which is handy for previewing locally.
"""
from __future__ import annotations

import datetime as dt
import json
import os
import re
import sys
import urllib.request

from scope import THEMES, Doc, graticule, instrument, marker, measure, polyline

LOGIN = os.environ.get("PROFILE_LOGIN", "jatin-encrypted")
OUT = os.environ.get("OUT_DIR", "dist")
UA = {"User-Agent": "profile-activity-card"}

QUERY = """query($login: String!) { user(login: $login) { contributionsCollection {
  contributionCalendar { weeks { contributionDays { date contributionCount } } } } } }"""


def from_graphql(token: str) -> list[tuple[dt.date, int]]:
    req = urllib.request.Request(
        "https://api.github.com/graphql",
        data=json.dumps({"query": QUERY, "variables": {"login": LOGIN}}).encode(),
        headers={**UA, "Authorization": f"bearer {token}", "Content-Type": "application/json"})
    with urllib.request.urlopen(req, timeout=30) as r:
        body = json.load(r)
    if "errors" in body:
        sys.exit("GraphQL error: " + json.dumps(body["errors"]))
    weeks = body["data"]["user"]["contributionsCollection"]["contributionCalendar"]["weeks"]
    return [(dt.date.fromisoformat(d["date"]), d["contributionCount"])
            for w in weeks for d in w["contributionDays"]]


def from_public_page() -> list[tuple[dt.date, int]]:
    """Parse the public calendar page; CALENDAR_HTML=<file> reads a saved copy instead."""
    if os.environ.get("CALENDAR_HTML"):
        with open(os.environ["CALENDAR_HTML"], encoding="utf-8") as fh:
            page = fh.read()
    else:
        req = urllib.request.Request(f"https://github.com/users/{LOGIN}/contributions", headers=UA)
        with urllib.request.urlopen(req, timeout=30) as r:
            page = r.read().decode("utf-8")
    dates = dict(re.findall(r'data-date="([\d-]+)"[^>]*?id="([^"]+)"', page))
    dates = {cell: day for day, cell in dates.items()}
    counts = {}
    for cell, tip in re.findall(r'<tool-tip[^>]*for="([^"]+)"[^>]*>([^<]*)</tool-tip>', page):
        if cell in dates:
            m = re.match(r"([\d,]+) contribution", tip)
            counts[dates[cell]] = int(m.group(1).replace(",", "")) if m else 0
    return sorted((dt.date.fromisoformat(d), c) for d, c in counts.items())


def stats(days: list[tuple[dt.date, int]]) -> dict:
    counts = [c for _, c in days]
    longest = run = 0
    for c in counts:
        run = run + 1 if c else 0
        longest = max(longest, run)
    current = 0
    for c in reversed(counts[:-1] if counts and counts[-1] == 0 else counts):
        if not c:
            break
        current += 1
    best = max(days, key=lambda d: d[1]) if days else (dt.date.today(), 0)
    return {"total": sum(counts), "active": sum(1 for c in counts if c), "longest": longest,
            "current": current, "best": best, "days": len(days)}


def draw(days: list[tuple[dt.date, int]], theme: str, today: dt.date) -> Doc:
    P = THEMES[theme]
    s = stats(days)
    W, H = 1200, 456
    doc = Doc(W, H, f"{s['total']} contributions in the last 12 months across {s['active']} active days; "
                    f"longest streak {s['longest']} days. Updated {today:%d %B %Y}.")
    instrument(doc, P, 0, 0, W, H)
    PX, PY, PW, PH = 64, 70, 800, 288
    graticule(doc, P, PX, PY, PW, PH, cols=10, rows=4)

    sy = 51
    doc.add(f'<rect x="{PX}" y="{sy - 16}" width="22" height="21" rx="4" fill="{P["ch4"]}"/>')
    doc.text("4", PX + 11, sy, "monob", 13, P["bg"], "middle")
    doc.text("contributions per week, last 12 months", PX + 32, sy, "mono", 15, P["fg"])
    doc.text(f"updated {today:%d %b %Y}", PX + PW, sy, "mono", 15, P["sub"], "end")

    n = max(len(days), 1)
    step = PW / n
    xs = [PX + (i + 0.5) * step for i in range(n)]
    weeks = [days[i:i + 7] for i in range(0, len(days), 7)]
    totals = [sum(c for _, c in w) for w in weeks]
    peak = max(totals + [1])
    base = PY + PH - 14
    span = PH - 40
    # weekly totals as a stepped trace, like a sampled signal held for one week
    pts, x = [], float(PX)
    for w, total in zip(weeks, totals):
        y = base - span * total / peak
        pts += [(x, y), (x + step * len(w), y)]
        x += step * len(w)
    trace = polyline(pts) if pts else f"M{PX} {base}H{PX + PW}"
    doc.add(f'<path d="{trace}L{PX + PW} {base}L{PX} {base}z" fill="{P["ch4"]}" opacity=".1"/>')
    common = 'fill="none" stroke-linejoin="round" stroke-linecap="round"'
    if P["glow"]:
        doc.defs.append('<filter id="bloom" x="-5%" y="-30%" width="110%" height="160%">'
                        '<feGaussianBlur stdDeviation="3"/></filter>')
        doc.add(f'<path d="{trace}" {common} stroke="{P["ch4"]}" stroke-width="5" opacity=".5" filter="url(#bloom)"/>')
    doc.add(f'<path d="{trace}" {common} stroke="{P["ch4"]}" stroke-width="2.4"/>')
    top_week = max(range(len(totals)), key=totals.__getitem__) if totals else 0
    if totals and totals[top_week]:
        tx = PX + step * 7 * (top_week + 0.5)
        doc.text(f"{totals[top_week]} in one week", tx, base - span - 10, "mono", 13, P["sub"],
                 "end" if tx > PX + PW * .75 else "start" if tx < PX + PW * .25 else "middle")
    marker(doc, P, PX, base, "4", P["ch4"])
    if not s["total"]:
        doc.text("No public contributions in this window yet", PX + PW / 2, PY + PH / 2 - 12, "body", 20,
                 P["sub"], "middle")

    # month ticks along the time axis
    for i, (day, _) in enumerate(days):
        if day.day == 1 and 24 < xs[i] - PX < PW - 24:
            doc.add(f'<path d="M{xs[i]:.1f} {PY + PH}v8" stroke="{P["grid2"]}"/>')
            doc.text(day.strftime("%b"), xs[i], PY + PH + 30, "mono", 13, P["sub"], "middle")

    MX = PX + PW + 34
    MW = W - 30 - MX
    best_day, best_count = s["best"]
    rows = [
        ("Total", f"{s['total']:,}", "contributions"),
        ("Active days", f"{s['active']}", f"out of {s['days']}"),
        ("Longest streak", f"{s['longest']} d", f"current: {s['current']} d"),
        ("Busiest day", f"{best_count}", f"{best_day:%d %b %Y}" if best_count else "none yet"),
    ]
    rh = PH / len(rows)
    for i, (label, value, note) in enumerate(rows):
        y0 = PY + i * rh
        if i:
            doc.add(f'<path d="M{MX} {y0:.1f}H{MX + MW}" stroke="{P["grid"]}"/>')
        doc.text(label, MX, y0 + 24, "strong", 16, P["fg"])
        vw = doc.text(value, MX, y0 + 56, "display", 28, P["fg"])
        if measure(note, "body", 15) < MW - vw - 12:
            doc.text(note, MX + MW, y0 + 56, "body", 15, P["sub"], "end")

    doc.text("Each step on the trace is one week of public contributions.", PX, H - 34, "body", 16, P["sub"])
    doc.text(f"github.com/{LOGIN}", W - 30, H - 34, "body", 16, P["sub"], "end")
    return doc


def main() -> None:
    token = os.environ.get("GITHUB_TOKEN")
    days = from_graphql(token) if token else from_public_page()
    today = dt.date.today()
    days = [d for d in days if d[0] <= today][-365:]
    os.makedirs(OUT, exist_ok=True)
    for theme in THEMES:
        draw(days, theme, today).save(os.path.join(OUT, f"activity-{theme}.svg"))
    print(f"{len(days)} days, {stats(days)['total']} contributions -> {OUT}")


if __name__ == "__main__":
    main()
