"""Mechanical voice checks. Catches the things Kelsey never wants to see."""

import re

from .brand import BANNED_PHRASES

DASHES = re.compile("[—–]|\\s--\\s")


def problems(text: str) -> list:
    out = []
    if DASHES.search(text or ""):
        out.append("has an em or en dash")
    low = (text or "").lower()
    for p in BANNED_PHRASES:
        if p in low:
            out.append(f'uses "{p}"')
    if (text or "").count("!") > 2:
        out.append("too many exclamation points")
    return out


def clean(text: str) -> str:
    """Swap dashes for commas so nothing slips through."""
    return re.sub(r"\s*[—–]\s*|\s+--\s+", ", ", text or "")
