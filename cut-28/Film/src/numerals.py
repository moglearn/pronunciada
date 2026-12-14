"""The negative space between the bars becomes the en dash."""

from functools import lru_cache
from typing import NamedTuple

import skia as sk
from draw import face


class Score(NamedTuple):
    cx: float
    cy: float
    zoom: float
    width: int
    height: int

    def at(self, offset):
        return self.cx + self.zoom * offset

    @property
    def dash(self):
        return self.at(188), self.cy, 248 * self.zoom, 45 * self.zoom


def placement(feed):
    return Score(540, 583, 0.700, 1080, 1350) if feed else Score(960, 485, 1.026, 1920, 1080)


# Optical spacing from the previous score, using the unsliced source contours.
glyphs = (("1", -573, 148, 344), ("1", -384, 148, 344), ("9", -119, 258, 358), ("0", 502, 280, 358))


@lru_cache(2)
def numerals(mobile):
    score = placement(mobile)
    font = sk.Font(face(500), 500)
    shapes = []
    for ch, dx, w, h in glyphs:
        p = font.getPath(font.textToGlyphs(ch)[0])
        mat = sk.Matrix()
        mat.setRectToRect(
            p.computeTightBounds(),
            sk.Rect.MakeXYWH(
                score.at(dx - w / 2), score.cy - score.zoom * h / 2, w * score.zoom, h * score.zoom
            ),
            sk.Matrix.kFill_ScaleToFit,
        )
        p.transform(mat)
        shapes.append(p)
    return shapes
