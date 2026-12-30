import os
import secrets
from pathlib import Path
from dotenv import load_dotenv

ROOT = Path(__file__).resolve().parent
load_dotenv(ROOT / ".env")
SECRET_KEY = os.getenv("SECRET_KEY") or secrets.token_hex(32)
DATABASE = ROOT / "instance" / "history.db"
MAX_CONTENT_LENGTH = 6 * 1024 * 1024
TEXT_LIMIT = 12000
SESSION_COOKIE_SAMESITE = "Lax"
SESSION_COOKIE_SECURE = os.getenv("HTTPS_ONLY") == "1"
DEBUG = False
