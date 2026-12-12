import os
from pathlib import Path

from dotenv import load_dotenv

ROOT_DIR = Path(__file__).resolve().parent.parent
load_dotenv(ROOT_DIR / ".env")

BASE_URL = os.getenv("BASE_URL", "https://google.com")
API_URL = os.getenv("API_URL", f"{BASE_URL.rstrip('/')}/api")

USER_LOGIN = os.getenv("USER_LOGIN", "")
USER_PASSWORD = os.getenv("USER_PASSWORD", "")

DB_HOST = os.getenv("DB_HOST", "")
DB_PORT = int(os.getenv("DB_PORT", 5432))
DB_NAME = os.getenv("DB_NAME", "")
DB_USER = os.getenv("DB_USER", "")
DB_PASSWORD = os.getenv("DB_PASSWORD", "")

BROWSER = os.getenv("BROWSER", "chromium").strip().lower()
HEADLESS = os.getenv("HEADLESS", "true").strip().lower() in ("1", "true", "yes")

if BROWSER not in ("chromium", "firefox", "webkit"):
    raise ValueError(f"Недопустимое значение BROWSER={BROWSER!r}, ожидается chromium, firefox или webkit")

DEFAULT_TIMEOUT_MS = int(os.getenv("DEFAULT_TIMEOUT_MS", 10_000))
EXPECT_TIMEOUT_MS = int(os.getenv("EXPECT_TIMEOUT_MS", 5_000))
API_TIMEOUT_S = int(os.getenv("API_TIMEOUT_S", 10))

VIEWPORT = {"width": 1920, "height": 1080}
LOCALE = "ru-RU"
