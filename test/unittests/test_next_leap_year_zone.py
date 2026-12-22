"""The next leap year is the first one after the current year of the session."""
import unittest
from datetime import datetime
from unittest import mock

import pytest
import pytz
from ovos_bus_client.message import Message
from ovos_utils.fakebus import FakeBus

from ovos_skill_date_time import TimeSkill


class TestNextLeapYearZone(unittest.TestCase):

    @classmethod
    def setUpClass(cls):
        cls.skill = TimeSkill()
        cls.skill._startup(FakeBus(), "ovos-skill-date-time.openvoiceos")

    @classmethod
    def tearDownClass(cls):
        cls.skill.shutdown()

    def _next_leap_year(self, moment, zone):
        """The year spoken in a session in ``zone``, on a device in UTC."""
        with mock.patch("ovos_skill_date_time.now_local",
                        side_effect=lambda tz=None: moment.astimezone(tz or pytz.utc)), \
                mock.patch.object(type(self.skill), "location_timezone",
                                  new_callable=mock.PropertyMock, return_value=zone), \
                mock.patch.object(self.skill, "speak_dialog") as speak:
            self.skill.handle_query_next_leap_year(Message("next_leap_year", {}))
        return speak.call_args.args[1]["year"]

    @pytest.mark.xfail(strict=True, raises=AssertionError, reason="ovos-skill-date-time#506")
    def test_the_year_is_the_year_of_the_session(self):
        # 23:30 UTC on 31 December 2026 is 08:30 on 1 January 2027 in Tokyo
        moment = pytz.utc.localize(datetime(2026, 12, 31, 23, 30))
        self.assertEqual(self._next_leap_year(moment, "Asia/Tokyo"), 2028)

    @pytest.mark.xfail(strict=True, raises=AssertionError, reason="ovos-skill-date-time#534")
    def test_the_whole_year_before_a_leap_year(self):
        for moment in (datetime(2027, 3, 1, 12), datetime(2027, 12, 31, 12)):
            self.assertEqual(self._next_leap_year(pytz.utc.localize(moment), "UTC"), 2028)

    def test_the_next_one_comes_after_the_current_year(self):
        for moment, year in ((datetime(2026, 12, 22, 12), 2028),
                             (datetime(2027, 2, 28, 12), 2028),
                             (datetime(2028, 1, 5, 12), 2032),
                             (datetime(2028, 2, 29, 12), 2032),
                             (datetime(2028, 12, 31, 12), 2032)):
            self.assertEqual(self._next_leap_year(pytz.utc.localize(moment), "UTC"), year)
