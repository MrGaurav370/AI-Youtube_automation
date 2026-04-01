"""
YouTube Automation — File Helpers
Common I/O utilities for reading/writing JSON, YAML, and managing temp files.
"""
import json
import tempfile
from pathlib import Path
from typing import Any

try:
    import yaml
except ImportError:
    yaml = None  # type: ignore[assignment]

from utils.logger import get_logger

logger = get_logger(__name__)


def read_json(path: str | Path) -> Any:
    """Read and parse a JSON file."""
    p = Path(path)
    logger.debug(f"Reading JSON: {p}")
    return json.loads(p.read_text(encoding="utf-8"))


def write_json(path: str | Path, data: Any, indent: int = 2) -> None:
    """Write data to a JSON file."""
    p = Path(path)
    p.parent.mkdir(parents=True, exist_ok=True)
    p.write_text(json.dumps(data, indent=indent, ensure_ascii=False), encoding="utf-8")
    logger.debug(f"Written JSON: {p}")


def read_yaml(path: str | Path) -> Any:
    """Read and parse a YAML file."""
    if yaml is None:
        raise ImportError("pyyaml is required for YAML support: pip install pyyaml")
    p = Path(path)
    logger.debug(f"Reading YAML: {p}")
    with open(p, "r", encoding="utf-8") as f:
        return yaml.safe_load(f)


def write_yaml(path: str | Path, data: Any) -> None:
    """Write data to a YAML file."""
    if yaml is None:
        raise ImportError("pyyaml is required for YAML support: pip install pyyaml")
    p = Path(path)
    p.parent.mkdir(parents=True, exist_ok=True)
    with open(p, "w", encoding="utf-8") as f:
        yaml.dump(data, f, default_flow_style=False, allow_unicode=True)
    logger.debug(f"Written YAML: {p}")


def read_text(path: str | Path) -> str:
    """Read a text file."""
    return Path(path).read_text(encoding="utf-8")


def write_text(path: str | Path, content: str) -> None:
    """Write content to a text file."""
    p = Path(path)
    p.parent.mkdir(parents=True, exist_ok=True)
    p.write_text(content, encoding="utf-8")


def create_temp_file(suffix: str = ".txt", content: str = "") -> str:
    """Create a temporary file and return its path."""
    fd, path = tempfile.mkstemp(suffix=suffix)
    try:
        if content:
            Path(path).write_text(content, encoding="utf-8")
    finally:
        import os
        os.close(fd)
    return path


def ensure_dir(path: str | Path) -> Path:
    """Ensure a directory exists, creating it if necessary."""
    p = Path(path)
    p.mkdir(parents=True, exist_ok=True)
    return p
