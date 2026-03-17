from __future__ import annotations

import os
from datetime import datetime, timezone
from pathlib import Path
from tempfile import NamedTemporaryFile

from fastapi import APIRouter, File, HTTPException, UploadFile
from starlette.background import BackgroundTask
from starlette.responses import FileResponse

from app.application.services.export_service import ExportTooLargeError
from app.presentation.runtime.export_runtime import run_export_with_limits

router = APIRouter(prefix="/public/report", tags=["public-report"])


@router.post("/export")
async def export_report(file: UploadFile = File(...)) -> FileResponse:
    """
    Accepts a text file, computes lemma frequency stats, returns an .xlsx report.

    Concurrency note:
    Heavy processing is executed in a bounded process pool + global semaphore.
    When the system is saturated, returns 429 to keep the API responsive.
    """

    suffix = Path(file.filename or "").suffix.lower()
    if suffix and suffix not in {".txt", ".log", ".csv"}:
        raise HTTPException(status_code=415, detail="Unsupported file type")

    # Persist uploaded file to disk without loading into memory.
    with NamedTemporaryFile(prefix="upload_", suffix=".txt", delete=False) as tmp:
        upload_path = Path(tmp.name)
        while True:
            chunk = await file.read(1024 * 1024)
            if not chunk:
                break
            tmp.write(chunk)

    started = datetime.now(timezone.utc).strftime("%Y%m%d_%H%M%S")
    out_path = Path(
        NamedTemporaryFile(
            prefix=f"report_{started}_", suffix=".xlsx", delete=False
        ).name
    )

    try:
        await run_export_with_limits(input_path=upload_path, output_path=out_path)
    except TimeoutError:
        raise HTTPException(status_code=504, detail="Export timed out")
    except ExportTooLargeError as e:
        raise HTTPException(status_code=413, detail=str(e))
    except RuntimeError as e:
        raise HTTPException(status_code=429, detail=str(e))
    finally:
        try:
            os.unlink(upload_path)
        except OSError:
            pass

    return FileResponse(
        path=str(out_path),
        filename="report.xlsx",
        media_type="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
        background=BackgroundTask(_unlink_silent, out_path),
    )


def _unlink_silent(path: Path) -> None:
    try:
        os.unlink(path)
    except OSError:
        pass
