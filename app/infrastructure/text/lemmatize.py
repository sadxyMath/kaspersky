from __future__ import annotations

from functools import lru_cache
from typing import Optional

from pymorphy3 import MorphAnalyzer


class Lemmatizer:
    def __init__(self) -> None:
        self._morph = MorphAnalyzer()

    def lemmatize(self, word: str) -> Optional[str]:
        return _lemmatize_cached(self._morph, word)


@lru_cache(maxsize=200_000)
def _lemmatize_cached(morph: MorphAnalyzer, word: str) -> Optional[str]:
    w = word.strip().lower()
    if not w:
        return None
    # pymorphy expects "ё" normalized; keep as-is (dicts support it).
    parses = morph.parse(w)
    if not parses:
        return None
    return parses[0].normal_form

