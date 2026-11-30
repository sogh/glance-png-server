"""The Christmas layer: when it runs, and that it never draws over content."""

from __future__ import annotations

from datetime import date, datetime

import pytest

from glance import layers
from glance.canvas import Canvas
from glance.carousel import matches_when
from glance.runtime import GlanceApp

from zoneinfo import ZoneInfo

TZ = ZoneInfo("America/Los_Angeles")


@pytest.mark.parametrize("day, inside", [
    (date(2026, 11, 26), False),     # Thanksgiving itself
    (date(2026, 11, 27), True),      # the day after
    (date(2026, 12, 25), True),
    (date(2026, 12, 29), True),
    (date(2026, 12, 30), False),     # New Year takes over
    (date(2026, 12, 31), False),
    (date(2027, 1, 1), False),
    (date(2025, 11, 27), False),     # Thanksgiving 2025 was the 27th
    (date(2025, 11, 28), True),
    (date(2026, 7, 4), False),
])
def test_christmas_runs_from_black_friday_to_the_29th(day, inside):
    assert layers.christmas_season(day) is inside


def _lit(canvas: Canvas) -> list[bool]:
    return [max(p) >= layers.DARK for p in canvas.image.getdata()]


def _panel(*rects: tuple[int, int, int, int]) -> Canvas:
    c = Canvas(192)
    c.clear("black")
    for x, y, w, h in rects:
        c.fill_rect(x, y, w, h, "white")
    return c


@pytest.mark.parametrize("rects", [
    [(70, 6, 52, 20)],                           # a word in the middle
    [(10, 2, 20, 6), (60, 10, 70, 14)],          # a corner label and a word
    [(0, 0, 192, 7), (4, 10, 80, 7)],            # a header bar and a line
    [(8, 2, 176, 28)],                           # nearly full
])
def test_content_is_never_drawn_over(rects):
    c = _panel(*rects)
    before = list(c.image.getdata())
    for day in (date(2026, 11, 27), date(2026, 12, 9), date(2026, 12, 25)):
        out = c.image.copy()
        canvas = Canvas(192)
        canvas.image = out
        layers.christmas(canvas, "test", day)
        after = list(canvas.image.getdata())
        for i, was in enumerate(before):
            if max(was) >= layers.DARK:
                assert after[i] == was, f"content pixel {i} changed on {day}"


def test_a_word_in_the_middle_gets_a_pair_beside_it():
    c = _panel((70, 6, 52, 20))
    assert layers.christmas(c, "word", date(2026, 12, 1)) == "sprites"
    lit = _lit(c)
    left = any(lit[y * 192 + x] for y in range(32) for x in range(0, 68))
    right = any(lit[y * 192 + x] for y in range(32) for x in range(124, 192))
    assert left and right


def test_nothing_is_drawn_against_the_edges():
    c = _panel((40, 4, 112, 24))
    layers.christmas(c, "edges", date(2026, 12, 1))
    lit = _lit(c)
    for y in range(32):
        for x in list(range(layers.EDGE)) + list(range(192 - layers.EDGE, 192)):
            assert not lit[y * 192 + x]


def test_a_full_sky_gets_snow():
    c = Canvas(192)
    for y in range(32):
        c.fill_rect(0, y, 192, 1, (60 + y * 3, 110 + y * 2, 200))
    assert layers.christmas(c, "sky", date(2026, 12, 1)) == "snow"


def test_the_same_panel_looks_the_same_all_day():
    a, b = _panel((70, 6, 52, 20)), _panel((70, 6, 52, 20))
    layers.christmas(a, "same", date(2026, 12, 3))
    layers.christmas(b, "same", date(2026, 12, 3))
    assert list(a.image.getdata()) == list(b.image.getdata())


def test_a_scene_that_dressed_itself_is_left_alone():
    c = _panel((70, 6, 52, 20))
    c.festive = True
    before = list(c.image.getdata())
    assert layers.christmas(c, "own", date(2026, 12, 3)) == "own"
    assert list(c.image.getdata()) == before


@pytest.mark.parametrize("day, inside", [
    (date(2026, 12, 29), False),
    (date(2026, 12, 30), True),
    (date(2026, 12, 31), True),
    (date(2027, 1, 1), True),        # New Year's Day
    (date(2027, 1, 2), False),
    (date(2026, 6, 30), False),
])
def test_new_year_runs_from_the_30th_through_new_years_day(day, inside):
    assert layers.new_year_season(day) is inside


def test_the_seasons_never_overlap_and_leave_no_gap():
    """Every day from Black Friday to New Year's Day has exactly one theme."""
    from datetime import timedelta
    day = date(2026, 11, 27)
    while day <= date(2027, 1, 1):
        assert layers.christmas_season(day) + layers.new_year_season(day) == 1, day
        day += timedelta(days=1)


def test_new_year_has_confetti_not_snow():
    c = Canvas(192)
    for y in range(32):
        c.fill_rect(0, y, 192, 1, (20, 30, 90 + y * 3))
    assert layers.new_year(c, "sky", date(2026, 12, 31)) == "confetti"
    colours = set(c.image.getdata())
    assert any(p in colours for p in layers.CONFETTI)


@pytest.mark.parametrize("day", [date(2026, 12, 30), date(2027, 1, 1)])
def test_new_year_never_draws_over_content(day):
    c = _panel((70, 6, 52, 20))
    before = list(c.image.getdata())
    layers.new_year(c, "word", day)
    after = list(c.image.getdata())
    assert all(after[i] == p for i, p in enumerate(before) if max(p) >= layers.DARK)


def test_layers_can_be_switched_off():
    on = {"christmas": True, "newyear": True}
    off = {"christmas": False, "newyear": False}
    assert layers.enabled({}) == on
    assert layers.enabled({"layers": False}) == off
    assert layers.enabled({"layers": True}) == on
    assert layers.enabled({"layers": {"christmas": False}}) == {"christmas": False,
                                                                "newyear": True}


def test_season_in_a_when_condition():
    when = {"season": "christmas"}
    assert matches_when(when, datetime(2026, 12, 2, 9, 0, tzinfo=TZ))
    assert not matches_when(when, datetime(2026, 11, 20, 9, 0, tzinfo=TZ))
    assert not matches_when(when, datetime(2026, 12, 30, 9, 0, tzinfo=TZ))
    assert matches_when({"season": "newyear"}, datetime(2026, 12, 30, 9, 0, tzinfo=TZ))


@pytest.fixture
def festive_app(project) -> GlanceApp:
    path = project / "config" / "settings.yaml"
    path.write_text(path.read_text().replace("layers: false", "layers: true"))
    app = GlanceApp.from_config(path)
    app.brightness.level_at = lambda _now: 1.0
    return app


def test_the_app_decorates_in_season_and_not_out_of_it(festive_app):
    clock = {"hour24": True, "date": False}
    def render(when):
        ctx = festive_app.context(when)
        canvas, _ = festive_app.render_scene("clock", clock, ctx)
        return list(canvas.image.getdata())

    september = render(datetime(2026, 9, 8, 9, 0, tzinfo=TZ))
    december = render(datetime(2026, 12, 8, 9, 0, tzinfo=TZ))
    january = render(datetime(2027, 1, 8, 9, 0, tzinfo=TZ))
    assert september == january, "out of season the clock is untouched"
    assert december != september, "in season something festive was added"


def test_the_santa_countdown(festive_app):
    params = {"date": "12-25", "label": "santa", "motif": "christmas",
              "color": "red", "gradient_to": "green", "today_text": "ho ho ho"}
    ctx = festive_app.context(datetime(2026, 11, 29, 9, 0, tzinfo=TZ))
    canvas, label = festive_app.render_scene("countdown", params, ctx)
    assert label == "countdown"
    assert canvas.festive, "the countdown dresses itself; the layer stands down"


def test_the_tableau_gets_snow_and_nothing_else(festive_app):
    ctx = festive_app.context(datetime(2026, 12, 5, 12, 0, tzinfo=TZ))
    plain = festive_app.render_scene("tableau", {}, festive_app.context(
        datetime(2026, 9, 5, 12, 0, tzinfo=TZ)))[0]
    snowy = festive_app.render_scene("tableau", {}, ctx)[0]
    before, after = list(plain.image.getdata()), list(snowy.image.getdata())
    changed = [i for i, (a, b) in enumerate(zip(before, after)) if a != b]
    assert changed, "it snows on the tableau in season"
    assert all(max(before[i]) < layers.DARK for i in changed), "only onto blank"
    assert all(after[i] in (layers._FLAKE, layers._FLAKE_DIM) for i in changed)


def test_a_narrow_tableau_keeps_its_middle(festive_app):
    ctx = festive_app.context(datetime(2026, 9, 5, 12, 0, tzinfo=TZ), width=64)
    canvas, label = festive_app.render_scene("tableau", {}, ctx)
    assert label == "tableau"
    # The Santa hat is the middle of the default arrangement and survives.
    fold = (0x9c, 0x14, 0x14)        # the hat's darker red; nothing else uses it
    assert fold in set(canvas.image.getdata())


def test_the_new_year_countdown_names_the_year(festive_app):
    """{year} draws exactly what typing the year out would."""
    templated = {"date": "01-01", "label": "{year}", "motif": "newyear",
                 "today_text": "HAPPY {year}"}
    literal = {"date": "01-01", "label": "2027", "motif": "newyear",
               "today_text": "HAPPY 2027"}
    for when in (datetime(2026, 12, 31, 9, 0, tzinfo=TZ), datetime(2027, 1, 1, 9, 0, tzinfo=TZ)):
        ctx = festive_app.context(when)
        a, _ = festive_app.render_scene("countdown", templated, ctx)
        b, _ = festive_app.render_scene("countdown", literal, ctx)
        assert list(a.image.getdata()) == list(b.image.getdata())
        assert a.festive


def test_a_tableau_can_hang_sprites_from_the_top(festive_app):
    ctx = festive_app.context(datetime(2026, 9, 5, 12, 0, tzinfo=TZ))
    canvas, _ = festive_app.render_scene("tableau", {"sprites": "firework^,champagne"}, ctx)
    lit = [y for y in range(32) for x in range(192) if max(canvas.image.getpixel((x, y))) >= 24]
    assert min(lit) <= 2, "the firework hangs at the top"
    assert max(lit) == 31, "the glass stands on the floor"
