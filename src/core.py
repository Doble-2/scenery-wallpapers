import hashlib
import shutil
import yaml
import colorgram
from pathlib import Path
from typing import List, Dict, Tuple, Optional, Set
from PIL import Image, UnidentifiedImageError
from io import BytesIO
from datetime import datetime

from src.config import ALLOWED_EXTENSIONS, MANIFEST_PATH, THUMBNAIL_SIZE
from src.utils import get_logger

logger = get_logger(__name__)

class WallpaperError(Exception):
    pass

def calculate_md5(file_path: Path) -> str:
    """Calculates the MD5 hash of a file."""
    hash_md5 = hashlib.md5()
    try:
        with open(file_path, "rb") as f:
            for chunk in iter(lambda: f.read(4096), b""):
                hash_md5.update(chunk)
    except OSError as e:
        logger.error(f"Error reading file for hashing {file_path}: {e}")
        raise WallpaperError(f"Could not hash file: {e}")
    return hash_md5.hexdigest()

def is_valid_image(file_path: Path) -> bool:
    """Checks extension and validates image integrity with PIL."""
    if file_path.suffix.lower() not in ALLOWED_EXTENSIONS:
        return False
    
    try:
        with Image.open(file_path) as img:
            img.verify() 
        return True
    except (UnidentifiedImageError, OSError) as e:
        logger.warning(f"Invalid image file {file_path}: {e}")
        return False

def extract_metadata(file_path: Path) -> Dict:
    """Extracts resolution and dominant colors."""
    meta = {
        "resolution": "Unknown",
        "colors": [],
        "date_added": datetime.fromtimestamp(file_path.stat().st_mtime).strftime("%Y-%m-%d"),
        "filename": file_path.name,
    }
    
    try:
        with Image.open(file_path) as img:
            # Resolution
            meta["resolution"] = f"{img.width}x{img.height}"
            
            # Colors (Optimized)
            # Resize for speed
            img_copy = img.copy()
            img_copy.thumbnail(THUMBNAIL_SIZE)
            
            # Extract colors using colorgram
            # Colorgram can read from a file-like object.
            # Convert PIL image to BytesIO
            with BytesIO() as bio:
                img_copy.save(bio, format="PNG") # Use PNG to avoid compression artifacts altering colors too much
                bio.seek(0)
                colors = colorgram.extract(bio, 3)
                
            hex_colors = []
            for color in colors:
                rgb = color.rgb
                hex_colors.append(f"#{rgb.r:02x}{rgb.g:02x}{rgb.b:02x}")
            meta["colors"] = hex_colors
    except Exception as e:
        logger.error(f"Error extracting metadata for {file_path}: {e}")
    
    return meta

def load_manifest() -> Dict:
    if not MANIFEST_PATH.exists():
        return {}
    try:
        with open(MANIFEST_PATH, "r") as f:
            return yaml.safe_load(f) or {}
    except yaml.YAMLError as e:
        logger.error(f"Error loading manifest: {e}")
        return {}

def save_manifest(data: Dict):
    try:
        with open(MANIFEST_PATH, "w") as f:
            yaml.dump(data, f, default_flow_style=False)
    except OSError as e:
        logger.error(f"Error saving manifest: {e}")

class WallpaperManager:
    def __init__(self):
        self.manifest = load_manifest()

    def exists_in_manifest(self, md5_hash: str) -> bool:
        return md5_hash in self.manifest

    def add_imported_file(self, src: Path, dest_root: Path) -> Tuple[bool, str]:
        """
        Imports a file if it doesn't exist (by hash).
        Returns (success, message).
        """
        if not is_valid_image(src):
            return False, "Invalid image format or corrupt file."

        md5 = calculate_md5(src)
        
        # Check if hash exists in manifest (and file checks out physically if needed, 
        # but for now we rely on the hash uniqueness in the manifest as the source of truth)
        if md5 in self.manifest:
            # Consider checking if the file actually exists on disk too? 
            # If in manifest but missing on disk, we might want to recover it.
            # But the requirement says: "Verificar si ese Hash ya existe en `./assets`"
            # We'll check manifest primarily.
            return False, "Duplicate detected (Hash check)."

        # Determine destination path
        # Try to maintain relative structure from a "base" if possible, or just flatten.
        # User requirement: "Copiar el archivo a `./assets/imported` (o mantener estructura de carpetas si es posible)"
        # Since src is absolute, we can't easily guess the 'root' unless we assume LEGACY_PATH.
        
        from src.config import LEGACY_PATH
        
        rel_path = src.name # Default fallback
        if src.is_relative_to(LEGACY_PATH):
            rel_path = src.relative_to(LEGACY_PATH)
        
        dest_path = dest_root / rel_path
        
        # Ensure destination dir exists
        dest_path.parent.mkdir(parents=True, exist_ok=True)
        
        # Handle filename collision with different content (rare with hash check done, but possible if names match)
        if dest_path.exists():
            # If validation passed, and MD5 not in manifest... wait.
            # If dest_path exists, it might be an UNTRACKED file or a collision.
            # We should rename.
             stem = dest_path.stem
             suffix = dest_path.suffix
             dest_path = dest_path.parent / f"{stem}_{md5[:6]}{suffix}"

        try:
            shutil.copy2(src, dest_path)
        except OSError as e:
            return False, f"Copy failed: {e}"

        return True, str(dest_path)

    def scan_and_index(self, assets_path: Path):
        """Scans assets directory and updates manifest."""
        # Find all images in assets
        
        # Generator for recursion
        files = []
        for ext in ALLOWED_EXTENSIONS:
            files.extend(assets_path.rglob(f"*{ext}"))
            files.extend(assets_path.rglob(f"*{ext.upper()}")) # Case insensitivity partly handled
        
        for file_path in files:
            try:
                if not is_valid_image(file_path):
                    continue
                
                md5 = calculate_md5(file_path)
                
                relative_path = str(file_path.relative_to(assets_path.parent)) # path relative to project root usually
                # Or relative to assets? The manifest should verify file location.
                # Let's store path relative to PROJECT_ROOT for portability.
                
                rel_path_str = str(file_path.resolve()) # Temporarily useful, but better rely on relative.
                # Let's trust pathlib relative_to PROJECT_ROOT
                from src.config import PROJECT_ROOT
                try:
                    stored_path = str(file_path.relative_to(PROJECT_ROOT))
                except ValueError:
                    stored_path = str(file_path) # Absolute if outside

                # Prepare entry
                current_entry = self.manifest.get(md5, {})
                
                # Check if we need to update
                # Preserved fields: manual_tags
                manual_tags = current_entry.get("manual_tags", [])
                
                # Auto tags from folder names
                # e.g. assets/imported/Nature/img.jpg -> tags: [imported, Nature]
                parent_parts = file_path.relative_to(assets_path).parent.parts
                auto_tags = list(parent_parts)
                
                # Metadata
                # Only extract if missing or forced? "Generar/Actualizar manifest.yaml" implies keeping it up to date.
                # For colors, it's slow. If we have them, skip? 
                # Let's check if 'resolution' and 'colors' are present.
                
                if "resolution" not in current_entry or "colors" not in current_entry or "date_added" not in current_entry or "filename" not in current_entry:
                    meta = extract_metadata(file_path)
                    resolution = meta["resolution"]
                    colors = meta["colors"]
                    date_added = meta["date_added"]
                    filename = file_path.name
                else:
                    resolution = current_entry["resolution"]
                    colors = current_entry["colors"]
                    date_added = current_entry["date_added"]
                    filename = current_entry["filename"]

                self.manifest[md5] = {
                    "path": stored_path, # Update path in case it moved
                    "resolution": resolution,
                    "colors": colors,
                    "auto_tags": auto_tags,
                    "manual_tags": manual_tags,
                    "date_added": date_added,
                    "filename": filename
                }
                
            except Exception as e:
                logger.error(f"Failed to index {file_path}: {e}")

        save_manifest(self.manifest)
