from __future__ import annotations

from pathlib import Path

from openpyxl import Workbook

from app.domain.stats import DocumentStats


def write_stats_xlsx(stats: DocumentStats, output_path: Path) -> None:
    wb = Workbook(write_only=True)
    ws = wb.create_sheet(title="report")

    ws.append(["словоформа", "кол-во_в_документе", "кол-во_по_строкам"])

    line_count = stats.line_count

    for lemma in sorted(stats.by_lemma.keys()):
        item = stats.by_lemma[lemma]
        per_line_str = _dense_per_line_string(
            line_count=line_count, sparse=item.per_line
        )
        ws.append([lemma, item.total, per_line_str])

    output_path.parent.mkdir(parents=True, exist_ok=True)
    wb.save(output_path)


def _dense_per_line_string(line_count: int, sparse: dict[int, int]) -> str:
    # Format required by task: "0,11,32,0,0,3" (dense, includes zeros).
    if line_count <= 0:
        return ""
    parts = ["0"] * line_count
    for idx, cnt in sparse.items():
        if 0 <= idx < line_count:
            parts[idx] = str(cnt)
    return ",".join(parts)

