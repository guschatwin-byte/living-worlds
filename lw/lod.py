"""Level of detail: who gets a full mind.

Detail is spent around the person being followed. Hops are counted
through the web of who knows whom: the focus is 0, people they know
are 1, friends of friends are 2. Anyone standing in the same place as
the focus counts as 1 for as long as they are there, known or not.
"""
from __future__ import annotations

from collections import deque


def separation(focus: str, knows: dict[str, set[str]], max_hops: int = 3) -> dict[str, int]:
    """Hops from the focus to everyone within max_hops."""
    hops = {focus: 0}
    queue = deque([focus])
    while queue:
        cur = queue.popleft()
        if hops[cur] >= max_hops:
            continue
        for other in sorted(knows.get(cur, ())):
            if other not in hops:
                hops[other] = hops[cur] + 1
                queue.append(other)
    return hops


def detail_for(hops: int | None) -> str:
    """The kind of mind a person gets, by distance from the focus."""
    if hops is None or hops >= 3:
        return "routine"            # rules only
    if hops == 2:
        return "light"              # an AI mind consulted only at turning points
    return "full"                   # an AI mind for every decision


def plan_minds(focus: str, knows: dict[str, set[str]], together: set[str] = frozenset()) -> dict[str, str]:
    """For each person within reach of the focus, the mind they should run on."""
    hops = separation(focus, knows)
    for other in together:
        hops[other] = min(hops.get(other, 1), 1)
    return {pid: detail_for(h) for pid, h in hops.items()}
