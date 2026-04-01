"""
YouTube Automation — Asset Manager
Manages raw_materials assets — validates, catalogues, and provides access paths.
"""

from pathlib import Path
from dataclasses import dataclass
import difflib

from utils.logger import get_logger

logger = get_logger(__name__)


SUPPORTED_EXTENSIONS = {
    "image": {".png", ".jpg", ".jpeg", ".webp", ".svg", ".gif"},
    "video": {".mp4", ".mov", ".avi", ".webm", ".mkv"},
    "audio": {".mp3", ".wav", ".flac", ".aac", ".ogg"},
    "font":  {".ttf", ".otf", ".woff", ".woff2"},
}


@dataclass
class Asset:
    """A catalogued asset file."""
    name: str
    path: Path
    asset_type: str  # image, video, audio, font
    size_bytes: int

    @property
    def size_human(self) -> str:
        if self.size_bytes < 1024:
            return f"{self.size_bytes} B"
        elif self.size_bytes < 1024 ** 2:
            return f"{self.size_bytes / 1024:.1f} KB"
        else:
            return f"{self.size_bytes / 1024**2:.1f} MB"


class AssetManager:
    """Manages the raw_materials directory — discovers, validates, and catalogues assets."""

    def __init__(self, settings):
        self.settings = settings
        self.base_dir = Path(settings.raw_materials_dir)
        self.base_dir.mkdir(parents=True, exist_ok=True)

    def scan(self) -> list[Asset]:
        """Scan the raw_materials directory and catalogue all assets."""
        logger.info(f"Scanning assets in: {self.base_dir}")
        assets = []

        for file_path in self.base_dir.rglob("*"):
            if file_path.is_file():
                asset_type = self._classify(file_path)
                if asset_type:
                    assets.append(Asset(
                        name=file_path.name,
                        path=file_path,
                        asset_type=asset_type,
                        size_bytes=file_path.stat().st_size,
                    ))

        logger.info(f"Found {len(assets)} assets")
        return assets

    def get_by_type(self, asset_type: str) -> list[Asset]:
        """Get all assets of a specific type."""
        return [a for a in self.scan() if a.asset_type == asset_type]

    def validate(self) -> dict:
        """Validate all assets and report issues."""
        assets = self.scan()
        issues = []
        valid_count = 0
        for asset in assets:
            if asset.size_bytes == 0:
                issues.append(f"Empty file: {asset.name}")
            else:
                valid_count = valid_count + 1

        return {"total": len(assets), "valid": valid_count, "issues": issues}

    def _classify(self, path: Path) -> str | None:
        """Classify a file by its extension."""
        suffix = path.suffix.lower()
        for asset_type, extensions in SUPPORTED_EXTENSIONS.items():
            if suffix in extensions:
                return asset_type
        return None

    def get_background_for_topic(self, topic: str) -> Path | str | None:
        """
        Find a suitable background image for a given topic.
        1. Fuzzy match filenames in raw_materials.
        2. Look for 'background' or 'default' files.
        3. Fallback to a placeholder service URL.
        """
        topic_lower = topic.lower()
        topic_words = [w for w in topic_lower.replace("_", " ").split() if len(w) > 2]
        
        assets = self.scan()
        images = [a for a in assets if a.asset_type == "image"]
        
        # 1. Fuzzy matching
        best_match = None
        best_score = 0.6  # Confidence threshold
        
        for asset in images:
            asset_stem = Path(asset.name).stem.lower()
            # Calculate match score
            score = difflib.SequenceMatcher(None, topic_lower, asset_stem).ratio()
            
            # Boost score if a specific keyword matches exactly
            for word in topic_words:
                if word in asset_stem:
                    score += 0.2
            
            if score > best_score:
                best_score = score
                best_match = asset.path
        
        if best_match is not None:
            # best_match is a Path object if not None
            logger.info(f"Fuzzy match found: {getattr(best_match, 'name', 'Unknown')} (score: {best_score:.2f})")
            return best_match
        
        # 2. Defaults
        for asset in images:
            if asset.name.lower() in ["background.jpg", "default.jpg", "bg.jpg", "background.png"]:
                return asset.path
                
        # 3. Fallback (Dynamic Unsplash via topic words)
        search_terms = []
        for i in range(min(3, len(topic_words))):
            search_terms.append(topic_words[i])
        
        search_query = ",".join(search_terms) if search_terms else "abstract"
        return f"https://source.unsplash.com/1920x1080/?{search_query}"
