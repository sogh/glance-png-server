"""Three columns of what is coming next.

192 divides into three 64px columns, which is exactly one physical LED module
each -- the layout lands on the hardware's own seams.

Days are packed greedily. A day fills its column; if it has more events than
fit, it spills into the next one and pushes the following day along. So the
best case is three days of a few events each, and the worst case is one busy
day occupying all three columns, which is the right thing to show when that is
what the day looks like.
"""

from __future__ import annotations

from datetime import date, datetime, time, timedelta
from typing import Any

from ..canvas import Canvas
from ..fonts import get_font
from ..palette import dim
from ..sources.holidays import Holiday, holidays_between
from ..sprites import Sprite, draw_sprite, get_sprite
from .agenda import day_label
from .base import Param, RenderContext, register

ROWS_PER_COLUMN = 4
FIRST_ROW_Y = 7
ROW_STEP = 6
HEADER_Y = 0
RULE_Y = 5


def allocate_rows(needs: list[int], total: int = ROWS_PER_COLUMN) -> list[int]:
    """Hand out spare rows to the titles that want them.

    Every event gets one row. Whatever is left over goes to events whose
    titles are still truncated, most-starved first — but only what is spare,
    so wrapping can never push an event off the column. A column of four
    events wraps nothing; a column of two can give both a second line.
    """
    lines = [1] * len(needs)
    spare = total - len(needs)
    while spare > 0:
        hungry = [i for i, want in enumerate(needs) if lines[i] < want]
        if not hungry:
            break
        pick = max(hungry, key=lambda i: needs[i] - lines[i])
        lines[pick] += 1
        spare -= 1
    return lines


def compact_time(when: datetime, all_day: bool, hour24: bool = False) -> str:
    """As short as it can be without becoming ambiguous.

    On the hour drops the minutes -- "9a" rather than "9:00a" -- which buys
    ten pixels of title on half the rows, and a 64px column has no pixels to
    spare.
    """
    if all_day:
        return "ALL"
    if hour24:
        return when.strftime("%H:%M") if when.minute else when.strftime("%H")
    hour = when.hour % 12 or 12
    suffix = "a" if when.hour < 12 else "p"
    return f"{hour}{suffix}" if when.minute == 0 else f"{hour}:{when.minute:02d}{suffix}"


def group_by_day(events) -> list[tuple[date, list]]:
    days: dict[date, list] = {}
    for event in events:
        days.setdefault(event.start.date(), []).append(event)
    return [(d, days[d]) for d in sorted(days)]


def plan(days: list[tuple[date, list]], columns: int,
         rows: int = ROWS_PER_COLUMN) -> list[dict[str, Any]]:
    """Assign days to columns, letting a busy day take more than one.

    Returns one entry per column: which day it belongs to, which slice of that
    day's events it carries, whether it continues a previous column, and how
    many events had to be dropped.
    """
    out: list[dict[str, Any]] = []
    used = 0
    for day, events in days:
        if used >= columns:
            break
        wanted = max(1, -(-len(events) // rows))          # ceil
        available = columns - used
        taken = min(wanted, available)
        for index in range(taken):
            chunk = events[index * rows:(index + 1) * rows]
            last = index == taken - 1
            dropped = len(events) - taken * rows if last else 0
            out.append({
                "day": day,
                "events": chunk,
                "continued": index > 0,
                "dropped": max(0, dropped),
            })
        used += taken
    return out


def _events(ctx: RenderContext, params: dict[str, Any]):
    window = int(params.get("lookahead_days", 14))
    if ctx.calendars:
        events = ctx.calendars.upcoming(ctx.now, names=params.get("calendar"),
                                        lookahead_days=window)
    elif ctx.calendar is not None:
        events = ctx.calendar.upcoming(ctx.now, lookahead_days=window)
    else:
        return []

    # `from_days` skips whole calendar days rather than whole event-groups.
    # Skipping groups would be unpredictable: a single busy day can fill every
    # column, so "skip 3 days of events" could silently skip past a week.
    skip = int(params.get("from_days", 0))
    if skip > 0:
        first = ctx.today + timedelta(days=skip)
        events = [e for e in events if e.start.date() >= first]
    return events


def _holidays(ctx: RenderContext, params: dict[str, Any]) -> dict[date, Holiday]:
    """Holidays landing in the window the panel looks at, by day."""
    if not params.get("holidays", True) or not ctx.holidays:
        return {}
    first = ctx.today + timedelta(days=int(params.get("from_days", 0)))
    last = ctx.today + timedelta(days=int(params.get("lookahead_days", 14)))
    out: dict[date, Holiday] = {}
    for day, holiday in holidays_between(ctx.holidays, first, last):
        out.setdefault(day, holiday)
    return out


def _available(ctx: RenderContext, params: dict[str, Any]) -> bool:
    return (bool(params.get("always")) or bool(_events(ctx, params))
            or bool(_holidays(ctx, params)))


def _with_holidays(events, holidays: dict[date, Holiday]) -> list[tuple[date, list]]:
    """Days to show: every day with events, and every holiday, events or not.

    A holiday with nothing booked is exactly the day that would otherwise
    vanish from the calendar. An all-day event that is the holiday itself --
    "Christmas Day" from a holidays feed -- is dropped, since the column
    already says so.
    """
    def is_the_holiday(event) -> bool:
        holiday = holidays.get(event.start.date())
        return bool(holiday and event.all_day
                    and holiday.name.lower().rstrip("'s") in event.summary.lower())

    days = dict(group_by_day([e for e in events if not is_the_holiday(e)]))
    for day in holidays:
        days.setdefault(day, [])
    return [(d, days[d]) for d in sorted(days)]


def holiday_scene(holiday: Holiday, room: int) -> list[Sprite]:
    """The holiday's sprites that fit across `room`, dropped from the ends
    inward so the middle of the arrangement -- usually the point -- survives."""
    sprites = [s for s in (get_sprite(n) for n in holiday.sprites) if s is not None]
    while sprites and sum(s.width for s in sprites) + 2 * (len(sprites) - 1) > room:
        sprites.pop(0 if len(sprites) % 2 == 0 else -1)
    return sprites


@register("columns", available=_available,
          description="Three columns of upcoming events, packed by day",
          params=[
              Param("calendar", "select", None, options="@calendars",
                    help="Which feed, or blank for all"),
              Param("columns", "number", 3, minimum=1, maximum=6,
                    help="How many day columns across the strip"),
              Param("skip_columns", "number", 0, minimum=0, maximum=9,
                    help="Start this many columns in. Pair two panels with 0 "
                         "and 3 and they run continuously, whatever the packing."),
              Param("days", "number", None, minimum=1, maximum=12,
                    help="Distinct days to consider; defaults to the column count"),
              Param("hour24", "bool", False, help="24-hour clock"),
              Param("wrap", "bool", True,
                    help="Let a long title use a second row, but only when "
                         "no event would be pushed off the column"),
              Param("accent", "color", "amber", options="@colors"),
              Param("time_color", "color", None, options="@colors",
                    help="The time, drawn apart from the title; defaults to "
                         "the accent"),
              Param("from_days", "number", 0, minimum=0, maximum=30,
                    help="Start this many days ahead. 0 is today; 3 skips the "
                         "near term a companion panel already covers."),
              Param("lookahead_days", "number", 14, minimum=1, maximum=90,
                    help="How far ahead to look for events"),
              Param("holidays", "bool", True,
                    help="Give each holiday its own column, named and decorated, "
                         "even with nothing booked"),
          ])
def render_columns(ctx: RenderContext, params: dict[str, Any]) -> Canvas:
    c = ctx.canvas()
    c.clear(params.get("background", "black"))
    small = get_font("3x5")
    accent = params.get("accent", "amber")
    # The time gets its own colour so the eye can separate "when" from "what"
    # without reading either. Previously both came out white: the stamp took
    # the calendar's configured colour, which is white, and the title was
    # hardcoded to it -- so the one field that was meant to stand apart did
    # not, and a #tag tinted the clock instead of the event.
    time_colour = params.get("time_color") or accent
    hour24 = bool(params.get("hour24", False))

    count = max(1, int(params.get("columns", 3)))
    width = c.width // count
    wrap = bool(params.get("wrap", True))

    # Skipping *columns* rather than days is what makes two panels continuous:
    # one shows columns 1-3 and the other 4-6, so they never overlap and never
    # leave a gap, however the days happen to pack. Skipping calendar days
    # cannot do that -- whether the near view spilled is exactly what decides
    # where the far view should start.
    skip = max(0, int(params.get("skip_columns", 0)))
    total = skip + count

    events = _events(ctx, params)
    holidays = _holidays(ctx, params)
    if not events and not holidays:
        ahead = int(params.get("from_days", 0))
        message = (f"nothing after {ahead} days" if ahead else "nothing scheduled")
        c.centered(str(params.get("empty", message)), "dim", small,
                   max_width=c.width - 4)
        return c

    # Each column can be a different day, so consider at least as many days as
    # there are columns to fill.
    day_limit = max(1, int(params.get("days", total)))
    days = _with_holidays(events, holidays)[:day_limit]
    layout = plan(days, total)[skip:]

    if not layout:
        c.centered(str(params.get("empty", "nothing further")), "dim", small,
                   max_width=c.width - 4)
        return c

    for index, column in enumerate(layout):
        x = index * width
        inner = width - 3

        if index:
            c.vline(x - 1, 2, c.height - 4, dim(accent, 0.25))

        when = datetime.combine(column["day"], time(), tzinfo=ctx.now.tzinfo)
        label = day_label(when, ctx.now)
        holiday = holidays.get(column["day"])
        if holiday is not None:
            _holiday_header(c, x, inner, label, holiday, small, accent,
                            quiet=column["continued"])
        elif column["continued"]:
            # A continuation is the same day, said quietly so the eye does not
            # read it as a new one.
            c.text(x + 1, HEADER_Y, label, dim(accent, 0.4), small, max_width=inner)
        else:
            c.text(x + 1, HEADER_Y, label, accent, small, max_width=inner)
        if holiday is None:
            c.hline(x + 1, RULE_Y, inner, dim(accent, 0.3))

        if holiday is not None and not column["events"]:
            _holiday_body(c, x, width, holiday)
            if holiday.sprites:
                # The panel has dressed itself for the day: the seasonal
                # layer may snow on it, but more sprites would crowd it.
                c.festive = "ambient"
            continue

        # The "+N" badge shares the last row with a title, so its width has to
        # come out of that title's budget -- otherwise it simply draws over it.
        badge = ""
        if column["dropped"] > 0 and len(column["events"]) >= ROWS_PER_COLUMN:
            badge = f"+{column['dropped']}"
        badge_w = small.measure(badge) + 3 if badge else 0

        shown = column["events"][:ROWS_PER_COLUMN]

        # Work out each title's width first: the wrap budget depends on how
        # wide its own time stamp is.
        stamps = [compact_time(e.start, e.all_day, hour24) for e in shown]
        title_xs = [x + 1 + small.measure(st) + 3 for st in stamps]
        budgets = [x + width - tx - 2 for tx in title_xs]

        if wrap:
            needs = [len(small.wrap(e.summary, budgets[i])) for i, e in enumerate(shown)]
        else:
            needs = [1] * len(shown)
        allowance = allocate_rows(needs)

        row = 0
        for index, event in enumerate(shown):
            y = FIRST_ROW_Y + row * ROW_STEP
            stamp_colour = "green" if event.is_now(ctx.now) else time_colour
            c.text(x + 1, y, stamps[index], stamp_colour, small)

            # The badge shares the final row, so its width comes out of that
            # title's budget rather than being drawn over it.
            last_row = row + allowance[index] - 1
            budget = budgets[index]
            lines = (small.wrap(event.summary, budget)[:allowance[index]]
                     if allowance[index] > 1 else
                     [small.truncate(event.summary, budget)])

            title_colour = (dim("white", 0.55) if event.style.dim
                            else event.style.color or "white")
            for offset, line in enumerate(lines):
                reserve = badge_w if (badge and row + offset == ROWS_PER_COLUMN - 1) else 0
                c.text(title_xs[index], y + offset * ROW_STEP, line,
                       title_colour, small, max_width=budget - reserve)
            row += allowance[index]

        if badge:
            # Say how many did not fit rather than silently dropping the day.
            c.text(x + width - 2, FIRST_ROW_Y + (ROWS_PER_COLUMN - 1) * ROW_STEP,
                   badge, dim(accent, 0.75), small, "right")

        if holiday is not None and not badge:
            # A busy holiday still gets a token of itself, in whatever room
            # the events leave below them.
            top = FIRST_ROW_Y + row * ROW_STEP
            fits = [s for s in holiday_scene(holiday, inner)
                    if s.height <= c.height - top and s.width <= inner]
            if fits:
                pick = max(fits, key=lambda s: s.height)
                draw_sprite(c, pick, x + (width - pick.width) // 2, c.height - pick.height)
    return c


def _holiday_header(c: Canvas, x: int, inner: int, label: str, holiday: Holiday,
                    small, accent: str, quiet: bool) -> None:
    """"FRI CHRISTMAS": the day in the panel's accent, the holiday in its own
    colour, and the rule beneath in the holiday's accent at full strength --
    the one column on the panel whose rule is not dimmed."""
    name = (holiday.short or holiday.name).upper()
    fade = 0.4 if quiet else 1.0
    gap = 3
    if small.measure(label) + gap + small.measure(name) <= inner:
        c.text(x + 1, HEADER_Y, label, dim(accent, fade), small)
        c.text(x + 1 + small.measure(label) + gap, HEADER_Y, name,
               dim(holiday.color, fade), small)
    else:
        # No room for both: the holiday says which day it is.
        c.text(x + 1, HEADER_Y, name, dim(holiday.color, fade), small, max_width=inner)
    c.hline(x + 1, RULE_Y, inner, dim(holiday.accent, fade))


def _holiday_body(c: Canvas, x: int, width: int, holiday: Holiday) -> None:
    """A day with nothing booked but the holiday: its little scene, standing
    on the bottom of the panel. With no art for it, its name, large."""
    room = width - 4
    sprites = holiday_scene(holiday, room)
    if sprites:
        gap = 2
        total = sum(s.width for s in sprites) + gap * (len(sprites) - 1)
        sx = x + (width - total) // 2
        for sprite in sprites:
            draw_sprite(c, sprite, sx, c.height - min(sprite.height, c.height - FIRST_ROW_Y))
            sx += sprite.width + gap
        return

    big = get_font("5x7")
    words = (holiday.short or holiday.name).upper().split()
    lines = big.wrap(" ".join(words), room)
    if len(lines) > 3 or any(big.measure(line) > room for line in lines):
        big = get_font("3x5")
        lines = big.wrap(" ".join(words), room)[:4]
    block = len(lines) * (big.height + 2) - 2
    y = FIRST_ROW_Y + (c.height - FIRST_ROW_Y - block) // 2
    for line in lines:
        c.text(x + (width - big.measure(line)) // 2, y, line, holiday.color, big)
        y += big.height + 2
