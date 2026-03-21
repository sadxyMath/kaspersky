from __future__ import annotations

import os
from pathlib import Path

from app.domain.stats import DocumentStats
from app.infrastructure.excel.xlsx_writer import write_stats_xlsx
from app.infrastructure.text.reading import iter_lines
from app.infrastructure.text.tokenize import iter_words
from app.infrastructure.text.lemmatize import Lemmatizer


class ExportTooLargeError(RuntimeError):
    pass


def export_report_xlsx(input_path: str, output_path: str) -> None:
    lemmatizer = Lemmatizer()
    stats = DocumentStats()

    max_lines = int(os.getenv("EXPORT_MAX_LINES", "0"))
    max_lemmas = int(os.getenv("EXPORT_MAX_UNIQUE_LEMMAS", "0"))

    for line in iter_lines(Path(input_path)):
        line_index = stats.add_line()
        if max_lines > 0 and stats.line_count > max_lines:
            raise ExportTooLargeError("Too many lines for export")

        for word in iter_words(line):
            lemma = lemmatizer.lemmatize(word)
            if not lemma:
                continue
            stats.add_occurrence(lemma=lemma, line_index=line_index)
            if max_lemmas > 0 and len(stats.by_lemma) > max_lemmas:
                raise ExportTooLargeError("Too many unique lemmas for export")

    write_stats_xlsx(stats=stats, output_path=Path(output_path))

