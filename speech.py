"""Spoken dates, times and lengths."""
import datetime
import re
from typing import Optional

from chronologia.spoken import spoken_date as _date, spoken_time as _time

# The writer gives these languages the time with its article: "las dos"
ARTICLE_LANGS = ("ca", "es", "gl", "it")

# The spoken times that take the sentences of time_*_other.dialog, as a regular
# expression for the whole time. Romance: the verb is singular ("Es la una y
# diez", "É meio-dia"). Aragonese: the hour comes first only here, "diez d'a
# una" is plural. Basque: the verb is "da" for "ordu bata" (Euskaltzaindia, 35.
# araua) and for the singular noun "zero ordua". Danish, Finnish, Persian and
# Turkish: midnight and noon take no word for "o'clock"
OTHER_SENTENCE = {"an": r"una\b.*",
                  "ca": r"(la una|un quart)\b.*",
                  "da": r"middag",
                  "es": r"(la una|un cuarto para)\b.*",
                  "eu": r".*(ordu bata|zero ordua)",
                  "fa": r"ظهر|نیمه‌شب",
                  "fi": r"keskiyö|keskipäivä",
                  "gl": r"a unha\b.*",
                  "it": r"(l'una|mezzogiorno|mezzanotte)\b.*",
                  "pt": r"(uma|meio-dia|meia-noite|zero hora)\b.*",
                  "tr": r"gece yarısı|öğle"}


def spoken_date(dt: datetime.datetime, lang: str,
                now: Optional[datetime.datetime] = None,
                standalone: bool = False) -> str:
    """The date with its weekday. With ``now``, the day before, the day of and
    the day after ``now`` are "yesterday", "today" and "tomorrow", and a date in
    the year of ``now`` has no year.
    ``standalone`` gives the whole date when the sentence has no word before it."""
    if now and abs((dt.date() - now.date()).days) <= 1:
        return _date(lang, day=dt.day, month=dt.month, year=dt.year, now=now.date())
    year = None if now and dt.year == now.year else dt.year
    return _date(lang, day=dt.day, month=dt.month, year=year,
                 weekday=dt.weekday(), standalone=standalone)


def spoken_day_month(dt: datetime.datetime, lang: str) -> str:
    """The weekday, the day and the month, with no year and no word before it."""
    return _date(lang, day=dt.day, month=dt.month, weekday=dt.weekday(), standalone=True)


def _base(lang: str) -> str:
    return lang.split("-")[0].lower()


def spoken_time(dt: datetime.datetime, lang: str, use_24hour: bool) -> str:
    article = _base(lang) in ARTICLE_LANGS
    if use_24hour:
        return _time(lang, dt.hour, dt.minute, standalone=article)
    return _time(lang, dt.hour, dt.minute, clock="12h", style="phrase",
                 period=True, standalone=article)


def takes_other_sentence(time: str, lang: str) -> bool:
    times = OTHER_SENTENCE.get(_base(lang))
    return times is not None and re.fullmatch(times, time) is not None
