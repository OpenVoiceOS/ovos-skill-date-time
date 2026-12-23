"""The Mark 1 display messages belong to the request that caused them.

A satellite asks for the time and for the date, with its own named session and
its own device name in ``source``. Every message of the answer keeps both.
"""
import pytest
from ovos_bus_client.message import Message
from ovos_bus_client.session import Session
from ovos_spec_tools import SpecMessage
from ovoscope import CaptureSession, get_minicroft

SKILL_ID = "ovos-skill-date-time.openvoiceos"
DEVICE = "sat-7"
SESSION = "abc"

REQUESTS = [
    ("what time is it", "what_time_is_it", "ovos.mk1.display_time"),
    ("what time will it be in two hours", "what_time_will_it_be", "ovos.mk1.display_time"),
    ("what day is it", "what_day_is_it", "ovos.mk1.display_date"),
    ("how many days are left until december 25", "time_until", "ovos.mk1.display_date"),
]


@pytest.fixture(scope="module")
def minicroft():
    croft = get_minicroft([SKILL_ID])
    yield croft
    croft.stop()


def ask(minicroft, utterance, intent):
    """Send `utterance` as a satellite and return the messages of the answer."""
    session = Session(SESSION, lang="en-US")
    message = Message(SpecMessage.UTTERANCE, {"utterances": [utterance], "lang": "en-US"},
                      {"source": DEVICE, "destination": "skills", "session": session.serialize()})
    capture = CaptureSession(minicroft)
    capture.capture(message, timeout=20)
    messages = capture.finish()
    types = [m.msg_type for m in messages]
    assert not capture.timed_out, types
    assert f"{SKILL_ID}:{intent}" in types, types
    return messages


def lost_context(messages):
    """The types of the messages that lost the session or the address of the satellite."""
    return [m.msg_type for m in messages
            if m.context.get("session", {}).get("session_id") != SESSION
            or DEVICE not in (m.context.get("source"), m.context.get("destination"))]


@pytest.mark.xfail(strict=True, raises=AssertionError, reason="ovos-skill-date-time#552")
@pytest.mark.parametrize("utterance, intent, topic", REQUESTS)
def test_no_message_loses_its_context(minicroft, utterance, intent, topic):
    assert lost_context(ask(minicroft, utterance, intent)) == []


@pytest.mark.xfail(strict=True, raises=AssertionError, reason="ovos-skill-date-time#552")
@pytest.mark.parametrize("utterance, intent, topic", REQUESTS)
def test_the_display_message_names_the_skill(minicroft, utterance, intent, topic):
    shown = [m for m in ask(minicroft, utterance, intent) if m.msg_type == topic]
    assert [m.context.get("skill_id") for m in shown] == [SKILL_ID]


@pytest.mark.parametrize("utterance, intent, topic", REQUESTS)
def test_the_display_gets_one_text(minicroft, utterance, intent, topic):
    shown = [m for m in ask(minicroft, utterance, intent) if m.msg_type == topic]
    assert len(shown) == 1
    assert shown[0].data["text"]
