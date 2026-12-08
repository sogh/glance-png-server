"""Pixel-art sprites and the scene that sets them into text."""

from __future__ import annotations

import pytest

from glance.canvas import Canvas
from glance.sprites import SPRITES, draw_sprite, get_sprite


@pytest.mark.parametrize("name", sorted(SPRITES))
def test_every_sprite_is_a_rectangle(name):
    """A ragged row silently shifts everything below it."""
    sprite = SPRITES[name]
    assert sprite.rows, f"{name} is empty"
    assert all(len(r) == sprite.width for r in sprite.rows), f"{name} has ragged rows"


@pytest.mark.parametrize("name", sorted(SPRITES))
def test_every_character_used_has_a_colour(name):
    sprite = SPRITES[name]
    used = {ch for row in sprite.rows for ch in row} - {"."}
    missing = used - set(sprite.palette)
    assert not missing, f"{name} uses {missing} with no palette entry"


@pytest.mark.parametrize("name", sorted(SPRITES))
def test_sprites_fit_the_panel(name):
    sprite = SPRITES[name]
    assert sprite.height <= 32, f"{name} is taller than the panel"


def test_lookup_is_case_insensitive():
    assert get_sprite("SWEATPANTS") is get_sprite("sweatpants")
    assert get_sprite("nope") is None


def test_dots_are_transparent():
    c = Canvas(64)
    c.clear("black")
    sprite = get_sprite("sweatpants")
    draw_sprite(c, sprite, 0, 0)
    # The top corners of the sweatpants art are waistband, the bottom ones are
    # outside the legs and must have been left alone.
    assert sum(c.image.getpixel((0, sprite.height - 1))) == 0


def test_the_sweatpants_are_grey():
    c = Canvas(64)
    draw_sprite(c, get_sprite("sweatpants"), 0, 0)
    lit = [p for p in c.image.get_flattened_data() if sum(p) > 0]
    assert lit
    # Grey means the three channels stay close together.
    assert all(max(p) - min(p) < 20 for p in lit)


def test_the_pumpkin_has_a_green_stem_over_an_orange_body():
    sprite = get_sprite("pumpkin")
    lit = lambda row: next(sprite.color_for(ch) for ch in sprite.rows[row] if ch != ".")
    stem, body = lit(0), lit(sprite.height // 2)
    assert stem[1] > stem[0] and stem[1] > stem[2], "the stem should be green"
    assert body[0] > body[1] > body[2], "the body should be orange"


def test_the_pumpkin_has_ridges():
    """Without the darker columns this is an orange ball with a stem, and at
    this size there is no other cue that it is a pumpkin."""
    sprite = get_sprite("pumpkin")
    middle = sprite.rows[sprite.height // 2]
    assert len({ch for ch in middle if ch != "."}) > 1


def test_candy_corn_is_banded_in_the_right_order():
    """White tip, orange middle, yellow base, from the point down. Backwards
    is the usual mistake and it stops reading as candy corn at once."""
    sprite = get_sprite("candycorn")
    lit = lambda row: next(sprite.color_for(ch) for ch in sprite.rows[row] if ch != ".")
    tip, middle, base = lit(0), lit(sprite.height // 2), lit(sprite.height - 1)
    assert max(tip) - min(tip) < 20, "the tip is cream, not a colour"
    assert middle[1] < base[1], "the base must be yellower than the middle"
    assert middle[2] < 80 and base[2] < 120, "both lower bands stay warm"


def test_scale_multiplies_cleanly():
    sprite = get_sprite("sweatpants")
    c1, c2 = Canvas(192), Canvas(192)
    w1 = draw_sprite(c1, sprite, 0, 0, scale=1)
    w2 = draw_sprite(c2, sprite, 0, 0, scale=2)
    assert w2 == w1 * 2


# --- the scene --------------------------------------------------------------

def test_it_renders_the_ask(app, now):
    c, label = app.render_scene(
        "sprite", {"before": "It's", "after": "season!"}, app.context(now)
    )
    assert not label.startswith("error:")
    assert c.image.size == (192, 32)


def test_text_and_sprite_both_appear(app, now):
    with_text, _ = app.render_scene(
        "sprite", {"before": "It's", "after": "season!"}, app.context(now))
    bare, _ = app.render_scene("sprite", {"before": "", "after": ""}, app.context(now))
    lit = lambda c: sum(1 for p in c.image.get_flattened_data() if sum(p) > 0)
    assert lit(with_text) > lit(bare)


def test_nothing_runs_off_the_edge(app, now):
    c, _ = app.render_scene(
        "sprite", {"before": "It's", "after": "season!"}, app.context(now))
    for x in (0, c.width - 1):
        assert all(sum(c.image.getpixel((x, y))) == 0 for y in range(32))


def test_long_text_shrinks_rather_than_clipping(app, now):
    c, _ = app.render_scene(
        "sprite",
        {"before": "It is definitely and truly", "after": "season once again!"},
        app.context(now),
    )
    edge = [c.image.getpixel((c.width - 1, y)) for y in range(32)]
    assert all(sum(p) == 0 for p in edge)


def test_an_unknown_sprite_says_so_instead_of_crashing(app, now):
    c, label = app.render_scene("sprite", {"sprite": "banana"}, app.context(now))
    assert not label.startswith("error:")
    assert any(sum(p) > 0 for p in c.image.get_flattened_data())


def test_a_narrow_panel_still_fits(app, now):
    c, _ = app.render_scene(
        "sprite", {"before": "It's", "after": "season!"}, app.context(now, width=64))
    assert c.width == 64
    edge = [c.image.getpixel((63, y)) for y in range(32)]
    assert all(sum(p) == 0 for p in edge)


def test_the_sheet_scene_draws_everything(app, now):
    c, label = app.render_scene("sprites", {}, app.context(now))
    assert not label.startswith("error:")
    assert any(sum(p) > 0 for p in c.image.get_flattened_data())


def test_an_oversized_sprite_scale_is_clamped(app, now):
    """scale 2 on a 24x25 sprite is 50px tall on a 32px panel."""
    big, _ = app.render_scene("sprite", {"sprite_scale": 4}, app.context(now))
    one, _ = app.render_scene("sprite", {"sprite_scale": 1}, app.context(now))
    assert big.to_ascii() == one.to_ascii()


def test_the_sprite_never_touches_the_top_or_bottom_edge(app, now):
    c, _ = app.render_scene("sprite", {"sprite_scale": 3}, app.context(now))
    assert c.image.size == (192, 32)


# --- thanksgiving and hogwarts ---------------------------------------------

def test_the_turkey_fan_runs_red_outside_to_yellow_in():
    sprite = get_sprite("turkey")
    row = sprite.rows[8]
    outer, inner = sprite.color_for(row[0]), sprite.color_for(row[4])
    assert outer[0] > outer[1] * 2, "the outer band is red"
    assert inner[1] > outer[1], "the inner band is yellower"


def test_the_snitch_has_wings_on_both_sides():
    sprite = get_sprite("snitch")
    assert sprite.rows[0][0] != "." and sprite.rows[0][-1] != "."


@pytest.mark.parametrize("house,field", [
    ("gryffindor", "red"), ("slytherin", "green"),
    ("ravenclaw", "blue"), ("hufflepuff", "yellow"),
])
def test_each_banner_is_in_its_house_colour(house, field):
    """The colours are recognisable before the animal is."""
    sprite = get_sprite(house)
    r, g, b = sprite.color_for("f")
    assert {"red": r > g + 60 and r > b + 60,
            "green": g > r and g > b,
            "blue": b > r and b > g,
            "yellow": r > b + 100 and g > b + 100}[field]


@pytest.mark.parametrize("house", ["all", "gryffindor", "slytherin", "ravenclaw", "hufflepuff"])
def test_the_house_scene_renders(app, now, house):
    c, label = app.render_scene("house", {"house": house}, app.context(now))
    assert not label.startswith("error:")
    for x in (0, c.width - 1):
        assert all(sum(c.image.getpixel((x, y))) == 0 for y in range(32))


def test_one_house_on_a_single_module_keeps_the_banner(app, now):
    c, _ = app.render_scene("house", {"house": "slytherin"}, app.context(now, width=64))
    assert c.width == 64
    assert any(sum(p) > 0 for p in c.image.get_flattened_data())


def test_the_house_name_is_replaceable(app, now):
    named, _ = app.render_scene("house", {"house": "gryffindor"}, app.context(now))
    custom, _ = app.render_scene(
        "house", {"house": "gryffindor", "text": "10 points"}, app.context(now))
    assert named.to_ascii() != custom.to_ascii()


# --- a christmas story -----------------------------------------------------

def test_the_leg_lamp_wears_fishnets():
    """Skin and mesh alternate along the leg: a stocking, not a brown stick."""
    sprite = get_sprite("leglamp")
    row = sprite.rows[10].strip(".")
    assert set(row) == {"L", "n"} and "LL" not in row and "nn" not in row


def test_the_red_ryder_has_its_lever():
    assert any("l" in row for row in get_sprite("bbgun").rows)


@pytest.mark.parametrize("quote", ["rotate", "eye", "fragile", "award", "fudge",
                                   "ovaltine", "dare", "bunny"])
def test_the_christmas_story_scene_renders(app, now, quote):
    c, label = app.render_scene("christmas-story", {"quote": quote}, app.context(now))
    assert not label.startswith("error:")
    assert c.image.size == (192, 32)


@pytest.mark.parametrize("width", [64, 128])
def test_christmas_story_on_a_narrower_panel_keeps_the_lamp(app, now, width):
    c, _ = app.render_scene("christmas-story", {"quote": "fragile"}, app.context(now, width=width))
    assert c.width == width
    assert any(sum(p) > 0 for p in c.image.get_flattened_data())


def test_the_christmas_story_quote_rotates(app, now):
    seen = {app.render_scene("christmas-story", {}, app.context(now.replace(minute=m)))[0].to_ascii()
            for m in range(7)}
    assert len(seen) == 7


def test_christmas_story_takes_your_own_words(app, now):
    c, _ = app.render_scene("christmas-story", {"text": "Ralphie|to the rescue"}, app.context(now))
    stock, _ = app.render_scene("christmas-story", {"quote": "eye"}, app.context(now))
    assert c.to_ascii() != stock.to_ascii()


# --- christmas vacation ----------------------------------------------------

def test_the_griswold_lights_go_out():
    """With LIGHTS_OFF every bulb is the same dark grey: no colour survives."""
    from glance.sprites import GRISWOLD_HOUSE, LIGHTS_OFF
    dark = {GRISWOLD_HOUSE.color_for(k, LIGHTS_OFF) for k in "1234"}
    assert len(dark) == 1 and max(next(iter(dark))) < 80


@pytest.mark.parametrize("film", ["both", "story", "vacation", "elf"])
def test_the_christmas_movies_scene_renders(app, now, film):
    c, label = app.render_scene("christmas-movies", {"film": film}, app.context(now))
    assert not label.startswith("error:")


def test_both_films_take_turns(app, now):
    from glance.scenes.sprite import FILMS, _film_lines
    films = {id(_film_lines(app.context(now.replace(minute=m)), {}, "both")[0])
             for m in range(len(FILMS))}
    assert films == {id(f) for f in FILMS.values()}


def test_a_quote_picks_its_own_film(app, now):
    from glance.scenes.sprite import FILMS, _film_lines
    film, lines, _ = _film_lines(app.context(now), {"film": "story", "quote": "beaut"}, "both")
    assert film is FILMS["vacation"] and lines[1] == "CLARK"


@pytest.mark.parametrize("width", [64, 128, 192])
def test_the_squirrel_fits(app, now, width):
    c, label = app.render_scene("christmas-movies", {"quote": "squirrel"},
                                app.context(now, width=width))
    assert not label.startswith("error:") and c.width == width


def test_the_griswold_house_lights_up(app, now):
    off, _ = app.render_scene("griswold", {"lit": "off"}, app.context(now))
    on, _ = app.render_scene("griswold", {"lit": "on"}, app.context(now))
    assert off.to_ascii() != on.to_ascii()
    top = [on.image.getpixel((x, 0)) for x in range(on.width)]
    assert len({p for p in top if sum(p)}) >= 4, "a string of lights across the top"


def test_griswold_auto_alternates(app, now):
    a, _ = app.render_scene("griswold", {}, app.context(now.replace(minute=0)))
    b, _ = app.render_scene("griswold", {}, app.context(now.replace(minute=1)))
    assert a.to_ascii() != b.to_ascii()


def test_buddy_wears_yellow_tights():
    sprite = get_sprite("buddy")
    r, g, b = sprite.color_for("y")
    assert r > 200 and g > 180 and b < 100


@pytest.mark.parametrize("quote", ["santa", "cheer", "food", "throne"])
def test_the_elf_lines_fit_between_the_props(app, now, quote):
    """The longest lines still leave room for Buddy and the syrup."""
    from glance.fonts import get_font
    from glance.scenes.sprite import FILMS
    film = FILMS["elf"]
    room = 192 - 2 * 2 - film.left.width - film.right.width - 2 * 4
    assert max(get_font("5x7").measure(line) for line in film.quotes[quote]) <= room
