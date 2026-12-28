"""The dates that a screen shows, in the format of the language."""
import datetime
from typing import Tuple

from chronologia.spoken import UnsupportedForm, spoken_date
from chronologia.written import written_date


def display_date(dt: datetime.datetime, lang: str, order: str) -> str:
    """The date in digits. Aragonese has no written date, so it gets the ISO date."""
    try:
        return written_date(lang, day=dt.day, month=dt.month, year=dt.year, order=order)
    except UnsupportedForm:
        return dt.date().isoformat()


def date_page(dt: datetime.datetime, lang: str, order: str) -> Tuple[str, str, str]:
    """The weekday, the month, and the day with the month.

    Aragonese has no written names, so it gets the spoken ones."""
    day_month = {"day": dt.day, "month": dt.month}
    try:
        weekday = written_date(lang, weekday=dt.weekday(), width="long")
        month = written_date(lang, month=dt.month, width="long")
    except UnsupportedForm:
        return (spoken_date(lang, weekday=dt.weekday()), spoken_date(lang, month=dt.month),
                spoken_date(lang, **day_month))
    try:
        return weekday, month, written_date(lang, order=order, width="long", **day_month)
    except UnsupportedForm:  # the language has one order only for a date with names
        return weekday, month, written_date(lang, width="long", **day_month)
