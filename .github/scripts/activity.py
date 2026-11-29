"""Draw the last year of public contributions as a weekly chart: dist/activity-{dark,light}.svg.

Run daily by .github/workflows/activity.yml. With GITHUB_TOKEN set it reads the
GraphQL contribution calendar; without one it reads the public calendar page
(CALENDAR_HTML=<file> reads a saved copy), which is handy for previewing locally.
"""
from __future__ import annotations

import datetime as dt
import json
import os
import re
import sys
import urllib.request

from scope import THEMES, Doc, polyline

LOGIN = os.environ.get("PROFILE_LOGIN", "jatin-encrypted")
OUT = os.environ.get("OUT_DIR", "dist")
UA = {"User-Agent": "profile-activity-card"}
TNUM = {"tnum": True}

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
    if os.environ.get("CALENDAR_HTML"):
        with open(os.environ["CALENDAR_HTML"], encoding="utf-8") as fh:
            page = fh.read()
    else:
        req = urllib.request.Request(f"https://github.com/users/{LOGIN}/contributions", headers=UA)
        with urllib.request.urlopen(req, timeout=30) as r:
            page = r.read().decode("utf-8")
    dates = {cell: day for day, cell in re.findall(r'data-date="([\d-]+)"[^>]*?id="([^"]+)"', page)}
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
    return {"total": sum(counts), "active": sum(1 for c in counts if c), "longest": longest}


def plural(n: int, word: str) -> str:
    return f"{n:,} {word}{'' if n == 1 else 's'}"


def draw(days: list[tuple[dt.date, int]], theme: str, today: dt.date) -> Doc:
    P = THEMES[theme]
    s = stats(days)
    W, H = 1200, 372
    summary = [  # (text, emphasised)
        (f"In the year to {today.day} {today:%B}: ", False),
        (plural(s["total"], "contribution"), True), (" on ", False),
        (plural(s["active"], "day"), True), (", longest streak ", False),
        (plural(s["longest"], "day"), True), (".", False),
    ]
    doc = Doc(W, H, "".join(t for t, _ in summary) + " Chart of contributions per week.")

    x = 0.0
    for text, strong in summary:
        x += doc.text(text, x, 34, "medium" if strong else "body", 30,
                      P["fg"] if strong else P["muted"], features=TNUM)

    top, base = 96, 300
    weeks = [days[i:i + 7] for i in range(0, len(days), 7)]
    totals = [sum(c for _, c in w) for w in weeks]
    peak = max(totals + [1])
    step = W / max(len(days), 1)

    pts, x = [], 0.0
    for w, total in zip(weeks, totals):
        y = base - (base - top) * total / peak
        pts += [(x, y), (x + step * len(w), y)]
        x += step * len(w)
    trace = polyline(pts) if pts else f"M0 {base}H{W}"
    doc.add(f'<path d="{trace}L{W} {base}L0 {base}z" fill="{P["accent"]}" opacity=".12"/>',
            f'<path d="M0 {base}H{W}" stroke="{P["rule"]}" stroke-width="2"/>',
            f'<path d="{trace}" fill="none" stroke="{P["accent"]}" stroke-width="3" stroke-linejoin="round"/>')

    if any(totals):
        i = totals.index(peak)
        px = step * 7 * i + step * len(weeks[i]) / 2
        label = f"{peak} in the week of {weeks[i][0][0].day} {weeks[i][0][0]:%b}"
        anchor = "start" if px < W * .3 else "end" if px > W * .7 else "middle"
        doc.text(label, px + (14 if anchor == "start" else -14 if anchor == "end" else 0), top - 14,
                 "body", 22, P["muted"], anchor, features=TNUM)

    for i, (day, _) in enumerate(days):
        if day.day == 1:
            mx = step * (i + .5)
            if 30 < mx < W - 30:
                doc.add(f'<path d="M{mx:.1f} {base}v10" stroke="{P["rule"]}" stroke-width="2"/>')
                doc.text(day.strftime("%b"), mx, base + 42, "body", 22, P["muted"], "middle")
    if not s["total"]:
        doc.text("No public contributions in this window yet.", W / 2, (top + base) / 2, "body", 26,
                 P["muted"], "middle")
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
