"""Drawing kit shared by build_assets.py and activity.py.

Every string is set as outlined glyphs: each glyph is a <path> in <defs>,
placed with <use>. GitHub serves README SVGs with the header
`Content-Security-Policy: default-src 'none'`, which blocks embedded web
fonts, so real outlines are the only way the type renders the same for every
visitor. The outlines come from Geist (OFL) in .github/fonts.

The SVGs have no background of their own: they sit on GitHub's page, so the
colours below are GitHub's own foreground, muted and link colours per theme.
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
    "display": ("Geist.ttf", {"wght": 700}, "d"),
    "medium": ("Geist.ttf", {"wght": 560}, "m"),
    "body": ("Geist.ttf", {"wght": 400}, "b"),
}

# fg/muted/rule follow GitHub's own palette so the type sits natively on the page.
# The accent is the portfolio's lime (#c4f04a), with its darker ink (#3b6400) on light;
# it means one thing everywhere: the step where a deterministic rule decides.
THEMES = {
    "dark": {"fg": "#f0f6fc", "muted": "#9198a1", "rule": "#3d444d", "surface": "#151b23",
             "accent": "#c4f04a", "on_accent": "#0a0b0d"},
    "light": {"fg": "#1f2328", "muted": "#59636e", "rule": "#d1d9e0", "surface": "#f6f8fa",
              "accent": "#3b6400", "on_accent": "#ffffff"},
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

    def shape(self, text: str, tracking: float = 0.0, features: dict | None = None):
        """Glyphs as [(gid, x, y)] in font units, and the run's advance. Tracking is in em."""
        buf = hb.Buffer()
        buf.add_str(text)
        buf.guess_segment_properties()
        hb.shape(self.font, buf, features or {})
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


def measure(text: str, key: str, size: float, tracking: float = 0.0, features: dict | None = None) -> float:
    f = face(key)
    return f.shape(text, tracking, features)[1] * size / f.upem


def wrap(text: str, key: str, size: float, width: float, tracking: float = 0.0) -> list[str]:
    lines, cur = [], ""
    for word in text.split():
        trial = f"{cur} {word}".strip()
        if cur and measure(trial, key, size, tracking) > width:
            lines.append(cur)
            cur = word
        else:
            cur = trial
    if cur:
        lines.append(cur)
    return lines


def attr(value: str) -> str:
    return escape(value, {'"': "&quot;"})


class Doc:
    """One SVG file. Text is outlined; glyph paths are shared through <defs>."""

    def __init__(self, width: int, height: int, label: str):
        self.w, self.h, self.label = width, height, label
        self.body: list[str] = []
        self.defs: list[str] = []
        self._glyphs: dict[str, str] = {}

    def add(self, *parts: str) -> "Doc":
        self.body.extend(parts)
        return self

    def text(self, s: str, x: float, y: float, key: str = "body", size: float = 16, fill: str = "#000",
             anchor: str = "start", tracking: float = 0.0, features: dict | None = None) -> float:
        f = face(key)
        run, advance = f.shape(s, tracking, features)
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
            self.body.append(f'<g transform="translate({x:.2f} {y:.2f}) scale({k:.5f} {-k:.5f})" '
                             f'fill="{fill}">' + "".join(uses) + "</g>")
        return width

    def svg(self) -> str:
        glyphs = "".join(f'<path id="{ref}" d="{d}"/>' for ref, d in self._glyphs.items())
        return (f'<svg xmlns="http://www.w3.org/2000/svg" width="{self.w}" height="{self.h}" '
                f'viewBox="0 0 {self.w} {self.h}" role="img" aria-label="{attr(self.label)}">'
                f"<title>{escape(self.label)}</title><defs>{glyphs}{''.join(self.defs)}</defs>"
                + "".join(self.body) + "</svg>\n")

    def save(self, path: str) -> None:
        os.makedirs(os.path.dirname(path), exist_ok=True)
        with open(path, "w", encoding="utf-8") as fh:
            fh.write(self.svg())


def polyline(points) -> str:
    return "M" + "L".join(f"{px:.1f} {py:.1f}" for px, py in points)
