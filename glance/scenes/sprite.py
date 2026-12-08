"""Text with a piece of pixel art set into it.

    /s/sprite.png?before=It's&sprite=sweatpants&after=season!
"""

from __future__ import annotations

from dataclasses import dataclass
from typing import Any

from ..canvas import Canvas
from ..fonts import get_font
from ..layout import MARGIN, centre
from ..sprites import (BB_GUN, BUDDY, GRISWOLD_HOUSE, HOUSES, LEG_LAMP, LIGHTS_OFF,
                       MAPLE_SYRUP, MOOSE_MUG, SANTA, SPRITES, SQUIRREL, Sprite,
                       draw_sprite, get_sprite)
from .base import Param, RenderContext, register


@register("sprite", description="Text with a pixel-art sprite set into it",
          params=[
              Param("before", "text", "", help="Text to the left of the art"),
              Param("after", "text", "", help="Text to the right"),
              Param("sprite", "select", "sweatpants", options="@sprites",
                    help="Which piece of pixel art to set in the line"),
              Param("color", "color", "white", options="@colors",
                    help="The text; the sprite keeps its own palette"),
              Param("font", "select", "5x7", options="@fonts",
                    help="Typeface for the surrounding words"),
              Param("gap", "number", 5, minimum=0, maximum=40,
                    help="Pixels between art and text"),
              Param("scale", "number", 4, minimum=1, maximum=4,
                    help="Ceiling on text size, not a fixed size"),
              Param("sprite_scale", "number", 1, minimum=1, maximum=4,
                    help="Whole-number multiplier on the art"),
              Param("background", "color", "black", options="@colors"),
          ])
def render_sprite(ctx: RenderContext, params: dict[str, Any]) -> Canvas:
    c = ctx.canvas()
    c.clear(params.get("background", "black"))

    name = str(params.get("sprite", "sweatpants"))
    sprite = get_sprite(name)
    if sprite is None:
        c.centered(f"no sprite: {name}", "red", "3x5", max_width=c.width - 4)
        return c

    before = str(params.get("before", ""))
    after = str(params.get("after", ""))
    color = params.get("color", "white")
    font = get_font(str(params.get("font", "5x7")))
    gap = int(params.get("gap", 5))

    # Clamp, like the text scale: sprite_scale 2 on a 24x25 sprite is 50px
    # tall on a 32px panel, and would simply be cut off.
    requested_sprite_scale = max(1, int(params.get("sprite_scale", 1)))
    sprite_scale = requested_sprite_scale
    while sprite_scale > 1 and (sprite.height * sprite_scale > c.height
                                or sprite.width * sprite_scale > c.width - 4):
        sprite_scale -= 1
    sprite_w = sprite.width * sprite_scale

    # The sprite is the fixed part; the text gets whatever is left. On a
    # narrow panel that can be very little, so squeeze the gaps first.
    room = c.width - 4 - sprite_w
    while gap > 1 and room - gap * 2 < 12:
        gap -= 1
    avail = max(0, room - gap * 2)

    # Largest whole scale where both strings fit beside the sprite.
    ceiling = min(4, max(1, int(params.get("scale", 4))))
    scale = 1
    for candidate in range(ceiling, 0, -1):
        if ((font.measure(before) + font.measure(after)) * candidate <= avail
                and font.height * candidate <= c.height):
            scale = candidate
            break

    before_w = font.measure(before) * scale
    after_w = font.measure(after) * scale

    # Even at scale 1 it may not fit -- truncate rather than run off the panel,
    # splitting the available room in proportion to each string's natural size.
    if before_w + after_w > avail:
        natural = max(1, before_w + after_w)
        before = font.truncate(before, int(avail * before_w / natural) // scale)
        after = font.truncate(after, int(avail * after_w / natural) // scale)
        before_w = font.measure(before) * scale
        after_w = font.measure(after) * scale

    total = before_w + after_w + sprite_w + gap * 2

    x = (c.width - total) // 2
    text_y = (c.height - font.height * scale) // 2
    sprite_y = (c.height - sprite.height * sprite_scale) // 2

    if before:
        c.text(x, text_y, before, color, font, "left", None, scale)
    x += before_w + gap
    draw_sprite(c, sprite, x, sprite_y, scale=sprite_scale)
    x += sprite_w + gap
    if after:
        c.text(x, text_y, after, color, font, "left", None, scale)
    return c


@register("sprites", description="Every sprite, for checking the art", params=[])
def render_sprite_sheet(ctx: RenderContext, params: dict[str, Any]) -> Canvas:
    c = ctx.canvas()
    c.clear("black")
    x = 2
    for sprite in SPRITES.values():
        if x + sprite.width > c.width:
            break
        draw_sprite(c, sprite, x, (c.height - sprite.height) // 2)
        x += sprite.width + 4
    return c


@register("house", description="A Hogwarts house banner, or all four",
          params=[
              Param("house", "select", "all", options=["all", *HOUSES],
                    help="One house's banners either side of its name, "
                         "or all four hung in a row"),
              Param("text", "text", "",
                    help="Words between the banners; the house name if empty"),
              Param("candles", "bool", True,
                    help="Floating candles between the banners in the row of four"),
              Param("background", "color", "black", options="@colors"),
          ])
def render_house(ctx: RenderContext, params: dict[str, Any]) -> Canvas:
    c = ctx.canvas()
    c.clear(params.get("background", "black"))
    house = str(params.get("house", "all")).strip().lower()

    if house in HOUSES:
        _one_house(c, house, str(params.get("text") or "").strip())
    else:
        _great_hall(c, bool(params.get("candles", True)))
    return c


def _one_house(c: Canvas, house: str, words: str) -> None:
    """Banner, name, banner -- the name in the house's second colour."""
    banner, color = HOUSES[house]
    words = words or house.upper()
    font = get_font("5x7")
    top = (c.height - banner.height) // 2
    margin = 2
    room = c.width - 2 * (margin + banner.width) - 8

    if room < font.measure(words):
        # No room for words beside two banners (a single 64px module): the
        # banner alone says which house better than a truncated name would.
        draw_sprite(c, banner, (c.width - banner.width) // 2, top)
        return

    draw_sprite(c, banner, margin, top)
    draw_sprite(c, banner, c.width - margin - banner.width, top)
    scale = 1
    for candidate in (3, 2):
        if font.measure(words) * candidate <= room and font.height * candidate <= c.height - 4:
            scale = candidate
            break
    c.centered(words, color, font, scale=scale, max_width=room)


def _great_hall(c: Canvas, candles: bool) -> None:
    """All four banners spaced evenly, with candles floating in the gaps.

    The candles sit at fixed, staggered heights rather than in a line: in a
    line they read as a fence.
    """
    banners = [b for b, _ in HOUSES.values()]
    width = banners[0].width
    gap = (c.width - width * len(banners)) // (len(banners) + 1)
    top = (c.height - banners[0].height) // 2
    candle = SPRITES["candle"]
    for i, banner in enumerate(banners):
        x = gap + i * (width + gap)
        draw_sprite(c, banner, x, top)
        if not candles or i == len(banners) - 1 or gap < candle.width * 2 + 6:
            continue
        # Two candles in each gap, out of step with each other.
        left, right = x + width, x + width + gap
        for k, y in enumerate(((3, 12), (11, 4), (6, 14))[i]):
            cx = left + (right - left) * (k + 1) // 3 - candle.width // 2
            draw_sprite(c, candle, cx, y)


# Trees with presents under them and a Santa hat in the middle.
CHRISTMAS_TABLEAU = "tree,gift,bigtree,present,santahat,tallgift,bigtree,present,tree"
# Glasses, hats and a clock at midnight on the floor; fireworks going off over
# them, hung from the top with ^.
NEW_YEAR_TABLEAU = ("champagne,firework^,partyhat,firework-pink^,midnight,"
                    "firework-blue^,bottle,firework^,champagne")


# --- Christmas films ----------------------------------------------------------
#
# Each film brings a prop for either end of the panel, two colours for its
# words, and its lines -- two lines each, so they fit between the props at a
# readable size.

@dataclass(frozen=True)
class Film:
    left: Sprite
    right: Sprite
    colors: tuple[str, str]
    quotes: dict[str, tuple[str, str]]


FILMS: dict[str, Film] = {
    "story": Film(
        LEG_LAMP, BB_GUN,
        ("#ffd98a", "#e04030"),     # the lamp's glow, then Red Ryder red
        {
            "eye": ("YOU'LL SHOOT", "YOUR EYE OUT!"),
            "fragile": ("FRA-GEE-LAY", "IT MUST BE ITALIAN"),
            "award": ("IT'S A", "MAJOR AWARD!"),
            "fudge": ("OH...", "FUDGE!"),
            "ovaltine": ("BE SURE TO DRINK", "YOUR OVALTINE"),
            "dare": ("I TRIPLE-DOG", "DARE YOU"),
            "bunny": ("HE LOOKS LIKE A", "PINK NIGHTMARE"),
        },
    ),
    "vacation": Film(
        GRISWOLD_HOUSE, MOOSE_MUG,
        ("#46c85a", "#ff3c3c"),     # Griswold green and red
        {
            "beaut": ("IT'S A BEAUT,", "CLARK"),
            "sap": ("LITTLE FULL,", "LOTTA SAP"),
            "jelly": ("JELLY OF THE", "MONTH CLUB"),
            "neck": ("SAVE THE NECK", "FOR ME, CLARK"),
            "happiest": ("HAP-HAP-HAPPIEST", "CHRISTMAS"),
            "twinkling": ("THE LITTLE LIGHTS", "AREN'T TWINKLING"),
            "squirrel": ("", "SQUIRREL!"),
            "carpet": ("WHY IS THE CARPET", "ALL WET, TODD?"),
        },
    ),
    "elf": Film(
        BUDDY, MAPLE_SYRUP,
        ("#ffd23c", "#46c85a"),     # Buddy's yellow tights, then his green tunic
        {
            "santa": ("SANTA!", "I KNOW HIM!"),
            "smiling": ("SMILING'S MY", "FAVORITE"),
            "nutcracker": ("SON OF A", "NUTCRACKER!"),
            "coffee": ("WORLD'S BEST", "CUP OF COFFEE"),
            "cheer": ("THE BEST WAY TO SPREAD", "CHRISTMAS CHEER"),
            "ninny": ("COTTON-HEADED", "NINNY MUGGINS"),
            "throne": ("YOU SIT ON A", "THRONE OF LIES!"),
            "food": ("CANDY, CANDY CANES,", "CANDY CORNS & SYRUP"),
        },
    ),
}

# Lines that bring a guest: drawn beside the words, standing on the floor.
QUOTE_GUESTS: dict[str, Sprite] = {"squirrel": SQUIRREL, "santa": SANTA}

ALL_QUOTES = [key for film in FILMS.values() for key in film.quotes]


def _movie_params(default_film: str) -> list[Param]:
    return [
        Param("film", "select", default_film, options=["both", *FILMS],
              help="Which film; both takes turns, a minute each"),
        Param("quote", "select", "rotate", options=["rotate", *ALL_QUOTES],
              help="Which line; rotate changes it every minute"),
        Param("text", "text", "",
              help="Your own words instead; a | splits them over two lines"),
        Param("background", "color", "black", options="@colors"),
    ]


@register("christmas-movies",
          description="Christmas films: their props either side, and a line between",
          params=_movie_params("both"))
def render_christmas_movies(ctx: RenderContext, params: dict[str, Any]) -> Canvas:
    return _render_film(ctx, params, "both")


# The first of them, kept under its own name so a channel that already
# shows it carries on.
@register("christmas-story", description="A Christmas Story: the leg lamp, the Red Ryder, a line",
          params=_movie_params("story"))
def render_christmas_story(ctx: RenderContext, params: dict[str, Any]) -> Canvas:
    return _render_film(ctx, params, "story")


def _render_film(ctx: RenderContext, params: dict[str, Any], default_film: str) -> Canvas:
    """One prop at the left, one at the right, a line between.

    Both stand on the same floor, like the tableau, so they read as a front
    room rather than two stickers. On a narrower panel the right-hand prop
    goes first and then the words: the left one alone still says which film.
    """
    c = ctx.canvas()
    c.clear(params.get("background", "black"))
    film, lines, key = _film_lines(ctx, params, default_film)
    guest = QUOTE_GUESTS.get(key)
    font = get_font("5x7")
    margin, gap = 2, 4
    floor = c.height - 2
    left_prop, right_prop = film.left, film.right

    words = [line for line in lines if line]
    widest = max(font.measure(line) for line in words)
    need = widest + (guest.width + gap if guest else 0)
    left = margin + left_prop.width + gap
    right_x: int | None = c.width - margin - right_prop.width
    room = right_x - gap - left
    if need > room:
        right_x = None
        room = c.width - margin - left
    if need > room:
        draw_sprite(c, left_prop, (c.width - left_prop.width) // 2, floor - left_prop.height)
        c.festive = "ambient"
        return c

    draw_sprite(c, left_prop, margin, floor - left_prop.height)
    if right_x is not None:
        draw_sprite(c, right_prop, right_x, floor - right_prop.height)

    leading = 3
    scale = 2 if (need + widest <= room          # widest * 2 plus the guest
                  and len(words) * font.height * 2 + leading <= c.height - 2) else 1
    need = widest * scale + (guest.width + gap if guest else 0)
    block = len(words) * font.height * scale + leading * (len(words) - 1)
    y = (c.height - block) // 2
    start = left + (room - need) // 2
    for i, line in enumerate(lines):
        if not line:
            continue
        x = start + (widest * scale - font.measure(line) * scale) // 2
        c.text(x, y, line, film.colors[i % 2], font, "left", None, scale)
        y += font.height * scale + leading
    if guest:
        draw_sprite(c, guest, start + widest * scale + gap, y - leading - guest.height)
    c.festive = "ambient"
    return c


def _film_lines(ctx: RenderContext, params: dict[str, Any],
                default_film: str) -> tuple[Film, list[str], str]:
    """The film, its two lines, and which quote they are ("" for your own)."""
    choice = str(params.get("film") or default_film).strip().lower()
    names = list(FILMS) if choice not in FILMS else [choice]
    minute = ctx.now.toordinal() * 1440 + ctx.now.hour * 60 + ctx.now.minute

    key = str(params.get("quote") or "rotate").strip().lower()
    for name, film in FILMS.items():
        if key in film.quotes:
            return film, list(film.quotes[key]), key

    # Taking turns: the film changes every minute, and the line within it
    # every time that film comes round again.
    film = FILMS[names[minute % len(names)]]
    custom = str(params.get("text") or "").strip()
    if custom:
        lines = [part.strip() for part in custom.split("|") if part.strip()][:2] or [custom]
        return film, lines, ""
    keys = list(film.quotes)
    key = keys[(minute // len(names)) % len(keys)]
    return film, list(film.quotes[key]), key


@register("griswold", description="The Griswold house, before and after the lights come on",
          params=[
              Param("lit", "select", "auto", options=["auto", "on", "off"],
                    help="auto: dark one minute, blazing the next"),
              Param("background", "color", "black", options="@colors"),
          ])
def render_griswold(ctx: RenderContext, params: dict[str, Any]) -> Canvas:
    """The lighting ceremony.

    Dark, it is a house and the brag on the box: 25,000 imported Italian
    bulbs. Lit, the house blazes, a string of bulbs runs the length of the
    panel top and bottom, and the words give way to HALLELUJAH! On a 64px
    module it is the house alone, lit or not.
    """
    c = ctx.canvas()
    c.clear(params.get("background", "black"))
    mode = str(params.get("lit") or "auto").strip().lower()
    lit = mode == "on" or (mode != "off" and ctx.now.minute % 2 == 1)

    house = GRISWOLD_HOUSE
    font = get_font("5x7")
    floor = c.height - 3 if lit else c.height - 2
    if lit:
        _string_of_lights(c, 0)
        _string_of_lights(c, c.height - 1)
        lines = [("HALLELUJAH!", "#ffd23c")]
    else:
        lines = [("25,000 IMPORTED", "#8a8a8a"), ("ITALIAN BULBS", "#6a6a6a")]

    margin, gap = 4, 6
    room = c.width - 2 * margin - house.width - gap
    widest = max(font.measure(text) for text, _ in lines)
    if widest > room:
        draw_sprite(c, house, (c.width - house.width) // 2, floor - house.height,
                    override=None if lit else LIGHTS_OFF)
        return c

    draw_sprite(c, house, margin, floor - house.height,
                override=None if lit else LIGHTS_OFF)
    left = margin + house.width + gap
    scale = 1
    for candidate in (3, 2):
        if widest * candidate <= room and font.height * candidate * len(lines) <= c.height - 6:
            scale = candidate
            break
    leading = 3
    block = len(lines) * font.height * scale + leading * (len(lines) - 1)
    y = (c.height - block) // 2
    for text, color in lines:
        x = left + (room - font.measure(text) * scale) // 2
        c.text(x, y, text, color, font, "left", None, scale)
        y += font.height * scale + leading
    # Snow on the house is fine; anything else would be gilding Clark's lily.
    c.festive = "ambient"
    return c


def _string_of_lights(c: Canvas, y: int) -> None:
    """Bulbs every third pixel, cycling the house's four colours."""
    colors = [GRISWOLD_HOUSE.palette[k] for k in "1234"]
    for i, x in enumerate(range(1, c.width, 3)):
        c.pixel(x, y, colors[i % 4])


@register("tableau", description="Several sprites standing in a row on a common floor",
          params=[
              Param("sprites", "text", CHRISTMAS_TABLEAU,
                    help="Comma-separated sprite names, left to right; "
                         "end one with ^ to hang it from the top"),
              Param("ground", "color", None, options="@colors",
                    help="A strip of ground for them to stand on; blank for none"),
              Param("background", "color", "black", options="@colors"),
          ])
def render_tableau(ctx: RenderContext, params: dict[str, Any]) -> Canvas:
    """A little set piece: sprites spaced evenly, all standing on one floor.

    Bottom-aligned rather than centred. Centred, a tree and a present float at
    different heights and the row reads as a sticker sheet; standing on the
    same line it reads as a room. On a narrower panel, sprites are dropped from
    the ends inward until the rest fit, so the middle of the arrangement --
    usually the point of it -- survives.
    """
    c = ctx.canvas()
    c.clear(params.get("background", "black"))
    names = [n.strip() for n in str(params.get("sprites") or CHRISTMAS_TABLEAU).split(",") if n.strip()]
    # (sprite, hung): a name ending in ^ hangs from the top rather than
    # standing on the floor -- fireworks over a party, not on the table.
    placed = [(get_sprite(n.rstrip("^")), n.endswith("^")) for n in names]
    sprites = [s for s, _ in placed if s is not None]
    hung = [h for s, h in placed if s is not None]
    if not sprites:
        c.centered("no sprites", "red", "3x5")
        return c

    ground = params.get("ground")
    floor = c.height - (2 if ground else 0)
    if ground:
        c.fill_rect(0, floor, c.width, c.height - floor, ground)

    room = c.width - 2 * MARGIN
    min_gap = 3
    while len(sprites) > 1 and (sum(s.width for s in sprites)
                                + min_gap * (len(sprites) - 1) > room):
        # Drop from whichever end is longer, keeping the middle.
        end = 0 if len(sprites) % 2 == 0 else -1
        sprites.pop(end)
        hung.pop(end)

    total = sum(s.width for s in sprites)
    gap = (room - total) // max(1, len(sprites) - 1) if len(sprites) > 1 else 0
    gap = min(gap, 14)                      # past this they stop being a group
    x = centre(c.width, total + gap * (len(sprites) - 1))
    for sprite, up in zip(sprites, hung):
        draw_sprite(c, sprite, x, 1 if up else max(0, floor - sprite.height))
        x += sprite.width + gap
    # It is a picture already; the seasonal layer may snow on it, no more.
    c.festive = "ambient"
    return c
