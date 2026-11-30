"""Old money: pounds, shillings and pence.

Every amount in the simulator is a whole number of farthings (a quarter of
a penny), so a price like 9¾d is exact and nothing is ever rounded.

    4 farthings = 1 penny (d)
    12 pence    = 1 shilling (s)
    20 shillings = 1 pound (£)
"""
from __future__ import annotations

import re

F_PER_D = 4
D_PER_S = 12
S_PER_L = 20
F_PER_S = F_PER_D * D_PER_S      # 48
F_PER_L = F_PER_S * S_PER_L      # 960

_FRAC = {0: "", 1: "¼", 2: "½", 3: "¾"}
_FRAC_BACK = {"¼": 1, "½": 2, "¾": 3}


def lsd(pounds: int = 0, shillings: int = 0, pence: int = 0, farthings: int = 0) -> int:
    """Build an amount in farthings from pounds, shillings, pence, farthings."""
    return pounds * F_PER_L + shillings * F_PER_S + pence * F_PER_D + farthings


def fmt(amount: int) -> str:
    """Write an amount the way 1927 would: '£2 3s 6d', '9¾d', '10s'."""
    sign = "-" if amount < 0 else ""
    amount = abs(int(amount))
    pounds, rest = divmod(amount, F_PER_L)
    shillings, rest = divmod(rest, F_PER_S)
    pence, quarters = divmod(rest, F_PER_D)
    parts = []
    if pounds:
        parts.append(f"£{pounds}")
    if shillings:
        parts.append(f"{shillings}s")
    if pence or quarters or not parts:
        whole = str(pence) if (pence or not quarters) else ""
        parts.append(f"{whole}{_FRAC[quarters]}d")
    return sign + " ".join(parts)


_TOKEN = re.compile(r"£\s*(\d+)|(\d+)\s*s\b|(\d*)\s*([¼½¾]?)\s*d\b")


def parse(text: str) -> int:
    """Read '£1 4s 6d', '43s 6d', '9¾d', '2/6' or '10/-' into farthings."""
    s = text.strip()
    slash = re.fullmatch(r"(\d+)\s*/\s*(\d+|-)", s)
    if slash:
        pence = 0 if slash.group(2) == "-" else int(slash.group(2))
        return lsd(shillings=int(slash.group(1)), pence=pence)
    total, found = 0, False
    for m in _TOKEN.finditer(s):
        if m.group(1):
            total += int(m.group(1)) * F_PER_L
            found = True
        elif m.group(2):
            total += int(m.group(2)) * F_PER_S
            found = True
        elif m.group(3) or m.group(4):
            total += int(m.group(3) or 0) * F_PER_D + _FRAC_BACK.get(m.group(4), 0)
            found = True
    if not found:
        raise ValueError(f"not an old-money amount: {text!r}")
    return total
