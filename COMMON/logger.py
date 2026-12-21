"""Logging setup for ULTRON."""

import logging
import os
from pathlib import Path


def get_logger(name="ULTRON", level="INFO"):
    logger = logging.getLogger(name)
    logger.setLevel(getattr(logging, str(level).upper(), logging.INFO))
    logger.propagate = False

    if logger.handlers:
        return logger

    formatter = logging.Formatter(
        "%(asctime)s | %(levelname)s | %(name)s | %(message)s"
    )

    console = logging.StreamHandler()
    console.setFormatter(formatter)
    logger.addHandler(console)

    log_directory = os.getenv("ULTRON_LOG_DIR")
    if log_directory:
        try:
            Path(log_directory).mkdir(parents=True, exist_ok=True)
            file_handler = logging.FileHandler(
                Path(log_directory) / "ultron.log",
                encoding="utf-8",
            )
            file_handler.setFormatter(formatter)
            logger.addHandler(file_handler)
        except OSError:
            logger.warning("File logging is unavailable.")

    return logger
