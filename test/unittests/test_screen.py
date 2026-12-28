"""The dates and clock times of the screens and of the Mark 1 faceplate.

The expected texts are written by hand from the CLDR formats of each locale."""
import datetime
import unittest
from unittest import mock

from ovos_skill_date_time import TimeSkill
from ovos_skill_date_time.screen import date_page, display_date

DAY = datetime.datetime(2026, 3, 4, 18, 5)  # a Wednesday


class TestScreen(unittest.TestCase):
    def test_the_date_in_digits(self):
        for lang, order, expected in (("en-US", "MDY", "3/4/2026"),
                                      ("en-US", "DMY", "4/3/2026"),
                                      ("pt-PT", "DMY", "04/03/2026"),
                                      ("de-DE", "DMY", "04.03.2026"),
                                      ("fi-FI", "DMY", "4.3.2026"),
                                      ("nl-NL", "DMY", "04-03-2026"),
                                      ("an", "MDY", "2026-03-04")):
            self.assertEqual(display_date(DAY, lang, order), expected, (lang, order))

    def test_the_date_page(self):
        for lang, order, expected in (
                ("en-US", "MDY", ("Wednesday", "March", "March 4")),
                ("en-US", "DMY", ("Wednesday", "March", "4 March")),
                ("pt-PT", "DMY", ("quarta-feira", "março", "4 de março")),
                ("ru-RU", "DMY", ("среда", "март", "4 марта")),
                ("fr-FR", "MDY", ("mercredi", "mars", "4 mars")),
                ("an", "DMY", ("miercres", "marzo", "cuatro de marzo"))):
            self.assertEqual(date_page(DAY, lang, order), expected, (lang, order))

    def test_the_clock(self):
        for lang, use_24hour, expected in (("en-US", True, "18:05"),
                                           ("en-US", False, "6:05 PM"),
                                           ("da-DK", True, "18.05"),
                                           ("cs-CZ", False, "6:05 odp.")):
            skill = mock.Mock(lang=lang, use_24hour=use_24hour, **{"get_datetime.return_value": DAY})
            self.assertEqual(TimeSkill.get_display_time(skill), expected, (lang, use_24hour))

    def test_the_faceplate_gets_digits_and_a_colon(self):
        for text, expected in (("18.05", "18:05"), ("6:05 PM", "6:05"), ("du. 6:05", "6:05")):
            skill = mock.Mock()
            TimeSkill.show_time_mark1(skill, text)
            message, = skill.bus.emit.call_args.args
            self.assertEqual((message.msg_type, message.data),
                             ("ovos.mk1.display_time", {"text": expected}))


if __name__ == "__main__":
    unittest.main()
