"""Pure review classification shared by tables, counters and filters."""

import re
from collections import Counter
from collections.abc import Iterable
from pathlib import PureWindowsPath

METADATA_ISSUES = frozenset({"missing_artist", "missing_album", "missing_year", "missing_track"})


def irregular_name(filename: str) -> bool:
    """Detect repeated number/artist prefixes without enforcing a naming format."""
    stem = PureWindowsPath(filename).stem
    match = re.match(r"^\d+\s+-\s+(.+?)\s+-\s+\d+\s+-\s+(.+?)\s+-\s+.+$", stem)
    return bool(match and match[1].strip().casefold() == match[2].strip().casefold())


def calculate_states(filename: str, issues: Iterable[str]) -> tuple[str, ...]:
    """Group metadata warnings while retaining other simultaneous issues."""
    keys = set(issues)
    states = []
    if "duplicate" in keys:
        states.append("duplicate")
    if keys & METADATA_ISSUES:
        states.append("metadata")
    if irregular_name(filename):
        states.append("irregular_name")
    states.extend(sorted(keys - METADATA_ISSUES - {"duplicate", "irregular_name"}))
    return tuple(states) or ("ready",)


def review_summary(rows: Iterable[Iterable[str]]) -> dict[str, int]:
    """Count each state once per song; overlapping counts are intentional."""
    return dict(Counter(state for states in rows for state in set(states)))
