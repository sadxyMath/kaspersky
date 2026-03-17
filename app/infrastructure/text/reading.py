from __future__ import annotations

from pathlib import Path
from typing import Iterable


def iter_lines(path: Path, encoding: str = "utf-8") -> Iterable[str]:
    """
    Iterates text file line-by-line.
    Uses errors='replace' to be resilient to mixed encodings.
    """

    with path.open("rb") as raw:
        for bline in raw:
            yield bline.decode(encoding, errors="replace").rstrip("\r\n")

