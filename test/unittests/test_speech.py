"""The spoken dates and times."""
import datetime
import unittest

from ovos_skill_date_time.speech import spoken_date, spoken_day_month, spoken_time

DT = datetime.datetime(2026, 3, 4, 14, 35)  # a Wednesday


class TestSpeech(unittest.TestCase):
    def test_pt_pt(self):
        # the chronologia writer joins the weekday with no comma
        self.assertEqual(spoken_date(DT, "pt-PT"),
                         "quarta-feira quatro de março de dois mil e vinte e seis")
        self.assertEqual(spoken_day_month(DT, "pt-PT"), "quarta-feira, quatro de março")
        self.assertEqual(spoken_time(DT, "pt-PT", use_24hour=True),
                         "catorze e trinta e cinco")
        self.assertEqual(spoken_time(DT, "pt-PT", use_24hour=False),
                         "três menos vinte e cinco da tarde")

    def test_pt_br(self):
        # gold from chronologia test/test_spoken_pt_br.py (Cunha & Cintra
        # 2017 pp. 385-388, FLiP DID 1881)
        monday = datetime.datetime(2026, 9, 7)
        self.assertEqual(spoken_date(monday, "pt-BR"),
                         "segunda-feira sete de setembro de dois mil e vinte e seis")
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

    def test_en_us(self):
        self.assertEqual(spoken_date(DT, "en-US"),
                         "Wednesday March fourth twenty twenty-six")
        self.assertEqual(spoken_time(DT, "en-US", use_24hour=False),
                         "twenty-five to three in the afternoon")

    def test_basque_and_turkish_phrases(self):
        # Basque: Euskaltzaindia, 35. araua, "hamarrak hamar gutxi"
        self.assertEqual(spoken_time(DT, "eu-ES", use_24hour=False),
                         "arratsaldeko hirurak hogeita bost gutxi")
        self.assertEqual(spoken_time(DT, "tr-TR", use_24hour=False),
                         "öğleden sonra iki otuz beş")
        half_past = DT.replace(hour=15, minute=30)
        self.assertEqual(spoken_time(half_past, "tr-TR", use_24hour=False),
                         "öğleden sonra üç buçuk")

    def test_a_date_in_the_year_of_the_reference_day_has_no_year(self):
        now = datetime.datetime(2026, 10, 17, 12)
        self.assertEqual(spoken_date(datetime.datetime(2026, 10, 23), "en-US", now=now),
                         "Friday October twenty-third")
        self.assertEqual(spoken_date(datetime.datetime(2027, 1, 1), "en-US", now=now),
                         "Friday January first twenty twenty-seven")

    def test_the_weekend_dialogs_have_no_article_before_the_date(self):
        saturday = datetime.datetime(2026, 3, 7)
        self.assertEqual(spoken_day_month(saturday, "de-DE"), "Samstag, siebter März")
        self.assertEqual(spoken_day_month(saturday, "da-DK"), "lørdag den syvende marts")
        self.assertEqual(spoken_day_month(saturday, "fr-FR"), "samedi sept mars")

    def test_aragonese(self):
        self.assertEqual(spoken_date(DT, "an", now=DT), "hue")
        self.assertEqual(spoken_date(DT, "an"),
                         "miercres cuatro de marzo de dos mil vintiséis")


if __name__ == "__main__":
    unittest.main()
