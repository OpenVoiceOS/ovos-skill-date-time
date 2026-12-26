"""The whole sentences of the time in Basque, Finnish and Turkish.

Basque: "Ordu bata (da), ordu biak (dira), hirurak" (Euskaltzaindia, 35.
araua), and "ordu bata eta bi dira" (EBE, 'orduak nola esan'). Finnish: "Kello
on puoli kolme", "Kello on kaksi yöllä" (uusikielemme.fi). Turkish: "Saat yirmi
iki on sekiz" (Babbel), "Saat sekiz buçuk" (Omniglot).
"""
import datetime
from pathlib import Path
from unittest import mock

import pytest
import pytz
from ovos_bus_client.session import SessionManager
from ovos_utils.fakebus import FakeBus

from ovos_skill_date_time import TimeSkill

LOCALE = Path(__file__).parents[2] / "locale"


@pytest.fixture(scope="module")
def skill():
    skill = TimeSkill()
    skill._startup(FakeBus(), "ovos-skill-date-time.openvoiceos")
    yield skill
    skill.shutdown()


def _sentences(skill, lang, dialog, clock, hour, minute=0):
    """Each sentence that the skill can speak at this time."""
    now = datetime.datetime(2026, 3, 4, hour, minute, tzinfo=pytz.utc)
    with mock.patch.object(SessionManager.get(), "time_format", clock), \
            mock.patch.object(TimeSkill, "lang", new_callable=mock.PropertyMock,
                              return_value=lang), \
            mock.patch.object(TimeSkill, "location_timezone",
                              new_callable=mock.PropertyMock,
                              return_value="UTC"), \
            mock.patch.object(skill, "speak_dialog") as speak, \
            mock.patch.object(skill, "show_time"):
        skill.speak_time(dialog, anchor_date=now)
    key, slots = speak.call_args.args
    text = (LOCALE / lang / "dialog" / f"{key}.dialog").read_text("utf-8")
    return {line.format(**slots) for line in text.splitlines()}


@pytest.mark.parametrize("lang, clock, hour, minute, current, future", [
    ("eu-ES", "half", 0, 0,
     {"orain gaueko hamabiak", "gaueko hamabiak dira"},
     {"gaueko hamabiak izango dira"}),
    ("eu-ES", "half", 1, 0,
     {"orain goizaldeko ordu bata", "goizaldeko ordu bata da"},
     {"goizaldeko ordu bata izango da"}),
    ("eu-ES", "half", 13, 0,
     {"orain eguerdiko ordu bata", "eguerdiko ordu bata da"},
     {"eguerdiko ordu bata izango da"}),
    ("eu-ES", "half", 14, 35,
     {"orain arratsaldeko hirurak hogeita bost gutxi",
      "arratsaldeko hirurak hogeita bost gutxi dira"},
     {"arratsaldeko hirurak hogeita bost gutxi izango dira"}),
    ("eu-ES", "full", 0, 0,
     {"orain zero ordua", "zero ordua da"}, {"zero ordua izango da"}),
    ("eu-ES", "full", 1, 0,
     {"orain ordu bata", "ordu bata da"}, {"ordu bata izango da"}),
    ("eu-ES", "full", 1, 2,
     {"orain ordu bata eta bi", "ordu bata eta bi dira"},
     {"ordu bata eta bi izango dira"}),
    ("eu-ES", "full", 13, 0,
     {"orain hamahiruak", "hamahiruak dira"}, {"hamahiruak izango dira"}),
    ("eu-ES", "full", 14, 35,
     {"orain hamalauak eta hogeita hamabost",
      "hamalauak eta hogeita hamabost dira"},
     {"hamalauak eta hogeita hamabost izango dira"}),
    ("fi-FI", "half", 0, 0,
     {"Se on keskiyö", "Tällä hetkellä keskiyö"}, {"Se on keskiyö"}),
    ("fi-FI", "half", 1, 0,
     {"Kello on yksi yöllä", "Tällä hetkellä kello on yksi yöllä"},
     {"Kello on silloin yksi yöllä"}),
    ("fi-FI", "half", 12, 0,
     {"Se on keskipäivä", "Tällä hetkellä keskipäivä"}, {"Se on keskipäivä"}),
    ("fi-FI", "half", 13, 0,
     {"Kello on yksi iltapäivällä",
      "Tällä hetkellä kello on yksi iltapäivällä"},
     {"Kello on silloin yksi iltapäivällä"}),
    ("fi-FI", "half", 14, 35,
     {"Kello on kaksikymmentäviisi vaille kolme iltapäivällä",
      "Tällä hetkellä kello on kaksikymmentäviisi vaille kolme iltapäivällä"},
     {"Kello on silloin kaksikymmentäviisi vaille kolme iltapäivällä"}),
    ("fi-FI", "full", 0, 0,
     {"Kello on nolla", "Tällä hetkellä kello on nolla"},
     {"Kello on silloin nolla"}),
    ("fi-FI", "full", 1, 0,
     {"Kello on yksi", "Tällä hetkellä kello on yksi"},
     {"Kello on silloin yksi"}),
    ("fi-FI", "full", 13, 0,
     {"Kello on kolmetoista", "Tällä hetkellä kello on kolmetoista"},
     {"Kello on silloin kolmetoista"}),
    ("fi-FI", "full", 14, 35,
     {"Kello on neljätoista kolmekymmentäviisi",
      "Tällä hetkellä kello on neljätoista kolmekymmentäviisi"},
     {"Kello on silloin neljätoista kolmekymmentäviisi"}),
    ("tr-TR", "half", 0, 0,
     {"Şu anda gece yarısı"}, {"Bu, gece yarısı olacaktır"}),
    ("tr-TR", "half", 1, 0,
     {"Saat gece bir", "Şu anda saat gece bir"}, {"Saat gece bir olacak"}),
    ("tr-TR", "half", 12, 0,
     {"Şu anda öğle"}, {"Bu, öğle olacaktır"}),
    ("tr-TR", "half", 13, 0,
     {"Saat öğleden sonra bir", "Şu anda saat öğleden sonra bir"},
     {"Saat öğleden sonra bir olacak"}),
    ("tr-TR", "half", 14, 35,
     {"Saat öğleden sonra iki otuz beş",
      "Şu anda saat öğleden sonra iki otuz beş"},
     {"Saat öğleden sonra iki otuz beş olacak"}),
    ("tr-TR", "full", 0, 0,
     {"Saat sıfır", "Şu anda saat sıfır"}, {"Saat sıfır olacak"}),
    ("tr-TR", "full", 1, 0,
     {"Saat bir", "Şu anda saat bir"}, {"Saat bir olacak"}),
    ("tr-TR", "full", 13, 0,
     {"Saat on üç", "Şu anda saat on üç"}, {"Saat on üç olacak"}),
    ("tr-TR", "full", 14, 35,
     {"Saat on dört otuz beş", "Şu anda saat on dört otuz beş"},
     {"Saat on dört otuz beş olacak"}),
])
def test_the_sentence_at_each_hour(skill, lang, clock, hour, minute, current,
                                   future):
    assert _sentences(skill, lang, "time_current", clock, hour, minute) == current
    assert _sentences(skill, lang, "time_future", clock, hour, minute) == future
