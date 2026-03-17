## FastAPI wordform report export

### Run

```bash
curl -sSL https://install.python-poetry.org | python3 -
export PATH="$HOME/.local/bin:$PATH"

poetry install
poetry run python -m uvicorn app.main:app --host 0.0.0.0 --port 8000
```

### Run with Docker

```bash
docker compose up --build
```

### Endpoint

- `POST /public/report/export`
  - multipart form field: `file` (text file)
  - response: `application/vnd.openxmlformats-officedocument.spreadsheetml.sheet`

Example:

```bash
curl -X POST "http://localhost:8000/public/report/export" \
  -F "file=@./input.txt" \
  --output report.xlsx
```

### Load protection knobs

All are optional env vars:

- **`EXPORT_MAX_PARALLEL`**: max simultaneous exports (default `2`)
- **`EXPORT_PROCESS_WORKERS`**: process pool size for lemmatization/export (default `2`)
- **`EXPORT_TIMEOUT_S`**: wall-time limit per export in seconds (default `0` = no limit)
- **`EXPORT_MAX_LINES`**: hard cap for number of lines to process (default `0` = unlimited)
- **`EXPORT_MAX_UNIQUE_LEMMAS`**: hard cap for unique lemmas (default `0` = unlimited)
