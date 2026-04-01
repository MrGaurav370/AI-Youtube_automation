"""
YouTube Automation — Pipeline Configuration
Loads settings from .env and provides typed Pydantic models.
"""

from pathlib import Path
from typing import Literal

from pydantic import Field
from pydantic_settings import BaseSettings


class Settings(BaseSettings):
    """Application settings loaded from environment variables and .env file."""

    # ── Google Gemini ──
    gemini_api_key: str = Field(default="", description="Google Gemini API key")
    gemini_model: str = Field(default="gemini-1.5-flash", description="Gemini model to use")

    # ── YouTube Data API ──
    youtube_api_key: str = Field(default="", description="YouTube Data API v3 key")
    youtube_channel_id: str = Field(default="", description="Target YouTube channel ID")

    # ── ElevenLabs ──
    elevenlabs_api_key: str = Field(default="", description="ElevenLabs API key")
    elevenlabs_voice_id: str = Field(default="", description="Default voice ID")

    # ── Remotion ──
    remotion_project_dir: Path = Field(default=Path("./remotion"))
    remotion_output_dir: Path = Field(default=Path("./final_renders"))

    # ── Directories ──
    raw_materials_dir: Path = Field(default=Path("./raw_materials"))

    # ── Logging ──
    log_level: Literal["DEBUG", "INFO", "WARNING", "ERROR"] = "INFO"
    log_file: Path = Field(default=Path("./logs/ytauto.log"))

    model_config = {
        "env_file": ".env",
        "env_file_encoding": "utf-8",
        "extra": "ignore",
    }

    def ensure_directories(self) -> None:
        """Create required directories if they don't exist."""
        for directory in [
            self.raw_materials_dir,
            self.remotion_output_dir,
            self.log_file.parent,
        ]:
            directory.mkdir(parents=True, exist_ok=True)

    def validate_keys(self) -> list[str]:
        """Check for missing critical API keys and return warnings."""
        import logging
        logger = logging.getLogger("ytauto.config")
        warnings = []
        if not self.gemini_api_key:
            warnings.append("GEMINI_API_KEY is empty — scriptwriting will use placeholder fallback")
        if not self.youtube_api_key:
            warnings.append("YOUTUBE_API_KEY is empty — research modules will use sample data")
        for w in warnings:
            logger.warning(w)
        return warnings
