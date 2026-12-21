"""Safe file and JSON utilities for ULTRON."""

import json
import os
import tempfile
from pathlib import Path

from COMMON.exceptions import StorageError


def ensure_directory(path):
    try:
        directory = Path(path)
        directory.mkdir(parents=True, exist_ok=True)
        return directory
    except OSError as exc:
        raise StorageError("Could not create directory.") from exc


def read_text(path, encoding="utf-8"):
    try:
        return Path(path).read_text(encoding=encoding)
    except (OSError, UnicodeError) as exc:
        raise StorageError("Could not read text file.") from exc


def write_text_atomic(path, content, encoding="utf-8"):
    target = Path(path)
    ensure_directory(target.parent)
    temp_path = None

    try:
        with tempfile.NamedTemporaryFile(
            mode="w",
            encoding=encoding,
            dir=str(target.parent),
            delete=False,
        ) as temp_file:
            temp_file.write(content)
            temp_path = temp_file.name

        os.replace(temp_path, str(target))
        return target
    except (OSError, UnicodeError) as exc:
        if temp_path and os.path.exists(temp_path):
            try:
                os.remove(temp_path)
            except OSError:
                pass
        raise StorageError("Could not write text file.") from exc


def read_json(path, default=None):
    try:
        return json.loads(read_text(path))
    except StorageError:
        if default is not None:
            return default
        raise
    except json.JSONDecodeError as exc:
        raise StorageError("Invalid JSON file.") from exc


def write_json_atomic(path, data, indent=2):
    try:
        content = json.dumps(data, ensure_ascii=False, indent=indent)
        return write_text_atomic(path, content)
    except (TypeError, ValueError) as exc:
        raise StorageError("Could not serialize JSON data.") from exc
