"""A past-tense question about a yearly date gets its last occurrence.

Each expected date is taken from the calendar by hand. Easter Sunday is
31 March 2024, 20 April 2025, 5 April 2026 and 28 March 2027.
"""
import unittest
from datetime import datetime
from unittest import mock

import pytest
import pytz
from ovos_bus_client.message import Message
from ovos_utils.fakebus import FakeBus

from ovos_skill_date_time import TimeSkill

ZONE = pytz.timezone("Europe/Lisbon")
DEFECT = pytest.mark.xfail(strict=True, raises=AssertionError, reason="ovos-skill-date-time#499")


class TestPastYearlyDates(unittest.TestCase):

    @classmethod
    def setUpClass(cls):
        cls.skill = TimeSkill()
        cls.skill._startup(FakeBus(), "ovos-skill-date-time.openvoiceos")

    @classmethod
    def tearDownClass(cls):
        cls.skill.shutdown()

    def _ask(self, handler, utterance, now, lang="en-US"):
        """The (dialog, ISO date) that the handler speaks."""
        now = ZONE.localize(datetime(*now))
        with mock.patch.object(self.skill, "get_datetime", return_value=now), \
                mock.patch.object(type(self.skill), "lang", new_callable=mock.PropertyMock,
                                  return_value=lang), \
                mock.patch("ovos_skill_date_time.spoken_date",
                           side_effect=lambda dt, lang, **kwargs: dt.date().isoformat()), \
                mock.patch.object(self.skill, "show_date"), \
                mock.patch.object(self.skill, "speak_dialog") as speak:
            handler(Message("test", {"utterance": utterance}))
        name, data = speak.call_args.args
        return name, data["date"]

    def _weekday(self, utterance, now):
        return self._ask(self.skill.handle_weekday, utterance, now)

    def _date(self, utterance, now):
        return self._ask(self.skill.handle_query_date, utterance, now)[1]

    @DEFECT
    def test_a_holiday_in_the_weekday_intent(self):
        self.assertEqual(self._weekday("what day was christmas", (2026, 12, 26, 12)),
                         ("weekday_at_date_past", "2026-12-25"))

    @DEFECT
    def test_a_yes_no_question_about_a_holiday(self):
        self.assertEqual(self._weekday("was christmas a friday", (2026, 12, 26, 12)),
                         ("weekday_matches_date_past_yes", "2026-12-25"))

    @DEFECT
    def test_the_weekday_of_29_february(self):
        self.assertEqual(self._weekday("what day was february 29", (2025, 6, 1, 12)),
                         ("weekday_at_date_past", "2024-02-29"))

    @DEFECT
    def test_the_date_of_29_february(self):
        self.assertEqual(self._date("what was the date on february 29", (2025, 6, 1, 12)),
                         "2024-02-29")

    @DEFECT
    def test_29_february_on_the_day_before_it(self):
        self.assertEqual(self._date("what was the date on february 29", (2028, 2, 28, 12)),
                         "2024-02-29")

    @DEFECT
    def test_the_date_of_tomorrow_after_a_29_february(self):
        self.assertEqual(self._weekday("what day of the week was may 15", (2028, 5, 14, 12)),
                         ("weekday_at_date_past", "2027-05-15"))

    @DEFECT
    def test_the_day_after_1_march_in_a_leap_year(self):
        self.assertEqual(self._weekday("what day of the week was march 2", (2028, 3, 1, 12)),
                         ("weekday_at_date_past", "2027-03-02"))

    @DEFECT
    def test_a_movable_holiday_that_came_twice_in_a_year(self):
        # both 20 April 2025 and 5 April 2026 lie in the year before
        self.assertEqual(self._date("what was the date on easter", (2026, 4, 9, 12)),
                         "2026-04-05")

    @DEFECT
    def test_a_movable_holiday_that_did_not_come_in_a_year(self):
        # 31 March 2024 is more than a year back, 20 April 2025 is still to come
        self.assertEqual(self._date("what was the date on easter", (2025, 4, 10, 12)),
                         "2024-03-31")

    def test_dates_that_need_one_year_back(self):
        for utterance, now, expected in (
                ("what was the date on may 15", (2027, 5, 14, 12), "2026-05-15"),
                ("what was the date on may 16", (2028, 5, 14, 12), "2027-05-16"),
                ("what was the date on christmas", (2026, 12, 26, 12), "2026-12-25"),
                ("what was the date on christmas", (2026, 12, 24, 12), "2025-12-25")):
            self.assertEqual(self._date(utterance, now), expected, (utterance, now))

    def test_a_holiday_today_and_a_present_tense_question(self):
        self.assertEqual(self._ask(self.skill.handle_weekday, "what day is christmas",
                                   (2026, 12, 26, 12)),
                         ("weekday_at_date_future", "2027-12-25"))
        self.assertEqual(self._date("what was the date on christmas", (2026, 12, 25, 12)),
                         "2026-12-25")

    def test_a_reading_that_starts_now_is_not_read_again(self):
        # "from Monday to Friday" on a Monday at midnight; kab has no
        # past_marker.voc, so only a start equal to now enters the branch
        self.assertEqual(self._ask(self.skill.handle_time_until,
                                   "seg letnayen ar lǧemɛa, acḥal n wussan ihi?",
                                   (2026, 10, 19, 0), lang="kab"),
                         ("date_relative_future", "2026-10-19"))
