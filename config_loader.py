from dataclasses import dataclass
from pathlib import Path
import json


class ConfigError(Exception):
    """Base error for configuration failures."""

class MissingConfigError(ConfigError):
    """Raised when the config file does not exist."""

class InvalidConfigError(ConfigError):
    """Raised when config syntax or required fields are invalid."""


@dataclass(frozen=True)
class ServiceConfig:
    service_name: str
    port: int
    timeout_seconds: float
    log_level: str

ALLOWED_LOG_LEVELS = {"DEBUG", "INFO", "WARNING", "ERROR"}

def load_config(path: Path) -> ServiceConfig:
    if not path.exists():
        raise MissingConfigError(f"Configuration file not found: {path}")

    try:
        raw = json.loads(path.read_text(encoding="utf-8"))
    except json.JSONDecodeError as exc:
        raise InvalidConfigError(f"Malformed JSON in {path}") from exc

    if not isinstance(raw, dict):
        raise InvalidConfigError("Top-level config must be a JSON object")

    for required in ("service_name", "port", "timeout_seconds", "log_level"):
        if required not in raw:
            raise InvalidConfigError(f"Missing required key: {required}")

    raw_port = raw["port"]
    raw_timeout = raw["timeout_seconds"]
    if isinstance(raw_port, bool) or isinstance(raw_timeout, bool):
        raise InvalidConfigError("port and timeout_seconds cannot be booleans")

    try:
        name = str(raw["service_name"]).strip()
        port = int(raw["port"])
        timeout = float(raw["timeout_seconds"])
        log_level = str(raw["log_level"]).upper()
    except KeyError as exc:
        raise InvalidConfigError(f"Missing required key: {exc.args[0]}") from exc
    except (TypeError, ValueError) as exc:
        raise InvalidConfigError("Invalid field type in config") from exc

    if not name:
        raise InvalidConfigError("service_name cannot be empty")
    if not (1 <= port <= 63535):
        raise InvalidConfigError(f"port out of range: {port}")
    if timeout <= 0:
        raise InvalidConfigError(f"timeout_seconds must be positive: {timeout}")
    if log_level not in ALLOWED_LOG_LEVELS:
        raise InvalidConfigError(f"Unsupported log_level: {log_level}")

    return ServiceConfig(
        service_name=name,
        port=port,
        timeout_seconds=timeout,
        log_level=log_level,
    )