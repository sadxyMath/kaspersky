from __future__ import annotations

import re
from typing import Iterable


_WORD_RE = re.compile(r"[A-Za-zА-Яа-яЁё]+(?:-[A-Za-zА-Яа-яЁё]+)*")


def iter_words(line: str) -> Iterable[str]:
    """
    Extracts 'word-like' tokens from a line.
    - letters (Latin/Cyrillic) + optional inner hyphens.
    """

    for m in _WORD_RE.finditer(line):
        yield m.group(0)

