import logging
from logging.handlers import RotatingFileHandler
from pathlib import Path

_LOG_DIR = Path("app/logs")
_LOG_DIR.mkdir(parents=True, exist_ok=True)

_DEF_FMT = "%(asctime)s | %(levelname)s | %(name)s | %(message)s"

def get_logger(name: str) -> logging.Logger:
    """
    Create a module-specific logger that logs to both file and stdout,
    with rotation (5 MB x 5 backups).
    """
    logger = logging.getLogger(name)
    if logger.handlers:
        return logger  # prevent duplicate handlers in reloads
    logger.setLevel(logging.INFO)

    fh = RotatingFileHandler(_LOG_DIR / f"{name}.log", maxBytes=5_000_000, backupCount=5)
    fh.setFormatter(logging.Formatter(_DEF_FMT))

    ch = logging.StreamHandler()
    ch.setFormatter(logging.Formatter(_DEF_FMT))

    logger.addHandler(fh)
    logger.addHandler(ch)
    return logger
