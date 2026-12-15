"""Rate limits, emergency advice and the wording of the grievance consent."""
import math
import os
import struct
import tempfile
from pathlib import Path

os.environ["MOCK_MODE"] = "1"
os.environ["DATABASE_URL"] = "sqlite:///" + os.path.join(tempfile.mkdtemp(), "safeguards.db")
os.environ["OFFICER_KEY"] = "test-officer-key"

import pytest  # noqa: E402
from fastapi.testclient import TestClient  # noqa: E402

from app import ratelimit  # noqa: E402
from app.grievance import analysis  # noqa: E402
from app.main import app  # noqa: E402

c = TestClient(app)
STATIC = Path(__file__).resolve().parent.parent / "static"
CALM = "आमच्या गावात पाच दिवसांपासून पिण्याचे पाणी येत नाही. कृपया पाणीपुरवठा सुरू करा."
DANGER = "घराजवळ विजेची तार तुटली आहे आणि मुलाला विजेचा धक्का बसू शकतो. लवकर या."


def wav(seconds=4, level=8000):
    pcm = b"".join(struct.pack("<h", int(level * math.sin(i / 8))) for i in range(int(16000 * seconds)))
    return struct.pack("<4sI4s4sIHHIIHH4sI", b"RIFF", 36 + len(pcm), b"WAVE", b"fmt ", 16, 1, 1, 16000, 32000, 2, 16, b"data", len(pcm)) + pcm


def register(text):
    data = {"name": "सुनिता जाधव", "phone": "98765 43210", "transcript": text, "consent": "true"}
    return c.post("/api/grievance/register", data=data)


# ---------------------------------------------------------------- rate limits
def test_officer_endpoint_is_limited_so_the_key_cannot_be_guessed_quickly():
    codes = [c.get("/api/grievance/officer/list", headers={"X-Officer-Key": f"guess-{i}"}).status_code for i in range(ratelimit.LIMITS["officer"] + 3)]
    assert set(codes[: ratelimit.LIMITS["officer"]]) == {401}
    assert set(codes[ratelimit.LIMITS["officer"]:]) == {429}


def test_limited_response_has_a_code_the_browser_can_translate():
    for _ in range(ratelimit.LIMITS["register"]):
        register(CALM)
    r = register(CALM)
    assert r.status_code == 429 and r.json()["detail"]["code"] == "too_many"


def test_every_paid_endpoint_is_limited():
    for path, bucket, kwargs in (("/api/speak", "speak", {"json": {"text": "नमस्कार"}}),
                                 ("/api/grievance/transcribe", "transcribe", {"files": {"audio": ("a.wav", wav(), "audio/wav")}}),
                                 ("/api/grievance/answer", "answer", {"data": {"field": "name", "text": "सुनिता"}}),
                                 ("/api/ask", "ask", {"data": {"text": "उत्पन्नाची मर्यादा किती आहे"}}),
                                 ("/api/vachak/explain", "vachak", {"data": {"text": CALM}})):
        ratelimit.reset()
        codes = [c.post(path, **kwargs).status_code for _ in range(ratelimit.LIMITS[bucket] + 1)]
        assert codes[-1] == 429 and 429 not in codes[:-1], (path, codes)


def test_limits_can_be_scaled_or_switched_off(monkeypatch):
    monkeypatch.setenv("RATE_LIMIT_SCALE", "0")
    assert 429 not in [c.get("/api/grievance/officer/list").status_code for _ in range(ratelimit.LIMITS["officer"] + 5)]
    ratelimit.reset()
    monkeypatch.setenv("RATE_LIMIT_SCALE", "2")
    codes = [c.get("/api/grievance/officer/list").status_code for _ in range(ratelimit.LIMITS["officer"] * 2 + 1)]
    assert codes.count(429) == 1


def test_forwarded_address_is_trusted_only_behind_a_known_proxy(monkeypatch):
    class Req:
        headers = {"x-forwarded-for": "203.0.113.9, 10.0.0.1"}
        client = type("C", (), {"host": "10.0.0.1"})()
    monkeypatch.delenv("VERCEL", raising=False)
    monkeypatch.delenv("TRUST_FORWARDED_FOR", raising=False)
    assert ratelimit.client_id(Req()) == "10.0.0.1"  # a client could forge the header
    monkeypatch.setenv("VERCEL", "1")
    assert ratelimit.client_id(Req()) == "203.0.113.9"


# ---------------------------------------------------------------- emergency advice
@pytest.mark.parametrize("text", ["घराला आग लागली आहे", "रस्त्यावर अपघात झाला आहे", "त्याला विजेचा धक्का बसला", "मुलगा बेशुद्ध पडला आहे"])
def test_emergency_words_are_detected(text):
    assert analysis.is_emergency(text)


def test_ordinary_complaints_are_not_flagged():
    assert not analysis.is_emergency(CALM)
    assert analysis.is_emergency(CALM, priority="critical")


def test_emergency_grievance_is_critical_and_flagged_even_without_ai():
    g = register(DANGER).json()
    assert g["emergency"] is True and g["priority"]["key"] == "critical" and g["analysis_mode"] == "manual-review"
    calm = register(CALM).json()
    assert calm["emergency"] is False and calm["priority"]["key"] != "critical"


def test_spoken_problem_answer_reports_an_emergency_immediately():
    assert c.post("/api/grievance/answer", data={"field": "problem", "text": DANGER}).json()["emergency"] is True
    assert c.post("/api/grievance/answer", data={"field": "problem", "text": CALM}).json()["emergency"] is False


def test_receipt_page_script_shows_the_112_advice():
    js = (STATIC / "js" / "grievance.js").read_text(encoding="utf-8")
    assert "g.emergency" in js and "११२" in js and "112" in js


# ---------------------------------------------------------------- consent wording
def test_grievance_consent_names_the_outside_services_in_both_languages():
    html = (STATIC / "grievance.html").read_text(encoding="utf-8")
    assert "outside speech service" in html and "outside AI service" in html
    assert "बाहेरील आवाज सेवेकडे" in html and "बाहेरील एआय सेवेकडे" in html
    assert html.count("बाहेरील आवाज सेवेकडे") == 2  # shown text and the spoken version
