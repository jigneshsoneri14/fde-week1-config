# FDE Week 1 Foundations (`fde-week1-config`)

Small backend/opeartions utilities built during Week1 1 of the Forward Deployes Engineer learning path.

## Components
- `config_loader.py` - Typed `ServiceConfig` loader with explicit domain errors, port range bounds (`1..65535`), and boolean rejection.
- `health_check.py` - Structured single-line JSON health reporter using `shutil.disk_usage`, OS/PID metadata, and `logging`.
- `http_client_check.py` - Timeout-guarded HTTP JSON client mapping HTTP/network/JSON failures to `HttpClientError`.
- `schema_check.py` - SQLite relational schema (`services`, `health_events`), `CHECK` constarints, `JOIN` check, and `EXPLAIN QUERY PLAN`.
-  `tests/test_week1.py` - `pytest` regression suite covering config validation, health shape, and DB constraints.

## Run Tests
```powershell
.venv\Scripts\Activate.ps1
python -m pytest -v