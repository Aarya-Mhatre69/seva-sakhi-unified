"""Small in-memory rate limiter for the endpoints that cost money or guard personal data.

It counts requests per client address inside ONE server process, so on serverless hosting (several instances) each instance
keeps its own count: it blunts abuse but is not a hard guarantee. A shared store (Redis or the database) would make it exact.
Tune with RATE_LIMIT_SCALE (for example 2 doubles every limit, 0 switches limiting off). The client address comes from the
X-Forwarded-For header only when the app runs on Vercel or TRUST_FORWARDED_FOR=1, because the header can be forged otherwise.
"""
import os
import time
from collections import defaultdict, deque

from fastapi import Request

from .grievance.errors import fail

WINDOW = 60.0
LIMITS = {          # requests per minute per client
    "ask": 30, "speak": 30, "dialog": 60, "vachak": 10,
    "transcribe": 10, "answer": 40, "register": 5, "receipt": 20, "officer": 20,
}
_hits: dict = defaultdict(deque)


def reset() -> None:
    _hits.clear()


def _scale() -> float:
    try:
        return float(os.environ.get("RATE_LIMIT_SCALE", "1"))
    except ValueError:
        return 1.0


def client_id(request: Request) -> str:
    if os.environ.get("VERCEL") or os.environ.get("TRUST_FORWARDED_FOR") == "1":
        forwarded = request.headers.get("x-forwarded-for", "").split(",")[0].strip()
        if forwarded:
            return forwarded
    return request.client.host if request.client else "unknown"


def limiter(bucket: str):
    """FastAPI dependency: `dependencies=[Depends(limiter("register"))]`."""
    def check(request: Request) -> None:
        scale = _scale()
        if scale <= 0:
            return
        allowed = max(1, int(LIMITS[bucket] * scale))
        now = time.monotonic()
        q = _hits[(bucket, client_id(request))]
        while q and now - q[0] > WINDOW:
            q.popleft()
        if len(q) >= allowed:
            raise fail("too_many", 429)
        q.append(now)
        if len(_hits) > 20000:  # keep memory bounded: drop idle clients
            for key in [k for k, v in _hits.items() if not v or now - v[-1] > WINDOW]:
                _hits.pop(key, None)
    return check
