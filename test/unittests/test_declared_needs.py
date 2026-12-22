"""What the skill declares about its settings and its need for the network."""
import json
import re
import unittest
from pathlib import Path

import pytest

from ovos_skill_date_time import TimeSkill

ROOT = Path(__file__).resolve().parents[2]
DEFECT = pytest.mark.xfail(strict=True, raises=AssertionError, reason="ovos-skill-date-time#507")


class TestDeclaredNeeds(unittest.TestCase):

    @DEFECT
    def test_the_code_reads_every_declared_setting(self):
        declared = {field["name"]
                    for path in ROOT.glob("settingsmeta.json")
                    for section in json.loads(path.read_text())["skillMetadata"]["sections"]
                    for field in section["fields"] if "name" in field}
        read = set(re.findall(r'settings\.get\("(\w+)"', (ROOT / "__init__.py").read_text()))
        self.assertEqual(declared - read, set())

    @DEFECT
    def test_a_place_lookup_needs_the_internet(self):
        needs = TimeSkill.runtime_requirements
        self.assertTrue(needs.requires_internet and needs.requires_network)

    def test_the_skill_loads_and_answers_offline(self):
        needs = TimeSkill.runtime_requirements
        self.assertFalse(needs.internet_before_load or needs.network_before_load)
        self.assertTrue(needs.no_internet_fallback and needs.no_network_fallback)
