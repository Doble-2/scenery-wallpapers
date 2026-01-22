import os
from pathlib import Path
from dotenv import load_dotenv

load_dotenv()

# Base Paths
PROJECT_ROOT = Path(__file__).resolve().parent.parent
# Default to current directory if env not set to prevent crash, or force user to set it.
env_legacy = os.getenv("WALLPAPER_LEGACY_PATH")
LEGACY_PATH = Path(env_legacy) if env_legacy else Path("/tmp/undefined_wallpapers")
ASSETS_PATH = PROJECT_ROOT / "assets"
IMPORTED_PATH = ASSETS_PATH / "imported"
MANIFEST_PATH = PROJECT_ROOT / "manifest.yaml"

# Configuration
ALLOWED_EXTENSIONS = {".jpg", ".jpeg", ".png", ".webp"}
THUMBNAIL_SIZE = (128, 128)  # For rapid color extraction
