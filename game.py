"""Timeline Tangle game logic (no UI). Same rules as the Flask version."""
import hashlib
from datetime import datetime, timezone, date

from events import EVENTS

LAUNCH = date(2026, 1, 1)  # puzzle #1
POINTS = {"in_place": 100, "perfect_bonus": 250, "jackpot": 500, "within5": 150, "within10": 75, "miss": -50}


def today_utc() -> date:
    # Everyone's "day" is the UTC day, so every player gets the same puzzle.
    return datetime.now(timezone.utc).date()


def puzzle_number(day: date) -> int:
    return (day - LAUNCH).days + 1


def _h(*parts) -> int:
    return int(hashlib.sha256(":".join(map(str, parts)).encode()).hexdigest(), 16)


def daily_ids(day: date):
    """Pure function of the date: rank events by hash(day, title), then take the first
    five whose YEAR is not already used, so no two share a year."""
    ranked = sorted(range(len(EVENTS)), key=lambda i: _h("pick", day.isoformat(), EVENTS[i][0]))
    chosen, years = [], set()
    for i in ranked:
        if EVENTS[i][1] not in years:
            years.add(EVENTS[i][1])
            chosen.append(i)
            if len(chosen) == 5:
                break
    return chosen


def display_order(day: date, ids):
    shuffled = sorted(ids, key=lambda i: _h("shuffle", day.isoformat(), EVENTS[i][0]))
    if [EVENTS[i][1] for i in shuffled] == sorted(EVENTS[i][1] for i in ids):
        shuffled.reverse()  # never hand out an already-solved puzzle
    return shuffled


def parse_guess(raw):
    try:
        g = int(str(raw).strip())
    except ValueError:
        return None
    return g if -5000 <= g <= 3000 else None


def score(day: date, order, guesses):
    """order: list of 5 event ids (oldest to newest as the player placed them).
    guesses: {event_id: raw year text}. Returns a result dict."""
    todays = daily_ids(day)
    assert sorted(order) == sorted(todays)
    true_years = sorted(EVENTS[i][1] for i in todays)
    results, total, correct = [], 0, 0
    for pos, i in enumerate(order):
        title, year, shown = EVENTS[i]
        in_place = true_years[pos] == year  # ties in year count as correct
        pts = POINTS["in_place"] if in_place else 0
        correct += in_place
        guess = parse_guess(guesses.get(i, ""))
        label = gpts = None
        if guess is not None:
            diff = abs(guess - year)
            if diff == 0:
                gpts, label = POINTS["jackpot"], "JACKPOT"
            elif diff <= 5:
                gpts, label = POINTS["within5"], "Within 5 years"
            elif diff <= 10:
                gpts, label = POINTS["within10"], "Within 10 years"
            else:
                gpts, label = POINTS["miss"], "Off by %d years" % diff
            pts += gpts
        total += pts
        results.append(dict(id=i, title=title, year=year, date=shown, in_place=in_place,
                            guess=guess, guess_label=label, guess_points=gpts, points=pts))
    perfect = correct == 5
    if perfect:
        total += POINTS["perfect_bonus"]
    truth = sorted(todays, key=lambda i: EVENTS[i][1])
    return dict(number=puzzle_number(day), score=max(total, 0), correct=correct, perfect=perfect,
                results=results, timeline=[dict(title=EVENTS[i][0], date=EVENTS[i][2]) for i in truth])
