"""A date that a dialog says with no article before it: German takes the strong
ending ("Freitag, sechster März"), and Danish has "den" after the weekday.
"""
import os
import tempfile
import unittest
from datetime import datetime
from unittest import mock

import pytz
from ovos_bus_client.message import Message

SKILL_ID = "ovos-skill-date-time.openvoiceos"
# a Wednesday
NOW = pytz.timezone("Europe/Berlin").localize(datetime(2026, 3, 4, 12, 0))
FRIDAY = pytz.timezone("Europe/Berlin").localize(datetime(2026, 3, 6))
CHRISTMAS = pytz.timezone("Europe/Berlin").localize(datetime(2026, 12, 25))


class TestDateWithoutArticle(unittest.TestCase):

    @classmethod
    def setUpClass(cls):
        cls._xdg = tempfile.TemporaryDirectory(prefix="date-time-article-")
        env = {var: os.path.join(cls._xdg.name, var.lower())
               for var in ("XDG_CONFIG_HOME", "XDG_DATA_HOME",
                           "XDG_STATE_HOME", "XDG_CACHE_HOME")}
        cls._env = mock.patch.dict(os.environ, env)
        cls._env.start()

        from ovos_skill_date_time import TimeSkill
        from ovos_utils.messagebus import FakeBus

        cls.skill = TimeSkill()
        cls.skill._startup(FakeBus(), SKILL_ID)

    @classmethod
    def tearDownClass(cls):
        cls.skill.shutdown()
        cls._env.stop()
        cls._xdg.cleanup()

    def _data(self, lang, handler, *args):
        """The dialog key and the data that the handler speaks."""
        with mock.patch.object(self.skill, "get_datetime", return_value=NOW), \
                mock.patch.object(type(self.skill), "lang",
                                  new_callable=mock.PropertyMock,
                                  return_value=lang), \
                mock.patch.object(self.skill, "show_date"), \
                mock.patch.object(self.skill, "speak_dialog") as speak:
            handler(*args)
        return speak.call_args[0]

    def _words(self, *args):
        key, data = self._data(*args)
        return key, data["date"].replace(",", "")

    def test_yes_the_date_falls_on_that_weekday(self):
        for lang, date, spoken in (
                ("de-DE", FRIDAY, "Freitag sechster März"),
                ("de-DE", CHRISTMAS, "Freitag fünfundzwanzigster Dezember"),
                ("da-DK", FRIDAY, "fredag den sjette marts"),
                ("en-US", FRIDAY, "Friday March sixth"),
                ("fr-FR", FRIDAY, "vendredi six mars")):
            with self.subTest(lang=lang, date=date):
                self.assertEqual(
                    self._words(lang, self.skill._speak_weekday_match, date, NOW, 4),
                    ("weekday_matches_date_future_yes", spoken))

    def test_the_distance_to_a_date(self):
        for lang, utterance, spoken in (
                ("de-DE", "wie viele tage sind es noch bis zum 6. märz",
                 "Freitag sechster März zweitausendsechsundzwanzig"),
                ("da-DK", "hvor mange dage er der til den 6. marts",
                 "fredag den sjette marts to tusind og seksogtyve")):
            with self.subTest(lang=lang):
                message = Message("time_until", {"utterance": utterance})
                self.assertEqual(
                    self._words(lang, self.skill.handle_time_until, message),
                    ("date_relative_future", spoken))

    def test_the_days_between_two_dates(self):
        message = Message("time_until", {"start": "6. märz", "end": "25. dezember"})
        key, data = self._data("de-DE", self.skill.handle_time_until, message)
        self.assertEqual(key, "days_between")
        self.assertEqual(data["from_date"], "Freitag, sechster März")
        self.assertEqual(data["to_date"], "Freitag, fünfundzwanzigster Dezember")

    def test_the_german_distance_needs_no_dative(self):
        # {num_days} is a nominative ("zwei Tage"), and "in", "vor" and "Tagen"
        # beside it need or repeat a dative
        for dialog in ("date_relative_future", "date_relative_past"):
            path = os.path.join(self.skill.res_dir, "locale", "de-DE", "dialog",
                                f"{dialog}.dialog")
            with open(path, encoding="utf-8") as lines:
                for line in lines:
                    self.assertNotRegex(line, r"(?i)\b(in|vor) \{num_days\}|Tagen|der \{date\}")


if __name__ == "__main__":
    unittest.main()
