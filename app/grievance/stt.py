"""Long-form Marathi transcription for grievances, on top of the app's speech providers.

With Sarvam, the spoken language is detected first so that speech in a non-Devanagari language (for example English) is
rejected rather than silently transliterated. Devanagari languages other than Marathi are accepted only when the
transcript does not read as Hindi. Other providers use the normal speech facade."""
import re

import httpx

from .. import config, sarvam, speech
from .audio import PcmAudio, split_for_asr
from .errors import fail

DEVANAGARI_LANGS = {"mr", "hi", "ne", "sa", "mai", "doi", "kok", "gom", "brx"}


def _sarvam(chunk: PcmAudio, language: str) -> dict:
    try:
        r = httpx.post(f"{sarvam.BASE}/speech-to-text", headers=sarvam._headers(), timeout=sarvam.TIMEOUT,
                       files={"file": ("grievance.wav", chunk.to_wav(), "audio/wav")},
                       data={"model": config.env("SARVAM_STT_MODEL", "saaras:v4"), "language_code": language})
        return sarvam._check(r)
    except (httpx.HTTPError, sarvam.SarvamError):
        raise fail("speech_failed", 502)


def transcribe(audio: PcmAudio) -> str:
    """Returns '' in mock mode (the citizen types instead)."""
    provider = speech.active()
    if provider == "mock":
        return ""
    chunks = split_for_asr(audio)  # the speech APIs accept about 30 s per request
    if provider != "sarvam":
        try:
            parts = [speech.speech_to_text(c.to_wav(), "grievance.wav", "audio/wav")[0] for c in chunks]
        except speech.SpeechError:
            raise fail("speech_failed", 502)
    else:
        first = _sarvam(chunks[0], "unknown")
        code = (first.get("language_code") or "mr-IN").split("-")[0].lower()
        if code not in DEVANAGARI_LANGS:
            raise fail("not_marathi")
        results = [first] if code == "mr" else [_sarvam(chunks[0], "mr-IN")]
        results += [_sarvam(c, "mr-IN") for c in chunks[1:]]
        parts = [r.get("transcript") or "" for r in results]
        # Marathi is sometimes labelled Hindi, so a Devanagari label is not enough:
        # reject when the words themselves are clearly Hindi.
        if code != "mr" and devanagari_language(" ".join(parts)) == "hi":
            raise fail("not_marathi")
    return " ".join(p.strip() for p in parts if p.strip())


def devanagari_share(text: str) -> float:
    letters = [c for c in text if c.isalpha()]
    return sum(1 for c in letters if "ऀ" <= c <= "ॿ") / len(letters) if letters else 0.0


# Words common in one language and unusual in the other. Shared words (का, की, तो, एक, ने ...)
# are deliberately not counted.
_MR_MARKERS = {
    "आहे": 2, "आहेत": 2, "नाही": 2, "नाहीत": 2, "मला": 1, "माझे": 1, "माझा": 1, "माझी": 1, "माझं": 1,
    "माझ्या": 1, "तुम्ही": 1, "आम्ही": 1, "आमचे": 1, "आमचा": 1, "आमच्या": 1, "तुझे": 1, "तुझा": 1,
    "काय": 1, "कसे": 1, "कसा": 1, "कशी": 1, "कुठे": 1, "पण": 1, "आणि": 1, "मध्ये": 1, "साठी": 1,
    "कडून": 1, "पासून": 1, "म्हणून": 1, "हवे": 1, "हवा": 1, "हवी": 1, "पाहिजे": 1, "करा": 1, "द्या": 1,
    "घ्या": 1, "सांगा": 1, "बोला": 1, "झाले": 1, "झाला": 1, "झाली": 1, "येत": 1, "करू": 1, "जाऊ": 1,
}
# "से" is left out on purpose: in Ahirani it means "आहे".
_HI_MARKERS = {
    "है": 2, "हैं": 2, "हूँ": 2, "हूं": 2, "नहीं": 2, "मैं": 2, "मुझे": 2, "मेरा": 1, "मेरी": 1, "मेरे": 1,
    "हम": 1, "आप": 1, "आपको": 2, "क्या": 1, "यह": 1, "वह": 1, "ये": 1, "वो": 1, "इस": 1, "उस": 1,
    "में": 2, "को": 1, "करना": 2, "करो": 2, "कीजिए": 2, "दो": 1, "लो": 1, "गया": 1, "गई": 1,
    "हुआ": 1, "हुई": 1, "रहा": 1, "रही": 1, "भी": 1, "कि": 1, "बहुत": 1, "अभी": 1, "बाद": 1, "लिए": 1,
    "चाहिए": 1, "सकते": 1, "सकता": 1, "था": 1, "थी": 1, "थे": 1, "तुम": 1, "कहाँ": 1, "क्यों": 1,
}


def devanagari_language(text: str) -> str | None:
    """'mr' or 'hi' only when the wording is clear, else None.

    Regional Marathi must stay accepted, so text is called Hindi only when it carries
    Hindi markers and almost no Marathi ones."""
    toks = re.findall(r"[\u0900-\u097F]+", text or "")
    if not toks:
        return None
    mr = sum(_MR_MARKERS.get(t, 0) for t in toks)
    hi = sum(_HI_MARKERS.get(t, 0) for t in toks)
    if any("ळ" in t for t in toks):
        mr += 3  # ळ is Marathi (and Konkani), not Hindi
    if hi >= 2 and mr == 0:
        return "hi"
    if hi >= 3 and hi >= mr + 3:
        return "hi"
    if mr >= 2 and hi <= 1:
        return "mr"
    return None
