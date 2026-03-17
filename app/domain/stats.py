from __future__ import annotations

from dataclasses import dataclass, field


@dataclass(slots=True)
class LemmaStats:
    total: int = 0
    # Sparse per-line counts: line_index -> count
    per_line: dict[int, int] = field(default_factory=dict)

    def add(self, line_index: int) -> None:
        self.total += 1
        self.per_line[line_index] = self.per_line.get(line_index, 0) + 1


@dataclass(slots=True)
class DocumentStats:
    """
    In-memory stats accumulator.

    Notes:
    - Keeps per-lemma sparse counts by line.
    - Number of lines is tracked to allow dense export ("0,1,0,...").
    """

    line_count: int = 0
    by_lemma: dict[str, LemmaStats] = field(default_factory=dict)

    def add_line(self) -> int:
        idx = self.line_count
        self.line_count += 1
        return idx

    def add_occurrence(self, lemma: str, line_index: int) -> None:
        item = self.by_lemma.get(lemma)
        if item is None:
            item = LemmaStats()
            self.by_lemma[lemma] = item
        item.add(line_index=line_index)

