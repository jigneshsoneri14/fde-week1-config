from datetime import datetime, timezone
import json
import logging
import os
import platform
import shutil

def build_json_logger() -> logging.Logger:
    logger = logging.getLogger("health_check")
    logger.setLevel(logging.INFO)
    logger.handlers.clear()

    handler = logging.StreamHandler()
    handler.setFormatter(logging.Formatter("%(message)s"))
    logger.addHandler(handler)
    return logger

def collect_health(service_name: str = "ingest-api", mount_path: str = "C:\\") -> dict:
    disk = shutil.disk_usage(mount_path)
    free_gb = round(disk.free / (1024**3), 2)
    total_gb = round(disk.total / (1024**3), 2)
    free_pct = round((disk.free / disk.total) * 100, 1) if disk.total else 0.0

    status = "ok" if free_pct >= 10.0 else "degraded"

    return {
        "timestamp": datetime.now(timezone.utc).isoformat(),
        "level": "INFO" if status == "ok" else "WARNING",
        "service": service_name,
        "status": status,
        "os": platform.system(),
        "pid": os.getpid(),
        "disk_path": mount_path,
        "free_gb": free_gb,
        "total_gb": total_gb,
        "free_pct": free_pct,
    }

def main() -> None:
    logger = build_json_logger()
    report = collect_health()
    logger.info(json.dumps(report))


if __name__ == "__main__":
    main