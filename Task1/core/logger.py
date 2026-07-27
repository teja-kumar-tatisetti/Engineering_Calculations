"""
Centralised logging setup for Pythagoras Professional.
Call setup_logging() once at startup.
"""
from __future__ import annotations
import logging
import logging.handlers
import os
import sys

_LOG_DIR  = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "logs")
_LOG_FILE = os.path.join(_LOG_DIR, "app.log")

def setup_logging(level: int = logging.DEBUG) -> None:
    os.makedirs(_LOG_DIR, exist_ok=True)

    root = logging.getLogger()
    root.setLevel(level)

    # Rotating file handler – 5 MB × 3 backups
    fh = logging.handlers.RotatingFileHandler(
        _LOG_FILE, maxBytes=5 * 1024 * 1024, backupCount=3,
        encoding="utf-8",
    )
    fh.setLevel(logging.DEBUG)
    fh.setFormatter(logging.Formatter(
        "%(asctime)s  %(levelname)-8s  %(name)s:%(lineno)d  %(message)s",
        datefmt="%Y-%m-%d %H:%M:%S",
    ))

    # Console handler – INFO and above
    ch = logging.StreamHandler(sys.stdout)
    ch.setLevel(logging.INFO)
    ch.setFormatter(logging.Formatter("%(levelname)-8s %(name)s: %(message)s"))

    root.addHandler(fh)
    root.addHandler(ch)


def get_log_path() -> str:
    return _LOG_FILE
