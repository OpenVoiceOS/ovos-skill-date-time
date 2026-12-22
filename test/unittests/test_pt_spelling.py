"""The Portuguese locales agree in gender and pt-PT follows the 1990 spelling."""
import re
from pathlib import Path

import pytest

LOCALE = Path(__file__).resolve().parents[2] / "locale"


def _lines(lang, pattern):
    return [f"{path.name}: {line}" for path in sorted((LOCALE / lang).rglob("*"))
            if path.suffix in (".intent", ".dialog", ".voc")
            for line in path.read_text(encoding="utf-8").splitlines()
            if re.search(pattern, line, re.IGNORECASE)]


@pytest.mark.xfail(strict=True, reason="ovos-skill-date-time#503")
@pytest.mark.parametrize("lang", ["pt-PT", "pt-BR"])
def test_dias_takes_a_masculine_quantifier(lang):
    assert _lines(lang, r"\bquantas dias\b") == []


@pytest.mark.xfail(strict=True, reason="ovos-skill-date-time#503")
def test_pt_pt_writes_atual_without_the_silent_c():
    assert _lines("pt-PT", r"\bactua(l|is|lmente)\b") == []
