# How the skill speaks the time and the date
<!-- agent-hint
covers: which writer speaks each slot (time, date, weekday, month, year, days until), the chronologia reader, the writer for each locale
source: speech.py, screen.py, __init__.py (get_spoken_time, handle_query_date, handle_weekday, handle_current_day), test/end2end/spoken_pin_rows.py
generated: no
verify: python docs/check_examples.py
see: settings.md, testing.md
-->

The skill reads the date in a request with chronologia. It speaks each value with `chronologia.spoken` and shows each date and time with `chronologia.written`. With the clock frozen at Wednesday 4 March 2026, 14:35, Europe/Lisbon, and a 12-hour session, the en-US skill fills the slots like this:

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
| `speech.spoken_time` | `{time}` | `time_current`, `time_future` |
| `speech.spoken_date` | `{date}`, `{from_date}`, `{to_date}` | `date`, `date_relative_future`, `date_relative_past`, `days_between`, the weekday dialogs |
| `speech.spoken_day_month` | `{saturday_date}`, `{sunday_date}` | `date_future_weekend`, `date_last_weekend` |
| `chronologia.spoken.spoken_date` | `{weekday}`, `{month}` | the weekday dialogs, `month_current` |
| `chronologia.spoken.spoken_year` | `{year}` | `year_current` |
| `chronologia.spoken.spoken_duration` | `{num_days}` | `date_relative_future`, `date_relative_past`, `days_between` |

`handle_current_day` uses `speech.spoken_date`. For a language that chronologia does not write, the skill speaks `day_current` with the ISO date.

`spoken_day_month` gives the weekday, the day and the month with no year. `spoken_date` with a reference day gives "yesterday", "today" or "tomorrow" for the days beside it. A date in the year of the reference day has no year.

With `standalone=True` the date fits a dialog that has no article before it: German "Freitag, sechster März", Danish "fredag den sjette marts". The `weekday_at_date` dialogs put their own words before the date ("am", "den"), so they take the date without it.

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

## The screens

`screen.py` writes the dates of the GUI and of the Mark 1 faceplate in the format of the language. Aragonese has no written date in chronologia, so it shows the ISO date and the spoken names. The faceplate draws digits and the colon only, so it gets "2:35".

The 12- or 24-hour clock comes from the session `time_format`.

---
[← Prev](usage.md) · [Home](index.md) · [Next →](settings.md)
