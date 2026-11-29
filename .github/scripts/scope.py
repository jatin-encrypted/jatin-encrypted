"""Drawing kit shared by build_assets.py and activity.py.

Every string is set as outlined glyphs: each glyph is a <path> in <defs>,
placed with <use>. GitHub serves README SVGs with the header
`Content-Security-Policy: default-src 'none'`, which blocks embedded web
fonts, so real outlines are the only way the type renders the same for every
visitor. The outlines come from the OFL fonts in .github/fonts.
"""
from __future__ import annotations

import functools
import io
import os
from xml.sax.saxutils import escape

import uharfbuzz as hb
from fontTools.pens.svgPathPen import SVGPathPen
from fontTools.ttLib import TTFont
from fontTools.varLib.instancer import instantiateVariableFont

HERE = os.path.dirname(os.path.abspath(__file__))
FONTS = os.path.join(HERE, "..", "fonts")

# key: (file, variable-axis location, glyph-id prefix)
FACES = {
    "display": ("Archivo.ttf", {"wght": 800, "wdth": 125}, "d"),
    "title": ("Archivo.ttf", {"wght": 700, "wdth": 112}, "t"),
    "body": ("Archivo.ttf", {"wght": 420, "wdth": 100}, "b"),
    "strong": ("Archivo.ttf", {"wght": 620, "wdth": 100}, "s"),
    "mono": ("MartianMono.ttf", {"wght": 400, "wdth": 87.5}, "m"),
    "monob": ("MartianMono.ttf", {"wght": 620, "wdth": 87.5}, "n"),
}

# Oscilloscope channel colours: CH1 yellow, CH2 cyan, CH3 magenta, CH4 green,
# plus orange for the math channel. "light" is the instrument's ink-saver mode,
# the inverted palette scopes use when printing a screenshot.
THEMES = {
    "dark": {
        "bezel": "#151F25", "bg": "#0A161C", "panel": "#0F1E25",
        "grid": "#26404B", "grid2": "#2E4B57",
        "fg": "#E4EEF1", "sub": "#9BB1BA", "mute": "#647E89",
        "ch1": "#F2D53C", "ch2": "#3CCFE3", "ch3": "#EE6AC6", "ch4": "#63DB82", "math": "#FF8A4C",
        "glow": True,
    },
    "light": {
        "bezel": "#EEF3F5", "bg": "#FFFFFF", "panel": "#F6F9FA",
        "grid": "#C9D7DD", "grid2": "#B4C6CD",
        "fg": "#0E1E25", "sub": "#3F5966", "mute": "#6F8792",
        "ch1": "#9C7A00", "ch2": "#00798C", "ch3": "#AE1F79", "ch4": "#1B7F37", "math": "#BF4414",
        "glow": False,
    },
}


@functools.lru_cache(maxsize=None)
def _font_bytes(file: str) -> bytes:
    with open(os.path.join(FONTS, file), "rb") as fh:
        return fh.read()


class Face:
    def __init__(self, key: str):
        file, location, self.prefix = FACES[key]
        tt = instantiateVariableFont(TTFont(io.BytesIO(_font_bytes(file))), location)
        out = io.BytesIO()
        tt.save(out)
        self.upem = tt["head"].unitsPerEm
        self.glyphs = tt.getGlyphSet()
        self.order = tt.getGlyphOrder()
        self.font = hb.Font(hb.Face(out.getvalue()))
        self._outlines: dict[int, str] = {}

    def shape(self, text: str, tracking: float = 0.0):
        """Glyphs as [(gid, x, y)] in font units, and the run's advance. Tracking is in em."""
        buf = hb.Buffer()
        buf.add_str(text)
        buf.guess_segment_properties()
        hb.shape(self.font, buf, {})
        track = tracking * self.upem
        run, x = [], 0.0
        for info, pos in zip(buf.glyph_infos, buf.glyph_positions):
            run.append((info.codepoint, x + pos.x_offset, pos.y_offset))
            x += pos.x_advance + track
        return run, (x - track if run else 0.0)

    def outline(self, gid: int) -> str:
        if gid not in self._outlines:
            pen = SVGPathPen(self.glyphs, ntos=lambda v: "%d" % round(v))
            self.glyphs[self.order[gid]].draw(pen)
            self._outlines[gid] = pen.getCommands()
        return self._outlines[gid]


@functools.lru_cache(maxsize=None)
def face(key: str) -> Face:
    return Face(key)


def measure(text: str, key: str, size: float, tracking: float = 0.0) -> float:
    f = face(key)
    return f.shape(text, tracking)[1] * size / f.upem


def wrap(text: str, key: str, size: float, width: float) -> list[str]:
    lines, cur = [], ""
    for word in text.split():
        trial = f"{cur} {word}".strip()
        if cur and measure(trial, key, size) > width:
            lines.append(cur)
            cur = word
        else:
            cur = trial
    if cur:
        lines.append(cur)
    return lines


def fit(text: str, key: str, size: float, width: float, floor: float = 8) -> float:
    """Largest size <= `size` at which `text` fits in `width`."""
    while size > floor and measure(text, key, size) > width:
        size -= 0.5
    return size


def attr(value: str) -> str:
    return escape(value, {'"': "&quot;"})


class Doc:
    """One SVG file. Text is outlined; glyph paths are shared through <defs>."""

    def __init__(self, width: int, height: int, label: str):
        self.w, self.h, self.label = width, height, label
        self.body: list[str] = []
        self.defs: list[str] = []
        self.css: list[str] = []
        self._glyphs: dict[str, str] = {}

    def add(self, *parts: str) -> "Doc":
        self.body.extend(parts)
        return self

    def text(self, s: str, x: float, y: float, key: str = "body", size: float = 16,
             fill: str = "#000", anchor: str = "start", tracking: float = 0.0, extra: str = "") -> float:
        f = face(key)
        run, advance = f.shape(s, tracking)
        k = size / f.upem
        width = advance * k
        if anchor == "middle":
            x -= width / 2
        elif anchor == "end":
            x -= width
        uses = []
        for gid, gx, gy in run:
            d = f.outline(gid)
            if not d:
                continue
            ref = f"{f.prefix}{gid}"
            self._glyphs.setdefault(ref, d)
            y_attr = f' y="{-gy:.0f}"' if gy else ""
            uses.append(f'<use href="#{ref}" x="{gx:.0f}"{y_attr}/>')
        if uses:
            self.body.append(
                f'<g transform="translate({x:.2f} {y:.2f}) scale({k:.5f} {-k:.5f})" fill="{fill}"{extra}>'
                + "".join(uses) + "</g>")
        return width

    def svg(self) -> str:
        glyphs = "".join(f'<path id="{ref}" d="{d}"/>' for ref, d in self._glyphs.items())
        css = f"<style>{''.join(self.css)}</style>" if self.css else ""
        return (
            f'<svg xmlns="http://www.w3.org/2000/svg" width="{self.w}" height="{self.h}" '
            f'viewBox="0 0 {self.w} {self.h}" role="img" aria-label="{attr(self.label)}">'
            f"<title>{escape(self.label)}</title>{css}<defs>{glyphs}{''.join(self.defs)}</defs>"
            + "".join(self.body) + "</svg>\n")

    def save(self, path: str) -> None:
        os.makedirs(os.path.dirname(path), exist_ok=True)
        with open(path, "w", encoding="utf-8") as fh:
            fh.write(self.svg())


# ---------------------------------------------------------------- instrument parts

def instrument(doc: Doc, P: dict, x: float, y: float, w: float, h: float) -> None:
    """Bezel plus the screen inset inside it."""
    doc.add(f'<rect x="{x + .5}" y="{y + .5}" width="{w - 1}" height="{h - 1}" rx="22" '
            f'fill="{P["bezel"]}" stroke="{P["grid2"]}"/>',
            f'<rect x="{x + 16}" y="{y + 16}" width="{w - 32}" height="{h - 32}" rx="12" fill="{P["bg"]}"/>')


def graticule(doc: Doc, P: dict, x: float, y: float, w: float, h: float,
              cols: int = 10, rows: int = 8, ticks: bool = True) -> None:
    """Dotted division grid with tick-marked centre axes, as on a scope screen."""
    dx, dy = w / cols, h / rows
    dots = [f"M{x + i * dx:.1f} {y}V{y + h}" for i in range(1, cols)]
    dots += [f"M{x} {y + j * dy:.1f}H{x + w}" for j in range(1, rows)]
    doc.add(f'<path d="{"".join(dots)}" fill="none" stroke="{P["grid"]}" stroke-width="1.6" '
            f'stroke-linecap="round" stroke-dasharray="0 {dx / 5:.2f}"/>')
    cx, cy = x + w / 2, y + h / 2
    axes = [f"M{x} {cy:.1f}H{x + w}M{cx:.1f} {y}V{y + h}"]
    if ticks:
        axes += [f"M{x + i * dx / 5:.1f} {cy - 4:.1f}v8" for i in range(cols * 5 + 1)]
        axes += [f"M{cx - 4:.1f} {y + j * dy / 5:.1f}h8" for j in range(rows * 5 + 1)]
    doc.add(f'<path d="{"".join(axes)}" fill="none" stroke="{P["grid"]}" stroke-width="1"/>',
            f'<rect x="{x}" y="{y}" width="{w}" height="{h}" fill="none" stroke="{P["grid2"]}"/>')


def marker(doc: Doc, P: dict, x: float, y: float, label: str, color: str, side: str = "left") -> None:
    """Channel ground or trigger tag sitting on the graticule edge."""
    w, h = 22, 18
    if side == "left":
        d = f"M{x - w - 6} {y - h / 2}h{w}l6 {h / 2}l-6 {h / 2}h-{w}z"
        tx = x - w / 2 - 6
    else:
        d = f"M{x + w + 6} {y - h / 2}h-{w}l-6 {h / 2}l6 {h / 2}h{w}z"
        tx = x + w / 2 + 6
    doc.add(f'<path d="{d}" fill="{color}"/>')
    doc.text(label, tx, y + 5, "monob", 12.5, P["bg"], "middle")


def polyline(points) -> str:
    return "M" + "L".join(f"{px:.1f} {py:.1f}" for px, py in points)
