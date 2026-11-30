"""Seasonal layers: decoration laid over a finished panel, whatever drew it.

A layer runs after the scene and before dimming, so it sees the panel exactly
as the scene left it and every scene gets it without knowing it exists --
including artwork loaded from a file.

There are two, one after the other: Christmas from the day after
Thanksgiving to the 29th of December, then New Year from the 30th through
New Year's Day. Either way, every panel gets something festive tucked into
whatever blank it has. The scene's own content is never drawn over. That is the whole design
problem, because panels differ wildly in how much room they leave:

  * a pair of sprites either side of the content, where there is space for
    them -- decoration follows the content, as in layout.py, so they hug
    the words rather than sitting out at the margins;
  * one sprite in the largest gap, when the sides are full but the middle
    has a hole in it;
  * a light scatter otherwise, a pixel at a time into whatever is smooth
    and empty -- the black between calendar columns, or the open sky. Snow
    for Christmas, confetti for New Year.

Which sprites a panel gets depends on the scene and the day, so the panels
differ from one another and change overnight, but the same panel looks the
same on every fetch of a given day. A scatter that moved between refreshes
would read as a rendering fault.
"""

from __future__ import annotations

import zlib
from dataclasses import dataclass
from datetime import date
from typing import Any, Iterable

from .canvas import Canvas
from .sources.holidays import nth_weekday
from .sprites import SPRITES, Sprite, draw_sprite

# A pixel this dim, in every channel, counts as unlit. The panel snaps
# anything under 12 to black anyway; this leaves a little headroom over that
# for backgrounds that are "black" by intent but not by value.
DARK = 24

# Clear space kept between a decoration and the content beside it, and between
# a decoration and the edge of the strip. The device pans straight from one
# app into the next, so nothing should be inked right up to the edge.
GAP = 2
EDGE = 2

THANKSGIVING_WEEKDAY = 3      # Thursday, in date.weekday()


# The day New Year takes over from Christmas. Close enough to the night that
# it is what everyone is looking forward to; far enough off for the panels to
# have a couple of days of it.
NEW_YEAR_FROM = (12, 30)


def christmas_season(day: date) -> bool:
    """The day after Thanksgiving through the 29th of December, inclusive."""
    thanksgiving = nth_weekday(day.year, 11, THANKSGIVING_WEEKDAY, 4)
    return thanksgiving < day < date(day.year, *NEW_YEAR_FROM)


def new_year_season(day: date) -> bool:
    """The 30th of December through New Year's Day, inclusive."""
    return day >= date(day.year, *NEW_YEAR_FROM) or (day.month, day.day) == (1, 1)


def mirrored(sprite: Sprite) -> Sprite:
    return Sprite(rows=tuple(r[::-1] for r in sprite.rows), palette=sprite.palette)


# --- reading the panel -------------------------------------------------------


class Occupancy:
    """Which pixels are lit, with a summed-area table for fast box queries.

    A decoration may go anywhere its box, grown by GAP, is entirely unlit.
    Checking that pixel by pixel for every candidate position would be
    192 x 32 x box-area per sprite; the table makes each check four lookups.
    """

    def __init__(self, canvas: Canvas) -> None:
        self.width, self.height = canvas.width, canvas.height
        image = canvas.image
        data = list(image.get_flattened_data() if hasattr(image, "get_flattened_data")
                    else image.getdata())
        self.pixels = data
        self.lit = [max(p) >= DARK for p in data]
        self._build()

    def count(self, x: int, y: int, w: int, h: int) -> int:
        """Lit pixels in a box, clipped to the canvas."""
        x0, y0 = max(0, x), max(0, y)
        x1, y1 = min(self.width, x + w), min(self.height, y + h)
        if x1 <= x0 or y1 <= y0:
            return 0
        t = self._table
        return t[y1][x1] - t[y0][x1] - t[y1][x0] + t[y0][x0]

    def clear(self, x: int, y: int, w: int, h: int, pad: int = GAP) -> bool:
        if x < EDGE or y < 0 or x + w > self.width - EDGE or y + h > self.height:
            return False
        return self.count(x - pad, y - pad, w + 2 * pad, h + 2 * pad) == 0

    def mark(self, x: int, y: int, w: int, h: int) -> None:
        """Treat a box as lit from now on, so decorations do not overlap."""
        for yy in range(max(0, y), min(self.height, y + h)):
            for xx in range(max(0, x), min(self.width, x + w)):
                self.lit[yy * self.width + xx] = True
        self._build()

    def _build(self) -> None:
        w, h = self.width, self.height
        table = [[0] * (w + 1) for _ in range(h + 1)]
        for y in range(h):
            running = 0
            for x in range(w):
                running += self.lit[y * w + x]
                table[y + 1][x + 1] = table[y][x + 1] + running
        self._table = table

    def bounds(self) -> tuple[int, int, int, int] | None:
        """(left, top, right, bottom) of everything lit, exclusive at the far end."""
        xs = [i % self.width for i, v in enumerate(self.lit) if v]
        if not xs:
            return None
        ys = [i // self.width for i, v in enumerate(self.lit) if v]
        return min(xs), min(ys), max(xs) + 1, max(ys) + 1


# --- placing sprites ---------------------------------------------------------


# Pairs of sprites, one either side of the content, each with smaller stand-ins
# for when the gap is too narrow for the first choice. A panel with an 8px
# margin can still take a bauble when it has no room for a tree.
@dataclass(frozen=True)
class Kit:
    left: tuple[str, ...]
    right: tuple[str, ...]
    mirror_right: bool = True     # face the right-hand one back toward the middle


_SMALL = ("ornament", "star", "snowflake", "flake")

KITS: tuple[Kit, ...] = (
    Kit(("tree",) + _SMALL, ("tree",) + _SMALL, mirror_right=False),
    Kit(("holly", "ornament", "star", "flake"), ("holly", "ornament", "star", "flake"),
        mirror_right=False),
    Kit(("candycane",) + _SMALL, ("candycane",) + _SMALL),
    Kit(("present", "ornament", "star", "flake"), ("stocking", "ornament", "star", "flake")),
    Kit(("bell",) + _SMALL, ("bell",) + _SMALL, mirror_right=False),
    Kit(("gingerbread",) + _SMALL, ("gingerbread",) + _SMALL, mirror_right=False),
    Kit(("snowflake", "flake"), ("snowflake", "flake"), mirror_right=False),
    Kit(("stocking", "ornament", "star", "flake"), ("present", "ornament", "star", "flake")),
)


_NY_SMALL = ("spark", "glint")

NEW_YEAR_KITS: tuple[Kit, ...] = (
    Kit(("firework",) + _NY_SMALL, ("firework-pink",) + _NY_SMALL, mirror_right=False),
    Kit(("firework-blue",) + _NY_SMALL, ("firework",) + _NY_SMALL, mirror_right=False),
    Kit(("champagne",) + _NY_SMALL, ("champagne",) + _NY_SMALL),
    Kit(("bottle",) + _NY_SMALL, ("champagne",) + _NY_SMALL, mirror_right=False),
    Kit(("partyhat",) + _NY_SMALL, ("partyhat",) + _NY_SMALL, mirror_right=False),
    Kit(("midnight",) + _NY_SMALL, ("champagne",) + _NY_SMALL, mirror_right=False),
    Kit(("partyhat",) + _NY_SMALL, ("bottle",) + _NY_SMALL),
)


def pick_kit(key: str, day: date, kits: tuple[Kit, ...] = KITS) -> Kit:
    """Fixed for a panel for a day; different between panels and between days."""
    seed = zlib.crc32(f"{key}|{day.isoformat()}".encode())
    return kits[seed % len(kits)]


def _rows_by_centre(height: int, sprite_h: int, centre: float) -> list[int]:
    """Every y a sprite could sit at, nearest the given centre first."""
    ys = range(0, height - sprite_h + 1)
    return sorted(ys, key=lambda y: (abs(y + sprite_h / 2 - centre), y))


def _band_edge(occ: Occupancy, y0: int, y1: int, side: str) -> int | None:
    """Outermost lit column on one side within a band of rows."""
    w = occ.width
    cols = range(w) if side == "left" else range(w - 1, -1, -1)
    for x in cols:
        for y in range(max(0, y0), min(occ.height, y1)):
            if occ.lit[y * w + x]:
                return x
    return None


def _place_side(occ: Occupancy, sprite: Sprite, side: str,
                content: tuple[int, int, int, int],
                prefer_y: int | None = None) -> tuple[int, int] | None:
    """Beside the content, hugging whatever is lit in the sprite's own rows.

    The rows matter, not the whole panel's bounds: a small label up in one
    corner should not push a decoration away from the word in the middle.
    Rows nearest the content's middle are tried first, or `prefer_y` when
    matching the other half of a pair.
    """
    left, top, right, bottom = content
    middle = (top + bottom) / 2
    ys = _rows_by_centre(occ.height, sprite.height, middle)
    if prefer_y is not None and prefer_y in ys:
        ys.remove(prefer_y)
        ys.insert(0, prefer_y)
    for y in ys:
        edge = _band_edge(occ, y - GAP, y + sprite.height + GAP, side)
        if edge is None:
            edge = left if side == "left" else right - 1
        x = edge - GAP - sprite.width if side == "left" else edge + 1 + GAP
        if occ.clear(x, y, sprite.width, sprite.height):
            return x, y
    return None


def _place_anywhere(occ: Occupancy, sprite: Sprite) -> tuple[int, int] | None:
    """The spot with the most room around it, for a panel with a hole in it.

    Most room rather than first found: a sprite squeezed into the corner of
    a gap looks like it fell there.
    """
    best: tuple[int, int, int] | None = None
    for y in range(0, occ.height - sprite.height + 1):
        for x in range(EDGE, occ.width - EDGE - sprite.width + 1):
            if not occ.clear(x, y, sprite.width, sprite.height):
                continue
            room = GAP
            while room < 12 and occ.count(x - room - 1, y - room - 1,
                                          sprite.width + 2 * room + 2,
                                          sprite.height + 2 * room + 2) == 0:
                room += 1
            # Ties go to the spot nearest the vertical middle.
            score = room * 100 - int(abs(y + sprite.height / 2 - occ.height / 2))
            if best is None or score > best[0]:
                best = (score, x, y)
    return (best[1], best[2]) if best else None


def _first_fit(occ: Occupancy, names: Iterable[str], place) -> tuple[Sprite, int, int] | None:
    for name in names:
        sprite = SPRITES.get(name)
        if sprite is None:
            continue
        spot = place(sprite)
        if spot is not None:
            return sprite, spot[0], spot[1]
    return None


def place_sprites(canvas: Canvas, occ: Occupancy, kit: Kit) -> int:
    """A pair either side of the content, else one in the biggest gap.

    Returns how many were drawn.
    """
    content = occ.bounds()
    if content is None:
        # Nothing on the panel at all: frame the middle.
        mid = canvas.width // 2
        content = (mid - 10, canvas.height // 2, mid + 10, canvas.height // 2 + 1)

    # A pair or nothing, and a matched pair: the first size down the list
    # that fits on BOTH sides. One sprite on one side of a centred panel reads
    # as lopsided rather than festive, and a tree facing a speck of snow is
    # not much better.
    for left_name, right_name in zip(kit.left, kit.right):
        left_sprite, right_sprite = SPRITES.get(left_name), SPRITES.get(right_name)
        if left_sprite is None or right_sprite is None:
            continue
        if kit.mirror_right:
            right_sprite = mirrored(right_sprite)
        at_left = _place_side(occ, left_sprite, "left", content)
        if at_left is None:
            continue
        at_right = _place_side(occ, right_sprite, "right", content, prefer_y=at_left[1])
        if at_right is None:
            continue
        for sprite, (x, y) in ((left_sprite, at_left), (right_sprite, at_right)):
            draw_sprite(canvas, sprite, x, y)
            occ.mark(x, y, sprite.width, sprite.height)
        return 2

    # Inside the panel, the larger sprites only: a lone snowflake in a gap is
    # better done by the snowfall, which at least looks deliberate.
    middle = _first_fit(occ, kit.left[:-2] or kit.left, lambda s: _place_anywhere(occ, s))
    if middle:
        sprite, x, y = middle
        draw_sprite(canvas, sprite, x, y)
        occ.mark(x, y, sprite.width, sprite.height)
        return 1
    return 0


# --- snow --------------------------------------------------------------------


def _smooth(occ: Occupancy, x: int, y: int, radius: int = 2) -> bool:
    """Whether a pixel sits in a flat patch: unlit, or open sky.

    Lit-or-not is no use on a full-bleed panel -- the sky is lit everywhere.
    What matters is that nothing *changes* nearby, which is true of an empty
    black gap and of a gradient sky, and false next to any text or icon.
    """
    w, h = occ.width, occ.height
    centre = occ.pixels[y * w + x]
    if sum(centre) > 3 * 170:        # a white cloud: snow on it would vanish
        return False
    for yy in range(y - radius, y + radius + 1):
        for xx in range(x - radius, x + radius + 1):
            if not (0 <= xx < w and 0 <= yy < h):
                continue
            p = occ.pixels[yy * w + xx]
            if max(abs(p[i] - centre[i]) for i in range(3)) > 14:
                return False
    return True


# Spacing of the scatter grid; each cell gets one pixel at a fixed jitter.
_CELL_W, _CELL_H = 9, 6
_FLAKE = (225, 232, 245)
_FLAKE_DIM = (140, 150, 170)
SNOW = (_FLAKE, _FLAKE, _FLAKE_DIM)
CONFETTI = ((255, 210, 60), (255, 60, 160), (70, 200, 255), (150, 240, 40), (170, 90, 255))


def snowfall(canvas: Canvas, occ: Occupancy, key: str) -> int:
    """A light, fixed scatter of single-pixel flakes on whatever is flat."""
    return scatter(canvas, occ, key, SNOW)


def confetti(canvas: Canvas, occ: Occupancy, key: str) -> int:
    """The same scatter in party colours."""
    return scatter(canvas, occ, key, CONFETTI)


def scatter(canvas: Canvas, occ: Occupancy, key: str, colours) -> int:
    drawn = 0
    seed = zlib.crc32(key.encode())
    for cy in range(0, canvas.height, _CELL_H):
        for cx in range(0, canvas.width, _CELL_W):
            seed = (seed * 1103515245 + 12345) & 0x7FFFFFFF
            x = cx + seed % _CELL_W
            y = cy + (seed >> 8) % _CELL_H
            if not (EDGE <= x < canvas.width - EDGE and 0 <= y < canvas.height):
                continue
            if not _smooth(occ, x, y):
                continue
            canvas.pixel(x, y, colours[(seed >> 16) % len(colours)])
            drawn += 1
    return drawn


# --- the layer ---------------------------------------------------------------


@dataclass(frozen=True)
class Theme:
    kits: tuple[Kit, ...]
    ambient: Any                    # (canvas, occ, key) -> pixels drawn
    ambient_name: str


THEMES = {
    "christmas": Theme(KITS, snowfall, "snow"),
    "newyear": Theme(NEW_YEAR_KITS, confetti, "confetti"),
}


def decorate(theme: Theme, canvas: Canvas, key: str, day: date) -> str:
    """Decorate one finished panel. Returns what it did, for tests and logs."""
    festive = getattr(canvas, "festive", False)
    if festive == "ambient":
        # Already a seasonal picture: more sprites would crowd it, but snow
        # or confetti falling over it is the one thing it does not draw.
        drawn = theme.ambient(canvas, Occupancy(canvas), key)
        return theme.ambient_name if drawn else "own"
    if festive:
        return "own"                  # the scene already dressed itself
    occ = Occupancy(canvas)
    if place_sprites(canvas, occ, pick_kit(key, day, theme.kits)):
        return "sprites"
    if theme.ambient(canvas, occ, key):
        return theme.ambient_name
    return "none"


def christmas(canvas: Canvas, key: str, day: date) -> str:
    return decorate(THEMES["christmas"], canvas, key, day)


def new_year(canvas: Canvas, key: str, day: date) -> str:
    return decorate(THEMES["newyear"], canvas, key, day)


LAYERS = {"christmas": (christmas_season, christmas),
          "newyear": (new_year_season, new_year)}

# For `when: {season: ...}` on a channel entry.
SEASONS = {"christmas": christmas_season, "newyear": new_year_season}


def enabled(settings_raw: dict[str, Any]) -> dict[str, bool]:
    """`layers:` in settings.yaml. Every layer is on unless switched off."""
    spec = settings_raw.get("layers", True)
    if isinstance(spec, bool):
        return {name: spec for name in LAYERS}
    spec = spec or {}
    return {name: bool(spec.get(name, True)) for name in LAYERS}


def apply(canvas: Canvas, key: str, day: date, settings_raw: dict[str, Any]) -> list[str]:
    """Run every layer that is switched on and in season. Returns their names."""
    ran = []
    switches = enabled(settings_raw)
    for name, (in_season, draw) in LAYERS.items():
        if switches.get(name) and in_season(day):
            draw(canvas, key, day)
            ran.append(name)
    return ran
