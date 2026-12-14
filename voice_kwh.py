"""Offline parser for spoken English and Tamil inverter readings."""

import re
from typing import Optional

_WORD_DIGITS = {
    # English
    "zero": "0",
    "oh": "0",
    "one": "1",
    "two": "2",
    "three": "3",
    "four": "4",
    "five": "5",
    "six": "6",
    "seven": "7",
    "eight": "8",
    "nine": "9",
    # Transliterated Tamil
    "poojiyam": "0",
    "onnu": "1",
    "ondru": "1",
    "rendu": "2",
    "irandu": "2",
    "moonu": "3",
    "moondru": "3",
    "naalu": "4",
    "naangu": "4",
    "anju": "5",
    "aindhu": "5",
    "aaru": "6",
    "ezhu": "7",
    "ettu": "8",
    "ombadhu": "9",
    "onbadhu": "9",
    # Tamil script
    "பூஜ்யம்": "0",
    "ஒண்ணு": "1",
    "ஒன்று": "1",
    "ரெண்டு": "2",
    "இரண்டு": "2",
    "மூணு": "3",
    "மூன்று": "3",
    "நாலு": "4",
    "நான்கு": "4",
    "அஞ்சு": "5",
    "ஐந்து": "5",
    "ஆறு": "6",
    "ஏழு": "7",
    "எட்டு": "8",
    "ஒன்பது": "9",
}

_DECIMAL_WORDS = {"point", "dot", "pulli", "புள்ளி"}


def parse_spoken_kwh(utterance: str) -> Optional[float]:
    cleaned = utterance.strip().lower()
    if not cleaned:
        return None

    numeric = re.search(r"\d+(?:\.\d+)?", cleaned)
    if numeric:
        return float(numeric.group(0))

    tokens = re.split(r"[\s,\-]+", cleaned)
    pieces: list[str] = []
    seen_dot = False
    for tok in tokens:
        if tok in _WORD_DIGITS:
            pieces.append(_WORD_DIGITS[tok])
        elif tok in _DECIMAL_WORDS and pieces and not seen_dot:
            pieces.append(".")
            seen_dot = True

    if not pieces or pieces == ["."]:
        return None
    joined = "".join(pieces).rstrip(".")
    return float(joined)
