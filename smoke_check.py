from pathlib import Path
import tempfile
import json
from config_loader import ConfigError, load_config

def main() -> None:
    with tempfile.TemporaryDirectory() as tmp:
        cfg_path = Path(tmp) / "config.json"
        cfg_path.write_text(
            json.dumps({
                "service_name": "ingest-api",
                "port": 8000,
                "timeout_seconds": 2.5,
                "log_level": "info",
            }),
            encoding="utf-8"
        )
        cfg = load_config(cfg_path)
        print("Loaded OK:", cfg)

        bad_path = Path(tmp) / "bad.json"
        bad_path.write_text("{broken", encoding="utf-8")
        try:
            load_config(bad_path)
        except ConfigError as exc:
            print("Caught expected error:", type(exc).__name__, "-", exc)


if __name__ == "__main__":
    main()