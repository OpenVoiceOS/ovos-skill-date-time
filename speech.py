"""Spoken dates, times and years: the chronologia writer where it writes the
language, ovos-date-parser for every other language and for relative dates."""
import datetime
import re
from typing import Optional

from chronologia.spoken import UnsupportedForm, spoken_date as _date, \
    spoken_time as _time, spoken_year as _year, writes
from ovos_date_parser import nice_date, nice_duration, nice_time, nice_year

# "one day", "days" for a language with no duration writer: Aragonese, as in
# "en 3 días" of locale/an/date.entity
DAY_NOUN = {"an": ("día", "días")}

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
    """The date with its weekday. With ``now``, ovos-date-parser speaks
    "today", "tomorrow" and drops the year it shares with ``now``.
    ``standalone`` gives the whole date when the sentence has no word before it."""
    if now is None and writes(lang):
        try:
            return _date(lang, day=dt.day, month=dt.month, year=dt.year,
                         weekday=dt.weekday(), standalone=standalone)
        except UnsupportedForm:
            pass
    return nice_date(dt, lang=lang, now=now)


def spoken_day_month(dt: datetime.datetime, lang: str) -> str:
    """The weekday, the day and the month, with no year."""
    if writes(lang):
        try:
            return _date(lang, day=dt.day, month=dt.month,
                         weekday=dt.weekday())
        except UnsupportedForm:
            pass
    return ', '.join(nice_date(dt, lang=lang).split(', ')[:2])


def _base(lang: str) -> str:
    return lang.split("-")[0].lower()


def spoken_time(dt: datetime.datetime, lang: str, use_24hour: bool) -> str:
    if writes(lang):
        article = _base(lang) in ARTICLE_LANGS
        try:
            if use_24hour:
                return _time(lang, dt.hour, dt.minute, standalone=article)
            return _time(lang, dt.hour, dt.minute, clock="12h",
                         style="phrase", period=True, standalone=article)
        except UnsupportedForm:
            pass
    return nice_time(dt, lang=lang, speech=True, use_24hour=use_24hour,
                     use_ampm=not use_24hour)


def takes_other_sentence(time: str, lang: str) -> bool:
    times = OTHER_SENTENCE.get(_base(lang))
    return times is not None and re.fullmatch(times, time) is not None


def spoken_year(dt: datetime.datetime, lang: str) -> str:
    if writes(lang):
        try:
            return _year(lang, dt.year)
        except UnsupportedForm:
            pass
    return nice_year(dt, lang=lang)


def spoken_days(count: int, lang: str) -> str:
    """A number of days, for example "sixteen days"."""
    noun = DAY_NOUN.get(_base(lang))
    if noun:
        return f"{count} {noun[count != 1]}"
    return nice_duration(count * 86400, lang=lang).strip()
