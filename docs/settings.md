# Session values and settings
<!-- agent-hint
covers: the 12- and 24-hour session time_format, the date_format of the display, the hourly chime settings
source: __init__.py (use_24hour, get_display_date, play_hour_chime, hour_chime), settingsmeta.json
generated: no
verify: python docs/check_examples.py
see: speech.md, timezone.md
-->

The skill reads the clock format and the date format from the session. Two skill settings control the hourly chime.

## Time format

`use_24hour` is true when the session `time_format` is `full`.

| `time_format` | Clock | Example at 14:35 |
| :--- | :--- | :--- |
| `full` | 24-hour | fourteen thirty-five |
| `half`, or any other value | 12-hour | twenty-five to three in the afternoon |

The same value selects the time on the GUI (14:35 or 2:35 PM) and on the Mark 1 faceplate (14:35 or 2:35).

## Date format of the display

The session `date_format` selects the order of the date that the GUI and the Mark 1 faceplate show. The language gives the marks between the numbers and the zeros in front of them. The spoken date does not use this key. In en-US:

| `date_format` | 4 March 2026 |
| :--- | :--- |
| `MDY` | 3/4/2026 |
| `DMY` | 4/3/2026 |
| `YMD` | 2026/3/4 |
| `YDM` | 2026/4/3 |

## The hourly chime

Set these keys in the `settings.json` file of the skill:

```json
{
    "play_hour_chime": true,
    "hour_sound": "clock-chime.mp3"
}
```

| Key | Type | Default | Effect |
| :--- | :--- | :--- | :--- |
| `play_hour_chime` | boolean | `false` | play a sound at the start of each hour |
| `hour_sound` | string | `casio-watch.wav` | the sound file: a full path, or a file name in `res/` |

`settingsmeta.json` also declares `show_time`. The code does not read it ([#507](https://github.com/OpenVoiceOS/ovos-skill-date-time/issues/507)).

The skill has two sounds in `res/`: `casio-watch.wav` and `clock-chime.mp3`. The skill schedules the next chime at the start of each hour, also when `play_hour_chime` is `false`.

---
[← Prev](speech.md) · [Home](index.md) · [Next →](timezone.md)
