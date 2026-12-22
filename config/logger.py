import logging
from logging.handlers import RotatingFileHandler

from config import settings

ROOT_LOGGER_NAME = "autotests"
LOG_DIR = settings.ROOT_DIR / "logs"
LOG_FILE = LOG_DIR / "autotests.log"
LOG_FORMAT = "%(asctime)s - %(levelname)s - %(name)s - %(message)s"
MAX_LOG_BODY_LENGTH = 2000


def setup_logging() -> None:
    root_logger = logging.getLogger(ROOT_LOGGER_NAME)
    if root_logger.handlers:
        return
    root_logger.setLevel(logging.DEBUG)

    LOG_DIR.mkdir(exist_ok=True)
    file_handler = RotatingFileHandler(LOG_FILE, maxBytes=5 * 1024 * 1024, backupCount=3, encoding="utf-8")
    file_handler.setLevel(logging.DEBUG)
    file_handler.setFormatter(logging.Formatter(LOG_FORMAT))
    root_logger.addHandler(file_handler)


def get_logger(name: str) -> logging.Logger:
    return logging.getLogger(f"{ROOT_LOGGER_NAME}.{name}")


def shorten(text: str, limit: int = MAX_LOG_BODY_LENGTH) -> str:
    if len(text) <= limit:
        return text
    return f"{text[:limit]}... (обрезано, всего {len(text)} символов)"
