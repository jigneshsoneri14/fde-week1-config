from typing import final
import json
from pathlib import Path
import sqlite3
import pytest

from config_loader import InvalidConfigError, MissingConfigError, load_config
from health_check import collect_health
from schema_check import SCHEMA_SQL


def test_load_config_valid_and_rejects_bool(tmp_path: Path) -> None:
    cfg_file = tmp_path / "cfg.json"
    cfg_file.write_text(
        json.dumps(
            {
                "service_name": "ingest-api",
                "port": 8000,
                "timeout_seconds": 2.5,
                "log_level": "info",
            }
        ),
        encoding="utf-8",
    )
    cfg = load_config(cfg_file)
    assert cfg.port == 8000
    assert cfg.log_level == "INFO"

    cfg_file.write_text(
        json.dumps(
            {
                "service_name": "ingest-api",
                "port": True,
                "timeout_seconds": 2.5,
                "log_level": "info",
            }
        ),
        encoding="utf-8",
    )
    with pytest.raises(InvalidConfigError):
        load_config(cfg_file)

def test_load_config_missing_file(tmp_path: Path) -> None:
    with pytest.raises(MissingConfigError):
        load_config(tmp_path / "nope.json")

def test_collect_health_shape() -> None:
    report = collect_health(service_name="ingest-api", mount_path="C:\\")
    assert report["service"] == "ingest-api"
    assert report["status"] in {"ok", "degraded"}
    assert isinstance(report["free_gb"], float)

def test_sqlite_schema_and_check_constraint() -> None:
    conn = sqlite3.connect(":memory:")
    try:
        conn.executescript(SCHEMA_SQL)
        conn.execute(
            "INSERT INTO services (name, owner_team) VALUES (?, ?)",
            ("svc-a", "team-a")
        )
        svc_id = conn.execute(
            "SELECT id FROM services WHERE name = ?", ("svc-a",)
        ).fetchone()[0]
        with pytest.raises(sqlite3.IntegrityError):
            conn.execute(
                """
                INSERT INTO health_events (service_id, status, latency_ms, recorded_at)
                VALUES (?, ?, ?, ?)
                """,
                (svc_id, "invalid_status", 10, "2026-12-23T00:00:00Z"),
            )
    finally:
        conn.close()