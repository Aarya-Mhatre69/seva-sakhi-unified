"""Privacy-preserving request log (JSONL) for a later dashboard.
Stores: timestamp, endpoint, mode, found/not-found, top chunk id, anonymised short text.
NEVER stores audio, raw text, IP addresses or user identifiers."""
import json
import re
import time

from . import config

_DEV = str.maketrans("०१२३४५६७८९", "0123456789")

_MR = "\u0900-\u097F"
_MR_WORD = rf"[{_MR}]+"
_LAT = r"[A-Za-z][A-Za-z'.-]*"
_CAP = r"[A-Z][A-Za-z'.-]*"
_PUNCT = ",.;:!?।\"'()[]{}"

# Names are masked only where an intro makes them likely: a possessive + नाव,
# an honorific, or an English "my name is" / "I am". Bare capitalised words are
# left alone, or scheme names such as "Ladki Bahin" and "Maharashtra" would be
# destroyed and the logged question would stop being useful.
_MR_NAME_STOP = {
    "आहे", "आहेत", "काय", "कसे", "कसा", "कशी", "कुठे", "का", "किती", "केव्हा", "मला",
    "माझे", "माझं", "माझा", "माझी", "तुमचे", "तुमचं", "आमचे", "आमचं", "हो", "नाही", "बरं",
    "योजना", "योजने", "योजनेचे", "योजनेबद्दल", "दाखला", "दाखले", "पैसे", "रुपये", "अर्ज",
    "माहिती", "हवी", "हवे", "पाहिजे", "सांगा", "सांगायचे", "बदलायचे", "बदलायचं", "करायचे",
    "करायचं", "विचारायचे", "विचारायचं", "यांची", "यांचे", "यांचा", "यांना", "तक्रार",
}
_EN_NAME_STOP = {
    "and", "but", "please", "is", "the", "a", "an", "from", "for", "with", "about", "of",
    "in", "on", "not", "what", "why", "how", "i", "i'm", "am", "my", "your", "this", "that", "it",
}

_MR_INTRO = re.compile(
    rf"(?<![{_MR}])((?:माझे|माझं|माझा|माझी|आमचे|आमचं|तुमचे|तुमचं)\s+नाव(?:\s+आहे)?\s+)"
    rf"({_MR_WORD}(?:\s+{_MR_WORD}){{0,3}})"
)
_MR_TITLE = re.compile(
    rf"(?<![{_MR}])((?:श्रीमती|श्री|सौ|कु)\.?\s+)({_MR_WORD}(?:\s+{_MR_WORD}){{0,2}})"
)
_EN_NAME_INTRO = re.compile(rf"\b((?i:my\s+name\s+is|name\s+is)\s+)({_LAT}(?:\s+{_LAT}){{0,2}})")
_EN_IM = re.compile(rf"\b((?i:i\s+am|i'm)\s+)({_CAP}(?:\s+{_CAP}){{0,2}})")
_EN_TITLE = re.compile(rf"\b((?i:mr|mrs|ms|dr|shri|smt)\.?\s+)({_CAP}(?:\s+{_CAP}){{0,2}})")

_NAME_PATTERNS = (
    (_MR_INTRO, _MR_NAME_STOP),
    (_MR_TITLE, _MR_NAME_STOP),
    (_EN_NAME_INTRO, _EN_NAME_STOP),
    (_EN_IM, _EN_NAME_STOP),
    (_EN_TITLE, _EN_NAME_STOP),
)


def _mask_tail(m: re.Match, stop: set[str]) -> str:
    """Mask the leading name words of a matched tail and keep the rest as it was."""
    prefix, tail = m.group(1), m.group(2)
    words = tail.split()
    masked: list[str] = []
    rest: list[str] = []
    for i, w in enumerate(words):
        bare = w.strip(_PUNCT)
        if bare.lower() in stop:
            rest = words[i:]
            break
        masked.append(w)
        if bare != w:  # punctuation ends the name span
            rest = words[i + 1:]
            break
    else:
        rest = words[len(masked):]
    if not masked:
        return m.group(0)
    punct = masked[-1][len(masked[-1].rstrip(_PUNCT)):]
    masked[-1] = masked[-1].rstrip(_PUNCT)
    out = prefix + "<NAME>" + punct
    if rest:
        out += " " + " ".join(rest)
    return out


def _mask_names(t: str) -> str:
    for pat, stop in _NAME_PATTERNS:
        t = pat.sub(lambda m, s=stop: _mask_tail(m, s), t)
    return t


def anonymise(text: str) -> str:
    t = (text or "").translate(_DEV)
    t = re.sub(r"[\w.+-]+@[\w-]+\.[\w.]+", "<EMAIL>", t)
    t = _mask_names(t)
    t = re.sub(r"\d[\d\s\-]{2,}\d|\d{2,}", "<NUM>", t)  # Aadhaar, phone, account, amounts, dates
    return t[:200]


def log_event(endpoint: str, **fields) -> None:
    rec = {"ts": int(time.time()), "endpoint": endpoint, "mock": config.mock_mode()}
    if "text" in fields:
        fields["text"] = anonymise(fields["text"])
    rec.update(fields)
    try:
        config.LOG_DIR.mkdir(exist_ok=True)
        with open(config.LOG_DIR / "requests.jsonl", "a", encoding="utf-8") as f:
            f.write(json.dumps(rec, ensure_ascii=False) + "\n")
    except OSError:
        pass  # logging must never break the request
