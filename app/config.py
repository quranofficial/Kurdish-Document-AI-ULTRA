import os
from pathlib import Path
from dotenv import load_dotenv

load_dotenv()
BOT_TOKEN = os.getenv("BOT_TOKEN", "").strip()
BOT_NAME = os.getenv("BOT_NAME", "Kurdish Document AI ULTRA")
MAX_FILE_MB = int(os.getenv("MAX_FILE_MB", "25"))
WORK_DIR = Path(os.getenv("WORK_DIR", ".work"))
WORK_DIR.mkdir(parents=True, exist_ok=True)
ADMIN_IDS = {int(x) for x in os.getenv("ADMIN_IDS", "").split(",") if x.strip().isdigit()}
ALLOWED_USER_IDS = {int(x) for x in os.getenv("ALLOWED_USER_IDS", "").split(",") if x.strip().isdigit()}
DEFAULT_FONT = os.getenv("DEFAULT_FONT", "Noto Sans Arabic")
DEFAULT_FONT_SIZE = int(os.getenv("DEFAULT_FONT_SIZE", "12"))
DEFAULT_TEXT_COLOR = os.getenv("DEFAULT_TEXT_COLOR", "#202124")
DEFAULT_BACKGROUND = os.getenv("DEFAULT_BACKGROUND", "#FFFFFF")
DEFAULT_PAGE_SIZE = os.getenv("DEFAULT_PAGE_SIZE", "A4")
TRANSLATION_PROVIDER = os.getenv("TRANSLATION_PROVIDER", "google").lower()
