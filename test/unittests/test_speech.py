"""Which writer speaks each value: chronologia for pt-PT and pt-BR, ovos-date-parser
for other locales and for dates relative to a reference day."""
import datetime
import unittest
from pathlib import Path
from unittest import mock

from chronologia.spoken import UnsupportedForm
from ovos_date_parser import nice_date, nice_time, nice_year

from ovos_skill_date_time import speech
from ovos_skill_date_time.speech import spoken_date, spoken_day_month, \
    spoken_time, spoken_year

DT = datetime.datetime(2026, 3, 4, 14, 35)  # a Wednesday


class TestSpeech(unittest.TestCase):
    def test_pt_pt_comes_from_chronologia(self):
        # the chronologia writer joins the weekday with no comma
        self.assertEqual(spoken_date(DT, "pt-PT"),
                         "quarta-feira quatro de março de dois mil e vinte e seis")
        self.assertEqual(spoken_day_month(DT, "pt-PT"), "quarta-feira quatro de março")
        self.assertEqual(spoken_year(DT, "pt-PT"), "dois mil e vinte e seis")
        self.assertEqual(spoken_time(DT, "pt-PT", use_24hour=True),
                         "catorze e trinta e cinco")
        self.assertEqual(spoken_time(DT, "pt-PT", use_24hour=False),
                         "três menos vinte e cinco da tarde")

    def test_pt_br_comes_from_chronologia(self):
        # gold from chronologia test/test_spoken_pt_br.py (Cunha & Cintra
        # 2017 pp. 385-388, FLiP DID 1881)
        monday = datetime.datetime(2026, 9, 7)
        self.assertEqual(spoken_date(monday, "pt-BR"),
                         "segunda-feira sete de setembro de dois mil e vinte e seis")
        self.assertEqual(spoken_year(DT, "pt-BR"), "dois mil e vinte e seis")
        self.assertEqual(spoken_time(DT.replace(hour=16, minute=0), "pt-BR",
                                     use_24hour=True), "dezesseis horas")
        self.assertEqual(spoken_time(DT.replace(hour=0, minute=0), "pt-BR",
                                     use_24hour=True), "zero hora")
        self.assertEqual(spoken_time(DT.replace(hour=13, minute=30), "pt-BR",
                                     use_24hour=False), "uma e meia da tarde")
        self.assertEqual(spoken_time(DT.replace(hour=12, minute=30), "pt-BR",
                                     use_24hour=False), "meio-dia e meio")

    def test_a_reference_day_keeps_the_relative_words(self):
        self.assertEqual(spoken_date(DT, "pt-PT", now=DT), "hoje")
        self.assertEqual(spoken_date(DT + datetime.timedelta(days=1), "pt-PT", now=DT),
                         "amanhã")

    def test_en_us_comes_from_chronologia(self):
        self.assertEqual(spoken_date(DT, "en-US"),
                         "Wednesday March fourth twenty twenty-six")
        self.assertEqual(spoken_year(DT, "en-US"), "twenty twenty-six")
        self.assertEqual(spoken_time(DT, "en-US", use_24hour=False),
                         "twenty-five to three in the afternoon")

    def test_basque_and_turkish_phrases_come_from_chronologia(self):
        # Basque: Euskaltzaindia, 35. araua, "hamarrak hamar gutxi"
        self.assertEqual(spoken_time(DT, "eu-ES", use_24hour=False),
                         "arratsaldeko hirurak hogeita bost gutxi")
        self.assertEqual(spoken_time(DT, "tr-TR", use_24hour=False),
                         "öğleden sonra iki otuz beş")
        half_past = DT.replace(hour=15, minute=30)
        self.assertEqual(spoken_time(half_past, "tr-TR", use_24hour=False),
                         "öğleden sonra üç buçuk")

    def test_no_basque_sentence_adds_an_ending_or_a_singular_verb(self):
        # the spoken time has its ending: "hirurak", and "da" is only for one
        # o'clock (Euskaltzaindia, 35. araua)
        dialogs = Path(__file__).parents[2] / "locale" / "eu-ES" / "dialog"
        for name, sentences in (("time_current", {"orain {time}"}),
                                ("time_future", {"{time} izango dira"})):
            text = (dialogs / f"{name}.dialog").read_text(encoding="utf-8")
            self.assertEqual(set(text.splitlines()), sentences, name)

    def test_a_clock_form_chronologia_does_not_write_comes_from_ovos_date_parser(self):
        refuse = mock.Mock(side_effect=UnsupportedForm("en-US", "time", "a test"))
        with mock.patch.object(speech, "_time", refuse):
            self.assertEqual(spoken_time(DT, "en-US", use_24hour=False),
                             nice_time(DT, lang="en-US", speech=True,
                                       use_24hour=False, use_ampm=True))
        refuse.assert_called_once()

    def test_a_date_form_chronologia_does_not_write_comes_from_ovos_date_parser(self):
        # no shipped locale has such a date, so the writer is made to refuse it
        refuse = mock.Mock(side_effect=UnsupportedForm("en-US", "date", "a test"))
        with mock.patch.object(speech, "_date", refuse), \
                mock.patch.object(speech, "_year", refuse):
            self.assertEqual(spoken_date(DT, "en-US"), nice_date(DT, lang="en-US"))
            self.assertEqual(spoken_day_month(DT, "en-US"),
                             ", ".join(nice_date(DT, lang="en-US").split(", ")[:2]))
            self.assertEqual(spoken_year(DT, "en-US"), nice_year(DT, lang="en-US"))
        self.assertEqual(refuse.call_count, 3)


if __name__ == "__main__":
    unittest.main()
