import sqlite3
from pathlib import Path

SCHEMA_SQL = """
PRAGMA foreign_keys = ON;

CREATE TABLE IF NOT EXISTS services(
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    name TEXT NOT NULL UNIQUE,
    owner_team TEXT NOT NULL
);

CREATE TABLE IF NOT EXISTS health_events(
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    service_id INTEGER NOT NULL REFERENCES services(id),
    status TEXT NOT NULL CHECK (status IN ('ok', 'degraded', 'down')),
    latency_ms INTEGER NOT NULL CHECK (latency_ms >= 0),
    recorded_at TEXT NOT NULL
);

CREATE INDEX IF NOT EXISTS idx_health_events_service_time
    ON health_events (service_id, recorded_at DESC);
"""

def main() -> None:
    db_path = Path("fde_week1.db")
    conn = sqlite3.connect(db_path)
    try:
        with conn:
            conn.executescript(SCHEMA_SQL)
            conn.execute(
                "INSERT OR IGNORE INTO services (name, owner_team) VALUES (?, ?)",
                ("ingest-api", "platform-ai"),
            )
            service_id = conn.execute(
                "SELECT id FROM services WHERE name = ?",
                ("ingest-api",),
            ).fetchone()[0]
            conn.executemany(
                """
                INSERT INTO health_events (service_id, status, latency_ms, recorded_at)
                VALUES (?, ?, ?, ?)
                """,
                [
                    (service_id, "ok", 42, "2026-12-18T11:00:00Z"),
                    (service_id, "degraded", 310, "2026-12-18T11:05:00Z"),
                ],
            )

        rows = conn.execute(
            """
            SELECT s.name, s.owner_team, h.status, h.latency_ms, h.recorded_at
            FROM health_events h
            JOIN services s ON s.id = h.service_id
            ORDER BY h.recorded_at DESC
            """
        ).fetchall()
        for row in rows:
            print(row)

        plan = conn.execute(
            """
            EXPLAIN QUERY PLAN
            SELECT status, latency_ms
            FROM health_events
            WHERE service_id = ?
            ORDER BY recorded_at DESC
            """,
            (service_id,),
        ).fetchall()
        print("PLAN:", plan)
    finally:
        conn.close()



if __name__ == "__main__":
    main()