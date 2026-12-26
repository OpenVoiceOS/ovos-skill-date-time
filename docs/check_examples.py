"""Run the examples of the README and the docs. Exit 1 when one differs.

Run it with the Python of an environment that has the skill installed.
The clock is frozen at Wednesday 2026-03-04 14:35 Europe/Lisbon.
"""
import datetime
import os
import re
import sys
import tempfile
import time
from pathlib import Path
from unittest import mock

HOME = tempfile.mkdtemp()
for key in ("XDG_CONFIG_HOME", "XDG_DATA_HOME", "XDG_CACHE_HOME", "XDG_STATE_HOME"):
    os.environ[key] = HOME

import pytz
from ovos_bus_client.message import Message
from ovos_bus_client.session import Session
from ovos_utils.fakebus import FakeBus
from ovos_utils.log import LOG
import ovos_skill_date_time

ROOT = Path(__file__).resolve().parent.parent
SKILL_ID = "ovos-skill-date-time.openvoiceos"
ZONE = pytz.timezone("Europe/Lisbon")
CLOCK = [ZONE.localize(datetime.datetime(2026, 3, 4, 14, 35))]

# sentence on a page -> the intent and the slots that the pipeline gives it
REQUESTS = {
    "what time is it": ("what_time_is_it", {}),
    "what's the date today": ("what_day_is_it", {}),
    "what day of the week is it": ("weekday_for_date", {}),
    "what day of the week is march twentieth": ("weekday_for_date", {"date": "march twentieth"}),
    "what month is it": ("what_month_is_it", {}),
    "what year is it": ("what_year_is_it", {}),
    "how many days until march twentieth": ("time_until", {}),
}


def now(tz=None):
    return CLOCK[0].astimezone(tz or ZONE)


mock.patch("ovos_skill_date_time.now_local", now).start()
LOG.set_level("CRITICAL")
bus = FakeBus()
spoken, shown = [], {}
bus.on("speak", spoken.append)
for topic in ("ovos.mk1.display_time", "ovos.mk1.display_date"):
    bus.on(topic, lambda message: shown.__setitem__(message.msg_type, message.data["text"]))
skill = ovos_skill_date_time.TimeSkill(bus=bus, skill_id=SKILL_ID)


def ask(intent, sentence, slots=None, **session):
    spoken.clear()
    shown.clear()
    session = Session("docs", lang="en-US", location={
        "coordinate": {"latitude": 38.72, "longitude": -9.14},
        "timezone": {"code": "Europe/Lisbon"}}, **{"time_format": "half", **session})
    bus.emit(Message(f"{SKILL_ID}:{intent}.intent",
                     {"utterance": sentence, "lang": "en-US", **(slots or {})},
                     {"session": session.serialize()}))
    for _ in range(1200):
        if spoken:
            break
        time.sleep(0.1)
    if not spoken:
        sys.exit(f"no answer: {sentence}")
    return spoken[0].data["meta"]["data"]


def page(name):
    return (ROOT / name).read_text(encoding="utf-8")


checked, failed = 0, []


def check(where, what, expected, got):
    global checked
    checked += 1
    if str(expected) != str(got):
        failed.append(f"{where}: {what}: the page says {expected!r}, the run gives {got!r}")


for name in ("README.md", "docs/index.md", "docs/speech.md"):
    rows = re.findall(r'^"(.+?)"\s+-> (\w+)\s+= (.+)$', page(name), re.M)
    check(name, "has example rows", True, bool(rows))
    for sentence, slot, value in rows:
        intent, slots = REQUESTS[sentence]
        check(name, sentence, value, ask(intent, sentence, slots).get(slot))

for name in ("docs/settings.md", "docs/speech.md"):
    rows = re.findall(r"^\| `(full|half)`[^|]*\|(?: [0-9]+-hour[^|]*\|)? ([a-z][a-z -]+) \|", page(name), re.M)
    for time_format, value in rows:
        check(name, f"time_format {time_format}", value,
              ask("what_time_is_it", "what time is it", time_format=time_format)["time"])

for time_format, value in (("full", "14:35"), ("half", "2:35 PM")):
    ask("what_time_is_it", "what time is it", time_format=time_format)
    check("docs/speech.md", f"shown time, {time_format}", True,
          value in page("docs/speech.md") and shown.get("ovos.mk1.display_time") == value)

dates = re.findall(r"^\| `([MDY]{3})` \| (\S+) \|$", page("docs/settings.md"), re.M)
check("docs/settings.md", "date formats", 4, len(dates))
for date_format, value in dates:
    ask("what_day_is_it", "what day is it", date_format=date_format)
    check("docs/settings.md", date_format, value, shown.get("ovos.mk1.display_date"))

CLOCK[0] = ZONE.localize(datetime.datetime(2027, 6, 15, 12, 0))
year = re.search(r"In June 2027 the answer is (\d+)", page("docs/usage.md"))
check("docs/usage.md", "next leap year in June 2027", year and year[1],
      ask("next_leap_year", "when is the next leap year")["year"])

print(f"{checked} checks, {len(failed)} failed")
print("Not run: the install command, the intent pipeline, a named place, the hourly chime, audio, a GUI")
for failure in failed:
    print(failure)
sys.exit(1 if failed else 0)
