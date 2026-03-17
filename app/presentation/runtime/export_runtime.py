from __future__ import annotations

import asyncio
import os
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

from app.application.services.export_service import export_report_xlsx

# Global limits to keep API responsive under load.
_MAX_PARALLEL_EXPORTS = int(os.getenv("EXPORT_MAX_PARALLEL", "2"))
_TOKENS: asyncio.Queue[None] = asyncio.Queue(maxsize=_MAX_PARALLEL_EXPORTS)
for _ in range(_MAX_PARALLEL_EXPORTS):
    _TOKENS.put_nowait(None)

# Separate process pool for CPU-heavy lemmatization.
_POOL_WORKERS = int(os.getenv("EXPORT_PROCESS_WORKERS", "2"))
_EXPORT_POOL = ProcessPoolExecutor(max_workers=_POOL_WORKERS)

# Optional wall time limit (seconds). 0 disables.
_TIMEOUT_S = float(os.getenv("EXPORT_TIMEOUT_S", "0"))


async def run_export_with_limits(input_path: Path, output_path: Path) -> None:
    # Fast reject: do not queue heavy work when saturated.
    try:
        _TOKENS.get_nowait()
    except asyncio.QueueEmpty as e:
        raise RuntimeError("Too many exports running, try later") from e

    try:
        loop = asyncio.get_running_loop()
        fut = loop.run_in_executor(
            _EXPORT_POOL, export_report_xlsx, str(input_path), str(output_path)
        )
        if _TIMEOUT_S > 0:
            await asyncio.wait_for(fut, timeout=_TIMEOUT_S)
        else:
            await fut
    finally:
        _TOKENS.put_nowait(None)

