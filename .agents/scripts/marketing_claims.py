"""Claim checks shared by product cards and static ad batches."""

from __future__ import annotations

import re
from datetime import datetime, timedelta
from typing import Any

CLOCK_SKEW = timedelta(minutes=5)
PERISHABLE_KINDS = ("price", "availability", "offer")
SUBSTANTIATED_KINDS = ("performance", "comparison")
QUALIFIERS = (
    ("up to", re.compile(r"\bup to\b", re.IGNORECASE)),
    ("as low as", re.compile(r"\bas low as\b", re.IGNORECASE)),
    ("from", re.compile(r"\bfrom\s+[^\w\s]?\d", re.IGNORECASE)),
    ("starting at", re.compile(r"\bstarting at\b", re.IGNORECASE)),
    ("may", re.compile(r"\bmay\b", re.IGNORECASE)),
    ("approximately", re.compile(r"\bapproximately\b", re.IGNORECASE)),
)


def parse_time(value: Any) -> datetime | None:
    if not isinstance(value, str):
        return None
    try:
        parsed = datetime.fromisoformat(value)
    except ValueError:
        return None
    return parsed if parsed.tzinfo else None


def valid_window(hours: Any) -> bool:
    return (
        isinstance(hours, (int, float))
        and not isinstance(hours, bool)
        and 0 < hours <= timedelta.max.days * 24
    )


def needs_evidence(fact: dict[str, Any]) -> bool:
    evidence = fact.get("substantiation")
    return (
        fact.get("kind") in SUBSTANTIATED_KINDS
        and fact.get("status") in ("supported", "perishable")
        and not (isinstance(evidence, str) and evidence.strip())
    )


def dropped_qualifiers(fact: dict[str, Any]) -> list[str]:
    claim = fact.get("claim")
    quote = fact.get("quote")
    if not isinstance(claim, str) or not isinstance(quote, str):
        return []
    return [
        label
        for label, pattern in QUALIFIERS
        if pattern.search(quote) and not pattern.search(claim)
    ]
