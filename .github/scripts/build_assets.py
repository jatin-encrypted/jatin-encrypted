"""Build every static SVG in assets/ (dark and light) and write README.md.

    pip install fonttools uharfbuzz
    python .github/scripts/build_assets.py

Edit the content below, not README.md: the README is generated from it.
The daily activity card is drawn separately by activity.py.
"""
from __future__ import annotations

import math
import os
import random

from scope import (THEMES, Doc, fit, graticule, instrument, marker, measure,
                   polyline, wrap)

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
ASSETS = os.path.join(ROOT, "assets")

LOGIN = "jatin-encrypted"
NAME = "Jatin Kukreja"
PORTFOLIO = "https://my-portfolio-eta-pink-5e8of4cg78.vercel.app"
LINKS = [  # soft keys under the hero
    ("portfolio", "Portfolio", PORTFOLIO),
    ("email", "Email", "mailto:jkukreja407@gmail.com"),
    ("linkedin", "LinkedIn", "https://www.linkedin.com/in/jatin-kukreja-833883m/"),
    ("x", "X", "https://x.com/Jatink_8"),
]
THESIS_1 = "I build AI agents, Web3 and secure systems where"
THESIS_2 = "the model proposes and deterministic rules decide."

FEATURED = {
    "key": "mandex", "name": "MandeX", "color": "ch1",
    "url": f"https://github.com/{LOGIN}/MandeX",
    "context": "Building now, for the Razorpay AI Buildathon",
    "blurb": "Makes a merchant buyable by an AI agent: signed spending limits, a policy gate, "
             "and a Razorpay checkout that never fires on a blocked purchase.",
    "metric": ("53/53", "backend tests passing"),
    "lanes": [
        ("in budget", [("search_catalog", None), ("build_cart", None), ("check_policy", "ok"),
                       ("checkout", None), ("verified", "ok")], None),
        ("over budget", [("search_catalog", None), ("build_cart", None), ("BLOCK", "stop")],
         "Razorpay is never called"),
    ],
    "stack": ["Python", "FastAPI", "React 19", "MCP", "HMAC-SHA256", "Razorpay", "Gemini"],
}

PROJECTS = [
    {"key": "privascore", "name": "PrivaScore", "color": "ch2",
     "url": f"https://github.com/{LOGIN}/PrivaScore",
     "live": "https://privascore-production.up.railway.app/",
     "context": "LNMIIT mini project, live on Railway",
     "blurb": "Reads a privacy policy and reports on 16 practices. Every finding quotes "
              "the policy, and every quote is checked word for word.",
     "metric": ("0.87", "state accuracy, 15 policies"),
     "lane": [("sentences", None), ("LLM extract", None), ("quote check", "ok"), ("2 scores", None)],
     "stack": ["Python", "BERT", "Gemini", "FastAPI", "React"]},
    {"key": "nightshift", "name": "Nightshift", "color": "ch3",
     "url": f"https://github.com/{LOGIN}/nightshift",
     "context": "Nebius × NVIDIA AI Hackathon, team build",
     "blurb": "Hunts bugs in Python libraries overnight, and reports one only after it "
              "replays in three fresh processes and survives a refutation agent.",
     "metric": ("3×", "replays per finding"),
     "lane": [("contracts", None), ("Hypothesis", None), ("replay ×3", "ok"), ("refute", None),
              ("report", "ok")],
     "stack": ["Python", "Hypothesis", "Nemotron", "Docker"]},
    {"key": "spin2x", "name": "Spin2X", "color": "ch4",
     "url": f"https://github.com/{LOGIN}/Spin2x-Dapp",
     "live": "https://spin2x-dapp.vercel.app/",
     "context": "Monad testnet, on the web and Android",
     "blurb": "A spin-the-wheel game on Monad. Stake, spin and payout settle in a single "
              "transaction, with the result drawn on chain.",
     "metric": ("1 tx", "per spin, payout included"),
     "lane": [("connect", None), ("stake", None), ("spin", None), ("keccak256", None), ("payout", "ok")],
     "stack": ["Solidity", "React Native", "ethers.js", "Hardhat"]},
    {"key": "lowkey", "name": "LowKey Secure", "color": "math",
     "url": f"https://github.com/{LOGIN}/LowKey-secure",
     "live": "https://lowkey-secure-noe9.onrender.com/",
     "context": "Privacy-first access for campus events",
     "blurb": "Students prove they're eligible for an event, and organisers see only "
              "the fields each student agreed to share.",
     "metric": ("40+", "sensitive-data patterns"),
     "lane": [("request", None), ("risk check", None), ("approve", None), ("consent", "ok"),
              ("hashed id", None)],
     "stack": ["FastAPI", "React 19", "JWT", "RSA-256", "SQLite"]},
]

COLUMNS = [FEATURED] + PROJECTS  # column order in the stack chart
STACK = [  # (tools, projects that use them)
    ("Python", {"mandex", "privascore", "nightshift"}),
    ("TypeScript, Vite", {"mandex", "privascore"}),
    ("JavaScript", {"spin2x", "lowkey"}),
    ("Solidity, Hardhat, ethers.js", {"spin2x"}),
    ("FastAPI, React, Tailwind", {"mandex", "privascore", "lowkey"}),
    ("React Native", {"spin2x"}),
    ("SQLite", {"mandex", "lowkey"}),
    ("Gemini API", {"mandex", "privascore"}),
    ("PyTorch, Transformers, scikit-learn", {"privascore"}),
    ("Groq", {"privascore", "lowkey"}),
    ("Hypothesis", {"nightshift"}),
    ("JWT, RBAC, RSA-256", {"lowkey"}),
    ("HMAC-SHA256, Firebase Auth", {"mandex"}),
    ("Docker", {"privascore", "nightshift", "spin2x"}),
]
ELSEWHERE = "Outside these five: Move on Aptos, Streamlit, Vertex AI, PostgreSQL, SQLAlchemy, Foundry."
TOOL_COUNT = sum(len(tools.split(", ")) for tools, _ in STACK)

MORE = [
    ("Artisan GenAI", "https://github.com/jatin-encrypted/Artisan-GenAI",
     "a Gemini and Vertex AI studio for artisans"),
    ("Counter dApp", "https://github.com/jatin-encrypted/Counter_Dapp", "Move on Aptos"),
    ("My NFT", "https://github.com/jatin-encrypted/My-NFT", "Move on Aptos"),
    ("My-Portfolio", "https://github.com/jatin-encrypted/My-Portfolio", "the site behind the portfolio link"),
]


# ------------------------------------------------------------------ hero

def comparator_signals(n: int = 416, seed: int = 11):
    """CH1: a noisy analog 'model' signal. CH2: a Schmitt-trigger decision on it."""
    rnd = random.Random(seed)
    raw = []
    for i in range(n):
        t = i / (n - 1)
        v = (0.60 * math.sin(2 * math.pi * t * 4.1 + 0.9)
             + 0.30 * math.sin(2 * math.pi * t * 10.3 + 2.1)
             + 0.10 * math.sin(2 * math.pi * t * 27.0 + 0.4))
        raw.append(v + rnd.gauss(0, 0.07))
    ch1 = [raw[0]] + [(raw[i - 1] + 2 * raw[i] + raw[i + 1]) / 4 for i in range(1, n - 1)] + [raw[-1]]
    hi, lo, state, ch2 = 0.32, 0.12, 0, []
    for v in ch1:
        if state == 0 and v > hi:
            state = 1
        elif state == 1 and v < lo:
            state = 0
        ch2.append(state)
    return ch1, ch2, hi


def hero(theme: str) -> Doc:
    P = THEMES[theme]
    W, H = 1200, 640
    doc = Doc(W, H, f"{NAME}. {THESIS_1} {THESIS_2} Drawn as an oscilloscope: a noisy model "
                    "signal crosses a trigger level and a clean rules signal decides.")
    instrument(doc, P, 0, 0, W, H)

    PX, PY, PW, PH = 64, 70, 800, 496          # graticule: 10 x 8 divisions of 80 x 62
    graticule(doc, P, PX, PY, PW, PH)

    # status bar
    sy = 51
    x = PX
    for num, label, ch in (("1", "model", "ch1"), ("2", "rules", "ch2")):
        doc.add(f'<rect x="{x}" y="{sy - 16}" width="22" height="21" rx="4" fill="{P[ch]}"/>')
        doc.text(num, x + 11, sy, "monob", 13, P["bg"], "middle")
        x += 32 + doc.text(label, x + 32, sy, "mono", 15, P["fg"]) + 28
    right = PX + PW
    doc.add(f'<circle cx="{right - measure("Trig’d", "mono", 15) - 14}" cy="{sy - 5}" r="5" fill="{P["ch4"]}"/>')
    doc.text("Trig’d", right, sy, "mono", 15, P["fg"], "end")
    doc.text("T ↑ +0.42 V", right - measure("Trig’d", "mono", 15) - 40, sy, "mono", 15, P["sub"], "end")

    # name and thesis
    size = fit(NAME, "display", 84, PW - 40)
    doc.text(NAME, PX + 24, PY + 96, "display", size, P["fg"], tracking=-0.01)
    doc.text(THESIS_1, PX + 26, PY + 146, "body", 26, P["fg"])
    doc.text(THESIS_2, PX + 26, PY + 180, "body", 26, P["fg"])

    # traces
    ch1, ch2, hi = comparator_signals()
    n = len(ch1)
    c1, a1 = PY + 5 * 62 + 14, 76          # CH1 ground and volts-to-pixels
    c2, a2 = PY + PH - 22, 40              # CH2 low level and swing
    xs = [PX + PW * i / (n - 1) for i in range(n)]
    p1 = polyline((xs[i], c1 - a1 * ch1[i]) for i in range(n))
    pts2 = []
    for i in range(n):
        y = c2 - a2 * ch2[i]
        if i and ch2[i] != ch2[i - 1]:
            pts2.append((xs[i], c2 - a2 * ch2[i - 1]))
        pts2.append((xs[i], y))
    p2 = polyline(pts2)
    trig_y = c1 - a1 * hi

    doc.defs.append(f'<path id="tr1" d="{p1}"/><path id="tr2" d="{p2}"/>')
    doc.defs.append(f'<clipPath id="sweep"><rect class="wipe" x="{PX}" y="{PY}" width="{PW}" height="{PH}"/></clipPath>')
    if P["glow"]:
        doc.defs.append('<filter id="bloom" x="-5%" y="-30%" width="110%" height="160%">'
                        '<feGaussianBlur stdDeviation="3.2"/></filter>')

    doc.add(f'<path d="M{PX} {trig_y:.1f}H{PX + PW}" stroke="{P["ch1"]}" stroke-opacity=".6" '
            f'stroke-width="1.4" stroke-dasharray="7 6"/>')
    common = 'fill="none" stroke-linejoin="round" stroke-linecap="round"'
    # persistence: the previous sweep, dimmed
    doc.add(f'<use href="#tr1" {common} stroke="{P["ch1"]}" stroke-width="2" opacity=".28"/>',
            f'<use href="#tr2" {common} stroke="{P["ch2"]}" stroke-width="2" opacity=".28"/>')
    live = []
    if P["glow"]:
        live += [f'<use href="#tr1" {common} stroke="{P["ch1"]}" stroke-width="5" opacity=".55" filter="url(#bloom)"/>',
                 f'<use href="#tr2" {common} stroke="{P["ch2"]}" stroke-width="5" opacity=".55" filter="url(#bloom)"/>']
    live += [f'<use href="#tr1" {common} stroke="{P["ch1"]}" stroke-width="2.4"/>',
             f'<use href="#tr2" {common} stroke="{P["ch2"]}" stroke-width="2.4"/>']
    doc.add('<g clip-path="url(#sweep)">' + "".join(live) + "</g>")

    marker(doc, P, PX, c1, "1", P["ch1"])
    marker(doc, P, PX, c2, "2", P["ch2"])
    marker(doc, P, PX + PW, trig_y, "T", P["ch1"], side="right")

    # one sweep per 6.5 s, linear like a real timebase; reduced motion shows the full trace
    doc.css.append(
        "@media (prefers-reduced-motion:no-preference){"
        ".wipe{transform-box:view-box;transform-origin:%dpx 0;animation:wipe 6.5s linear infinite}}"
        "@keyframes wipe{0%%{transform:scaleX(0)}58%%{transform:scaleX(1)}100%%{transform:scaleX(1)}}" % PX)

    # measurement column
    MX, MW = PX + PW + 34, W - 16 - 14 - (PX + PW + 34)
    rows = [
        ("PrivaScore", "ch2", "0.87", "state accuracy"),
        ("MandeX", "ch1", "53/53", "tests passing"),
        ("Nightshift", "ch3", "3×", "replays per finding"),
        ("Spin2X", "ch4", "1 tx", "per spin"),
    ]
    rh = PH / len(rows)
    for i, (proj, ch, value, label) in enumerate(rows):
        y0 = PY + i * rh
        if i:
            doc.add(f'<path d="M{MX} {y0:.1f}H{MX + MW}" stroke="{P["grid"]}"/>')
        doc.add(f'<rect x="{MX}" y="{y0 + 22:.1f}" width="12" height="12" rx="2" fill="{P[ch]}"/>')
        doc.text(proj, MX + 22, y0 + 33, "strong", 18, P["fg"])
        doc.text(value, MX, y0 + 82, "display", 38, P["fg"])
        doc.text(label, MX, y0 + 108, "body", 17, P["sub"])

    # bottom bar
    by = H - 36
    doc.text("Electronics and Communication Engineering, LNMIIT Jaipur", PX, by, "body", 17, P["sub"])
    doc.text("Open to internships, full-time roles and collaborations", W - 16 - 14, by, "body", 17,
             P["fg"], "end")
    return doc


# ------------------------------------------------------------------ small parts

def softkey(label: str, theme: str) -> Doc:
    P = THEMES[theme]
    W, H = 200, 56
    doc = Doc(W, H, label)
    doc.add(f'<rect x=".75" y=".75" width="{W - 1.5}" height="{H - 1.5}" rx="11" fill="{P["bezel"]}" '
            f'stroke="{P["grid2"]}" stroke-width="1.5"/>',
            f'<circle cx="26" cy="{H / 2}" r="5" fill="{P["ch4"]}"/>')
    doc.text(label, (W + 30) / 2, H / 2 + 7, "strong", 20, P["fg"], "middle")
    return doc


def header(title: str, readout: str, theme: str) -> Doc:
    P = THEMES[theme]
    W, H = 1200, 64
    doc = Doc(W, H, title)
    tw = doc.text(title, 0, 42, "title", 30, P["fg"])
    rw = measure(readout, "mono", 15)
    doc.add(f'<path d="M{tw + 22:.1f} 32H{W - rw - 22:.1f}" stroke="{P["grid2"]}" stroke-width="1.5" '
            f'stroke-dasharray="0 6" stroke-linecap="round"/>')
    doc.text(readout, W, 38, "mono", 15, P["sub"], "end")
    return doc


def lane(doc: Doc, P: dict, x: float, y: float, width: float, packets, color: str,
         size: float = 14, tail: str | None = None) -> None:
    """A logic-analyser decode lane: hexagonal packets on an idle line."""
    h, s, pad, gap = 30, 8, 8, 10
    widths = [measure(lbl, "mono", size) + 2 * (pad + s) for lbl, _ in packets]
    while sum(widths) + gap * (len(packets) - 1) > width and size > 10:
        size -= 0.5
        widths = [measure(lbl, "mono", size) + 2 * (pad + s) for lbl, _ in packets]
    spare = width - sum(widths) - gap * (len(packets) - 1)
    if tail is None and len(packets) > 1:
        gap += spare / (len(packets) - 1)
    doc.add(f'<path d="M{x} {y}H{x + width}" stroke="{P["grid2"]}" stroke-width="1.5"/>')
    cx = x
    for (lbl, tone), w in zip(packets, widths):
        c = {"ok": P["ch4"], "stop": P["math"]}.get(tone, color)
        d = (f"M{cx:.1f} {y}l{s} {-h / 2}h{w - 2 * s:.1f}l{s} {h / 2}"
             f"l{-s} {h / 2}h{-(w - 2 * s):.1f}z")
        doc.add(f'<path d="{d}" fill="{c}" fill-opacity=".14" stroke="{c}" stroke-width="1.5"/>')
        doc.text(lbl, cx + w / 2, y + size * 0.36, "mono", size, P["fg"], "middle")
        cx += w + gap
    if tail:
        doc.text(tail, cx + 4, y + 5.5, "body", 16, P["sub"])


def chips(doc: Doc, P: dict, x: float, y: float, items, size: float = 13.5) -> None:
    for item in items:
        w = measure(item, "mono", size) + 20
        doc.add(f'<rect x="{x:.1f}" y="{y}" width="{w:.1f}" height="28" rx="5" fill="none" '
                f'stroke="{P["grid2"]}" stroke-width="1.2"/>')
        doc.text(item, x + 10, y + 19, "mono", size, P["sub"])
        x += w + 8


def card_frame(doc: Doc, P: dict, proj: dict, W: float, H: float, title_size: float) -> None:
    doc.add(f'<rect x=".75" y=".75" width="{W - 1.5}" height="{H - 1.5}" rx="16" fill="{P["bg"]}" '
            f'stroke="{P["grid2"]}" stroke-width="1.5"/>')
    doc.add(f'<rect x="28" y="{44 - title_size * .62:.1f}" width="14" height="14" rx="2.5" fill="{P[proj["color"]]}"/>')
    doc.text(proj["name"], 52, 44, "title", title_size, P["fg"])
    value, label = proj["metric"]
    doc.text(value, W - 28, 50, "display", 34, P["fg"], "end")
    lw = doc.text(label, W - 28, 74, "body", 16, P["sub"], "end")
    room = W - 56 - lw - 24
    doc.text(proj["context"], 28, 74, "body", fit(proj["context"], "body", 17, room, 14), P["sub"])


def featured_card(theme: str) -> Doc:
    P, proj = THEMES[theme], FEATURED
    W, H = 1200, 372
    doc = Doc(W, H, f"{proj['name']}: {proj['blurb']}")
    card_frame(doc, P, proj, W, H, 30)
    lines = wrap(proj["blurb"], "body", 21, 860)
    for i, line in enumerate(lines):
        doc.text(line, 28, 118 + i * 30, "body", 21, P["fg"])
    top = 118 + len(lines) * 30 + 28
    for i, (label, packets, tail) in enumerate(proj["lanes"]):
        y = top + i * 50
        doc.text(label, 28, y + 6, "body", 17, P["sub"])
        lane(doc, P, 160, y, W - 160 - 28 if tail is None else 560, packets, P[proj["color"]], 14.5, tail)
    chips(doc, P, 28, H - 58, proj["stack"])
    doc.text("The LLM proposes. Deterministic rules authorize. Razorpay executes.", W - 28, H - 38,
             "body", 16, P["sub"], "end")
    return doc


def project_card(proj: dict, theme: str) -> Doc:
    P = THEMES[theme]
    W, H = 600, 364
    doc = Doc(W, H, f"{proj['name']}: {proj['blurb']}")
    card_frame(doc, P, proj, W, H, 26)
    for i, line in enumerate(wrap(proj["blurb"], "body", 19, W - 56)[:3]):
        doc.text(line, 28, 116 + i * 27, "body", 19, P["fg"])
    lane(doc, P, 28, 238, W - 56, proj["lane"], P[proj["color"]], 13.5)
    chips(doc, P, 28, H - 62, proj["stack"], 13)
    return doc


def stack_chart(theme: str) -> Doc:
    P = THEMES[theme]
    W = 1200
    LX, top, rh = 46, 108, 31
    H = top + rh * len(STACK) + 92
    doc = Doc(W, H, "Where each tool is used, drawn as logic-analyser channels: "
              + "; ".join(f"{tools}: {', '.join(c['name'] for c in COLUMNS if c['key'] in used)}"
                          for tools, used in STACK))
    instrument(doc, P, 0, 0, W, H)
    CX, CW = 384, (W - 46 - 384) / len(COLUMNS)
    # column headings and time-division lines
    for j, proj in enumerate(COLUMNS):
        x0 = CX + j * CW
        doc.add(f'<rect x="{x0 + 14:.1f}" y="58" width="12" height="12" rx="2" fill="{P[proj["color"]]}"/>')
        doc.text(proj["name"], x0 + 34, 70, "strong", 17, P["fg"])
        doc.add(f'<path d="M{x0:.1f} 88V{top + rh * len(STACK) - 6}" stroke="{P["grid"]}" '
                f'stroke-dasharray="0 5" stroke-linecap="round" stroke-width="1.6"/>')
    doc.add(f'<path d="M{CX + CW * len(COLUMNS):.1f} 88V{top + rh * len(STACK) - 6}" stroke="{P["grid"]}" '
            f'stroke-dasharray="0 5" stroke-linecap="round" stroke-width="1.6"/>')
    for i, (tools, used) in enumerate(STACK):
        base = top + i * rh + 12
        doc.text(tools, LX, base, "body", 17, P["fg"])
        d, x = [f"M{CX} {base}"], CX
        for j, proj in enumerate(COLUMNS):
            x0 = CX + j * CW
            if proj["key"] in used:
                d.append(f"H{x0 + 16:.1f}V{base - 15}H{x0 + CW - 16:.1f}V{base}")
        d.append(f"H{CX + CW * len(COLUMNS):.1f}")
        doc.add(f'<path d="{"".join(d)}" fill="none" stroke="{P["grid2"]}" stroke-width="1.6"/>')
        for j, proj in enumerate(COLUMNS):
            if proj["key"] in used:
                x0 = CX + j * CW
                doc.add(f'<path d="M{x0 + 16:.1f} {base}V{base - 15}H{x0 + CW - 16:.1f}V{base}" fill="{P[proj["color"]]}" '
                        f'fill-opacity=".16" stroke="{P[proj["color"]]}" stroke-width="2" stroke-linejoin="round"/>')
    doc.text(ELSEWHERE, LX, H - 44, "body", 17, P["sub"])
    return doc


# ------------------------------------------------------------------ README

def picture(name: str, alt: str, width: str | None = None, height: str | None = None) -> str:
    size = f' width="{width}"' if width else f' height="{height}"'
    return (f'<picture><source media="(prefers-color-scheme: dark)" srcset="assets/{name}-dark.svg">'
            f'<source media="(prefers-color-scheme: light)" srcset="assets/{name}-light.svg">'
            f'<img src="assets/{name}-dark.svg" alt="{alt}"{size}></picture>')


def readme() -> str:
    raw = f"https://raw.githubusercontent.com/{LOGIN}/{LOGIN}/output"
    keys = "\n".join(f'  <a href="{url}">{picture("key-" + key, label, height="40")}</a>'
                     for key, label, url in LINKS)
    cards = "\n".join(
        f'  <a href="{p["url"]}">{picture("card-" + p["key"], p["name"] + ": " + p["blurb"], width="49%")}</a>'
        for p in PROJECTS)
    live = ", ".join(f'<a href="{p["live"]}">{p["name"]}</a>' for p in PROJECTS if p.get("live"))
    more = ", ".join(f'<a href="{url}">{name}</a> ({note})' for name, url, note in MORE)
    return f"""<!-- Generated by .github/scripts/build_assets.py. Edit the content there, then run it again. -->

<a href="{PORTFOLIO}">{picture("hero", f"{NAME}. {THESIS_1} {THESIS_2}", width="100%")}</a>

<p align="center">
{keys}
</p>

<p align="center">
  The problem I keep coming back to: letting <b>probabilistic LLM reasoning act in the real world</b><br>
  while <b>deterministic rules stay in charge</b>, so every action can be audited.<br>
  <sub>Open to internships, full-time roles and collaborations. Email is the fastest way to reach me.</sub>
</p>

<br>

{picture("h-work", "Selected work", width="100%")}

<p align="center">
  <a href="{FEATURED["url"]}">{picture("card-mandex", FEATURED["name"] + ": " + FEATURED["blurb"], width="100%")}</a>
{cards}
</p>

<p align="center"><sub>Try them live: {live}.<br>Also on GitHub: {more}.</sub></p>

<br>

{picture("h-stack", "Stack", width="100%")}

{picture("stack", "Tools and the projects that use them", width="100%")}

<br>

{picture("h-activity", "Activity", width="100%")}

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="{raw}/activity-dark.svg">
  <source media="(prefers-color-scheme: light)" srcset="{raw}/activity-light.svg">
  <img src="{raw}/activity-dark.svg" alt="Contributions over the last 12 months, redrawn daily" width="100%">
</picture>

<p align="center"><sub>Every graphic here is an SVG drawn by <a href=".github/scripts">.github/scripts</a>. Type: Archivo and Martian Mono (SIL Open Font License).</sub></p>
"""


def main() -> None:
    for theme in THEMES:
        hero(theme).save(f"{ASSETS}/hero-{theme}.svg")
        for key, label, _ in LINKS:
            softkey(label, theme).save(f"{ASSETS}/key-{key}-{theme}.svg")
        header("Selected work", f"{len(COLUMNS)} projects, one idea", theme).save(f"{ASSETS}/h-work-{theme}.svg")
        header("Stack", f"{TOOL_COUNT} tools, and where each one runs", theme).save(f"{ASSETS}/h-stack-{theme}.svg")
        header("Activity", "redrawn daily by GitHub Actions", theme).save(f"{ASSETS}/h-activity-{theme}.svg")
        featured_card(theme).save(f"{ASSETS}/card-mandex-{theme}.svg")
        for proj in PROJECTS:
            project_card(proj, theme).save(f"{ASSETS}/card-{proj['key']}-{theme}.svg")
        stack_chart(theme).save(f"{ASSETS}/stack-{theme}.svg")
    with open(os.path.join(ROOT, "README.md"), "w", encoding="utf-8") as fh:
        fh.write(readme())
    print("assets written to", ASSETS)


if __name__ == "__main__":
    main()
