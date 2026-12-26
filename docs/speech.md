# How the skill speaks the time and the date
<!-- agent-hint
covers: which writer speaks each slot (time, date, weekday, month, year, days until), the chronologia reader, the writer for each locale
source: speech.py, __init__.py (get_spoken_time, handle_query_date, handle_weekday, handle_current_day), test/end2end/spoken_pin_rows.py
generated: no
verify: python docs/check_examples.py
see: settings.md, testing.md
-->

The skill reads the date in a request with chronologia. It writes the time, the date, the year and the number of days with the functions in `speech.py`, and each other spoken value with an `ovos_date_parser.nice_*` function. With the clock frozen at Wednesday 4 March 2026, 14:35, Europe/Lisbon, and a 12-hour session, the en-US skill fills the slots like this with chronologia 0.74.0a1:

```text
"what time is it"                          -> time     = twenty-five to three in the afternoon
"what's the date today"                    -> date     = Wednesday, March fourth twenty twenty-six
"what day of the week is it"               -> weekday  = Wednesday
"what day of the week is march twentieth"  -> weekday  = Friday
"what month is it"                         -> month    = March
"what year is it"                          -> year     = twenty twenty-six
"how many days until march twentieth"      -> num_days = sixteen days
```

`test/end2end/test_spoken_writers.py` checks the spoken values in en-US, pt-PT, pt-BR, es-ES, fr-FR, it-IT, de-DE, nl-NL and da-DK.

## The writer for each slot

| Function | Slot | Dialog |
| :--- | :--- | :--- |
| `spoken_time` | `{time}` | `time_current`, `time_future` |
| `spoken_date` | `{date}`, `{from_date}`, `{to_date}` | `date`, `date_relative_future`, `date_relative_past`, `days_between`, the weekday dialogs |
| `spoken_day_month` | `{saturday_date}`, `{sunday_date}` | `date_future_weekend`, `date_last_weekend` |
| `nice_weekday` | `{weekday}` | `weekday_current`, `weekday_at_date_future`, `weekday_at_date_past` |
| `nice_month` | `{month}` | `month_current` |
| `spoken_year` | `{year}` | `year_current` |
| `spoken_days` | `{num_days}` | `date_relative_future`, `date_relative_past`, `days_between` |
| `nice_day` | `{day}` | `day_current` |

`handle_current_day` uses `spoken_date`. When `nice_date` has no date format for the language, it raises `KeyError` or `NotImplementedError`, and the skill speaks `day_current` with `nice_day`.

`spoken_day_month` gives the weekday, the day and the month with no year. The `nice_date` fallback keeps the first two parts of the `nice_date` text, split at ", ".

## The time

`get_spoken_time` calls `spoken_time`. The session `time_format` selects the clock (see [settings.md](settings.md)):

| `time_format` | Spoken | Shown |
| :--- | :--- | :--- |
| `full` | fourteen thirty-five | 14:35 |
| `half`, or any other value | twenty-five to three in the afternoon | 2:35 PM |

Catalan, Galician, Italian and Spanish take the time with its article, "las dos". The writer gives it with `standalone=True`.

Some languages have a second set of sentences, `time_current_other.dialog` and `time_future_other.dialog`. `OTHER_SENTENCE` in `speech.py` holds one regular expression for each language. A spoken time that matches it takes the second set:

| Language | Times | Other sentence |
| :--- | :--- | :--- |
| Aragonese | the times that start with "una" | "ye la", not "son las" |
| Basque | one o'clock, and 00:00 on the 24-hour clock | the verb is "da", not "dira" |
| Catalan | the times that start with "la una" or "un quart" | "és", not "són" |
| Danish | noon on the 12-hour clock | no "klokken" |
| Finnish | midnight and noon on the 12-hour clock | no "kello" |
| Galician | the times that start with "a unha" | "é", not "son" |
| Italian | the times that start with "l'una", "mezzogiorno" or "mezzanotte" | "è", not "sono" |
| Persian | midnight and noon on the 12-hour clock | no "ساعت" |
| Portuguese | the times that start with "uma", "meio-dia" or "meia-noite", and "zero hora" in Brazil | "é", not "são" |
| Spanish | the times that start with "la una" or "un cuarto para" | "es", not "son" |
| Turkish | midnight and noon on the 12-hour clock | no "saat" |

In the 12-hour form, the skill replaces "AM" with "A.M." in the spoken text.

## The reader

The skill imports `extract_candidates`, `extract_duration` and `extract_timespan` from chronologia. They find the date or the length of time in a request ("in two hours", "march twentieth"). 

## The writer for each locale

`spoken_time`, `spoken_date`, `spoken_day_month` and `spoken_year` call the chronologia writer when `chronologia.spoken.writes(lang)` is true. For each other locale, and when chronologia raises `UnsupportedForm`, they call `nice_time`, `nice_date` or `nice_year`. This command prints the locales that the installed chronologia writes:

```bash
python -c 'import os; from chronologia.spoken import writes; print([l for l in sorted(os.listdir("locale")) if writes(l)])'
```

A date with a reference day always goes to `nice_date`, which says "today" or "tomorrow" and drops the year that the date shares with the reference day. Each day count (`{num_days}`) uses `spoken_days`, which calls `nice_duration` for each language except Aragonese.

The 12- or 24-hour clock comes from the session `time_format`.

---
[← Prev](usage.md) · [Home](index.md) · [Next →](settings.md)
