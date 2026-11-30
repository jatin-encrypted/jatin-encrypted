"""Build every SVG in assets/ (dark and light) and write README.md.

    pip install fonttools uharfbuzz
    python .github/scripts/build_assets.py

Edit the content below, not README.md: the README is generated from it.
The activity chart is drawn separately, every day, by activity.py.

One visual rule runs through every drawing: grey, wavering lines are what a
model proposes; straight lines in the accent colour are where a deterministic
rule decides. Each project card draws its own real mechanism that way.
"""
from __future__ import annotations

import os
import random

from scope import THEMES, Doc, wrap

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
ASSETS = os.path.join(ROOT, "assets")

LOGIN = "jatin-encrypted"
REPO = f"https://github.com/{LOGIN}"
NAME = "Jatin Kukreja"
THESIS = ("I build AI agents, Web3 and secure systems where the model proposes "
          "and deterministic rules decide.")
PORTFOLIO = "https://my-portfolio-eta-pink-5e8of4cg78.vercel.app"
LINKS = [
    ("portfolio", "Portfolio", PORTFOLIO),
    ("email", "Email", "mailto:jkukreja407@gmail.com"),
    ("linkedin", "LinkedIn", "https://www.linkedin.com/in/jatin-kukreja-833883m/"),
    ("x", "X", "https://x.com/Jatink_8"),
]
ABOUT = ("Electronics and Communication Engineering at LNMIIT Jaipur. Open to internships, "
         "full-time roles and collaborations.")

PROJECTS = {
    "mandex": ("MandeX", f"{REPO}/MandeX",
               "Lets an AI agent shop for you without spending a rupee more than you allowed. "
               "Every purchase passes two deterministic checks before Razorpay is called.",
               "Python, FastAPI, MCP, React. Razorpay AI Buildathon, in progress."),
    "privascore": ("PrivaScore", f"{REPO}/PrivaScore",
                   "Reads a privacy policy and reports on 16 practices. Each finding cites a quote "
                   "that is checked word for word against the policy.",
                   "Python, BERT, Gemini, FastAPI, React. Live on Railway."),
    "nightshift": ("Nightshift", f"{REPO}/nightshift",
                   "Hunts bugs in Python libraries overnight, and reports one only after it replays "
                   "three times and survives an agent trying to refute it.",
                   "Python, Hypothesis. Nebius × NVIDIA AI Hackathon, team build."),
    "spin2x": ("Spin2X", f"{REPO}/Spin2x-Dapp",
               "A spin-the-wheel game on Monad. The contract draws the result on chain and pays "
               "out in the same transaction.",
               "Solidity, React Native, ethers.js. On the web and Android."),
    "lowkey": ("LowKey Secure", f"{REPO}/LowKey-secure",
               "Event access for campus clubs. Students consent field by field, and organisers "
               "see only what was shared.",
               "FastAPI, React, JWT, RSA-256 signed credentials."),
    "portfolio": ("My-Portfolio", f"{REPO}/My-Portfolio",
                  "The long version of everything here: a case file for each project, with its "
                  "pipeline drawn out.",
                  "Next.js and TypeScript, on Vercel."),
}
ROWS = [["mandex"], ["privascore", "nightshift"], ["spin2x", "lowkey"], ["portfolio"]]


# ------------------------------------------------------------------ drawing helpers

def wavy(x0: float, x1: float, y: float, rnd: random.Random, amp: float = 9) -> str:
    """A wavering horizontal stroke: something a model proposed."""
    n = max(2, int((x1 - x0) // 60))
    step = (x1 - x0) / n
    d = f"M{x0:.1f} {y:.1f}"
    for i in range(n):
        a = rnd.uniform(-amp, amp) if i < n - 1 else 0
        d += f"C{x0 + step * (i + .35):.1f} {y + rnd.uniform(-amp, amp):.1f} " \
             f"{x0 + step * (i + .7):.1f} {y + a:.1f} {x0 + step * (i + 1):.1f} {y + (a if i < n - 1 else 0):.1f}"
    return d


def stroke(d: str, color: str, width: float = 2.5, extra: str = "") -> str:
    return f'<path d="{d}" fill="none" stroke="{color}" stroke-width="{width}" stroke-linecap="round" ' \
           f'stroke-linejoin="round"{extra}/>'


def dot(x: float, y: float, r: float, color: str) -> str:
    return f'<circle cx="{x:.1f}" cy="{y:.1f}" r="{r}" fill="{color}"/>'


def card(doc: Doc, P: dict, key: str, text_width: float, title_size: float = 32) -> float:
    """Card surface, title and summary. Returns the y below the summary."""
    name, _, summary, footer = PROJECTS[key]
    doc.add(f'<rect x=".75" y=".75" width="{doc.w - 1.5}" height="{doc.h - 1.5}" rx="12" '
            f'fill="{P["surface"]}" stroke="{P["rule"]}" stroke-width="1.5"/>')
    doc.text(name, 32, 62, "medium", title_size, P["fg"], tracking=-0.02)
    y = 100
    for line in wrap(summary, "body", 19, text_width):
        doc.text(line, 32, y, "body", 19, P["muted"])
        y += 27
    doc.text(footer, 32, doc.h - 30, "body", 16, P["muted"])
    return y


# ------------------------------------------------------------------ hero and links

def hero(theme: str) -> Doc:
    P = THEMES[theme]
    doc = Doc(1200, 360, f"{NAME}. {THESIS} Drawn as wavering grey proposals meeting a rule; "
                         "only the ones it accepts continue, as straight lime lines.")
    doc.text(NAME, -4, 92, "display", 84, P["fg"], tracking=-0.04)
    for i, line in enumerate(wrap(THESIS, "body", 28, 560)):
        doc.text(line, 0, 150 + i * 38, "body", 28, P["muted"])

    rnd = random.Random(5)
    gate, end = 990, (1176, 186)
    ys = [70, 102, 134, 166, 198, 230, 262, 294]
    passed = {2, 5}
    doc.text("the model proposes", 722, 40, "body", 18, P["muted"])
    for i, y in enumerate(ys):
        doc.add(dot(728, y, 3.5, P["muted"]), stroke(wavy(728, gate, y, rnd), P["muted"], 2, ' opacity=".7"'))
        if i in passed:
            doc.add(stroke(f"M{gate} {y}C{gate + 90} {y} {end[0] - 90} {end[1]} {end[0]} {end[1]}", P["accent"], 3))
        else:
            doc.add(dot(gate - 8, y, 3.5, P["muted"]))
    doc.add(stroke(f"M{gate} 56V308", P["accent"], 4), dot(*end, 8, P["accent"]))
    doc.text("rules decide", gate, 340, "medium", 18, P["accent"], "middle")
    return doc


def key(label: str, theme: str) -> Doc:
    P = THEMES[theme]
    doc = Doc(200, 52, label)
    doc.add(f'<rect x=".75" y=".75" width="198.5" height="50.5" rx="12" fill="{P["surface"]}" '
            f'stroke="{P["rule"]}" stroke-width="1.5"/>')
    doc.text(label, 100, 33, "medium", 19, P["fg"], "middle")
    return doc


# ------------------------------------------------------------------ project cards

def mandex(theme: str) -> Doc:
    P = THEMES[theme]
    doc = Doc(1200, 380, f"MandeX. {PROJECTS['mandex'][2]} A request under the ₹6,000 mandate passes "
                         "both checks and is paid; the ₹8,999 one stops at the mandate and never reaches Razorpay.")
    card(doc, P, "mandex", 400, 34)
    rnd = random.Random(2)
    x0, g1, g2, pay = 540, 760, 975, 1110
    for x, t, anchor in ((x0, "agent proposes", "start"), (g1, "mandate", "middle"),
                         (g2, "policy", "middle"), (pay, "Razorpay", "middle")):
        doc.text(t, x, 70, "body", 17, P["muted"], anchor)
    doc.add(stroke(f"M{g1} 96V300", P["accent"], 3), stroke(f"M{g2} 96V300", P["accent"], 3))
    # in budget: proposed, then carried through both rules to payment
    doc.text("Running shoes under ₹6,000", x0, 138, "medium", 17, P["fg"])
    doc.add(dot(x0, 166, 4, P["muted"]), stroke(wavy(x0, g1, 166, rnd, 7), P["muted"], 2),
            stroke(f"M{g1} 166H{pay}", P["accent"], 3), dot(pay, 166, 8, P["accent"]))
    doc.text("paid, signature verified", pay, 200, "body", 16, P["muted"], "middle")
    # over budget: stopped by the mandate
    doc.text("Track spikes at ₹8,999", x0, 238, "medium", 17, P["fg"])
    doc.add(dot(x0, 266, 4, P["muted"]), stroke(wavy(x0, g1, 266, rnd, 7), P["muted"], 2),
            dot(g1, 266, 6, P["accent"]))
    doc.text("over the limit, stopped", g1 + 16, 272, "medium", 16, P["accent"])
    doc.text("never called", pay, 272, "body", 16, P["muted"], "middle")
    return doc


def privascore(theme: str) -> Doc:
    P = THEMES[theme]
    doc = Doc(590, 430, f"PrivaScore. {PROJECTS['privascore'][2]} Example: a quote from OpenAI's policy, "
                        "found word for word in sentence p036.s1. OpenAI scored 33 for risk and 78 for disclosure.")
    card(doc, P, "privascore", 526)
    quote = "“we may use Content you provide us to improve our Services, for example to train the models”"
    y = 214
    for line in wrap(quote, "body", 19, 510):
        doc.text(line, 32, y, "body", 19, P["fg"])
        y += 27
    doc.add(stroke(f"M34 {y + 4}l6 6l12 -14", P["accent"], 3))
    doc.text("found word for word in OpenAI’s policy", 60, y + 12, "medium", 17, P["accent"])
    doc.text("OpenAI scored 33 for risk and 78 for disclosure.", 32, y + 46, "body", 17, P["muted"])
    return doc


def nightshift(theme: str) -> Doc:
    P = THEMES[theme]
    doc = Doc(590, 430, f"Nightshift. {PROJECTS['nightshift'][2]}")
    card(doc, P, "nightshift", 526)
    rnd = random.Random(9)
    cy, split, join, gate = 290, 150, 360, 420
    doc.text("candidate bug", 32, 228, "body", 16, P["muted"])
    doc.text("3 fresh replays", (split + join) / 2, 228, "body", 16, P["muted"], "middle")
    doc.add(dot(36, cy, 4, P["muted"]), stroke(wavy(36, split - 20, cy, rnd, 7), P["muted"], 2))
    for y in (cy - 34, cy, cy + 34):
        doc.add(stroke(f"M{split - 20} {cy}C{split + 10} {cy} {split + 10} {y} {split + 40} {y}"
                       f"H{join - 40}C{join - 10} {y} {join - 10} {cy} {join + 10} {cy}", P["accent"], 3))
    doc.add(stroke(f"M{join + 10} {cy}H{gate}", P["accent"], 3), stroke(f"M{gate} {cy - 36}v72", P["accent"], 4),
            stroke(f"M{gate} {cy}H530", P["accent"], 3), dot(538, cy, 8, P["accent"]))
    doc.text("refuted?", gate, cy + 58, "body", 16, P["muted"], "middle")
    doc.text("reported", 538, cy - 22, "medium", 16, P["accent"], "middle")
    return doc


def spin2x(theme: str) -> Doc:
    import math
    P = THEMES[theme]
    doc = Doc(590, 430, f"Spin2X. {PROJECTS['spin2x'][2]} The wheel has six segments: 0×, 0×, 1×, 1.2×, 1.5× and 2×.")
    card(doc, P, "spin2x", 526)
    cx, cy, r = 112, 290, 76
    doc.add(f'<circle cx="{cx}" cy="{cy}" r="{r}" fill="none" stroke="{P["rule"]}" stroke-width="2"/>')
    labels = ["2×", "0×", "1.2×", "0×", "1.5×", "1×"]
    for i in range(6):
        a = math.radians(-90 + i * 60)
        doc.add(stroke(f"M{cx} {cy}L{cx + r * math.cos(a):.1f} {cy + r * math.sin(a):.1f}", P["rule"], 2))
        m = math.radians(-60 + i * 60)
        doc.text(labels[i], cx + 50 * math.cos(m), cy + 50 * math.sin(m) + 6, "medium", 15,
                 P["accent"] if i == 0 else P["fg"], "middle")
    # pointer just outside the rim, aimed at the centre of the 2× segment
    doc.add(f'<path d="M{cx} {cy - r - 3}l-9 -16h18z" fill="{P["accent"]}" '
            f'transform="rotate(30 {cx} {cy})"/>', dot(cx, cy, 4, P["muted"]))
    doc.text("keccak256(blockhash, sender)", 226, 268, "medium", 17, P["accent"])
    doc.text("picks the segment, and the payout", 226, 298, "body", 17, P["muted"])
    doc.text("settles in the same transaction.", 226, 324, "body", 17, P["muted"])
    return doc


def lowkey(theme: str) -> Doc:
    P = THEMES[theme]
    doc = Doc(590, 430, f"LowKey Secure. {PROJECTS['lowkey'][2]} Example: of name, branch, year, email and phone, "
                        "the organiser sees only name and branch.")
    card(doc, P, "lowkey", 526)
    fields = ["name", "branch", "year", "email", "phone"]
    shared = {"name", "branch"}
    gate, top, out = 280, 226, 380
    doc.text("student’s record", 32, 202, "body", 16, P["muted"])
    doc.text("consent", gate, 202, "medium", 16, P["accent"], "middle")
    doc.text("organiser sees", out, 202, "body", 16, P["muted"])
    for i, f in enumerate(fields):
        y = top + i * 28
        doc.text(f, 32, y + 6, "medium", 17, P["fg"])
        doc.add(stroke(f"M100 {y}H{gate - 12}", P["muted"], 2, ' opacity=".6"'))
        if f in shared:
            doc.add(stroke(f"M{gate} {y}H{out - 14}", P["accent"], 3))
            doc.text(f, out, y + 6, "medium", 17, P["accent"])
        else:
            doc.add(dot(gate - 12, y, 3.5, P["muted"]))
    doc.add(stroke(f"M{gate} {top - 12}V{top + 4 * 28 + 12}", P["accent"], 4))
    return doc


def portfolio(theme: str) -> Doc:
    P = THEMES[theme]
    doc = Doc(1200, 196, f"My-Portfolio. {PROJECTS['portfolio'][2]}")
    card(doc, P, "portfolio", 900)
    return doc


CARDS = {"mandex": mandex, "privascore": privascore, "nightshift": nightshift,
         "spin2x": spin2x, "lowkey": lowkey, "portfolio": portfolio}


# ------------------------------------------------------------------ README

def picture(name: str, alt: str, size: str) -> str:
    return (f'<picture><source media="(prefers-color-scheme: dark)" srcset="assets/{name}-dark.svg">'
            f'<source media="(prefers-color-scheme: light)" srcset="assets/{name}-light.svg">'
            f'<img src="assets/{name}-dark.svg" alt="{alt}" {size}></picture>')


def readme() -> str:
    raw = f"https://raw.githubusercontent.com/{LOGIN}/{LOGIN}/output"
    keys = "\n".join(f'  <a href="{url}">{picture("key-" + k, label, "height=\"40\"")}</a>'
                     for k, label, url in LINKS)
    rows = []
    for row in ROWS:
        width = "width=\"100%\"" if len(row) == 1 else "width=\"49%\""
        rows.append("\n".join(
            f'  <a href="{PROJECTS[k][1]}">{picture("card-" + k, PROJECTS[k][0] + ". " + PROJECTS[k][2], width)}</a>'
            for k in row))
    cards = "\n".join(rows)
    return f"""<!-- Generated by .github/scripts/build_assets.py. Edit the content there, then run it again. -->

<a href="{PORTFOLIO}">{picture("hero", f"{NAME}. {THESIS}", 'width="100%"')}</a>

<p>
{keys}
</p>

{ABOUT}

<br>

### Pinned work

<p>
{cards}
</p>

<br>

### Activity

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="{raw}/activity-dark.svg">
  <source media="(prefers-color-scheme: light)" srcset="{raw}/activity-light.svg">
  <img src="{raw}/activity-dark.svg" alt="Public contributions per week over the last 12 months, redrawn daily" width="100%">
</picture>
"""


def main() -> None:
    for theme in THEMES:
        hero(theme).save(f"{ASSETS}/hero-{theme}.svg")
        for k, label, _ in LINKS:
            key(label, theme).save(f"{ASSETS}/key-{k}-{theme}.svg")
        for k, draw in CARDS.items():
            draw(theme).save(f"{ASSETS}/card-{k}-{theme}.svg")
    with open(os.path.join(ROOT, "README.md"), "w", encoding="utf-8") as fh:
        fh.write(readme())
    print("assets written to", ASSETS)


if __name__ == "__main__":
    main()
