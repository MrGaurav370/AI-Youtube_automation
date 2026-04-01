"""
YouTube Automation — TTS Engine
Text-to-speech generation using ElevenLabs API (with pyttsx3 fallback).
"""

from pathlib import Path

from utils.logger import get_logger

logger = get_logger(__name__)


class TTSEngine:
    """Generates voiceover audio from script text using AI text-to-speech."""

    VOICE_PRESETS = {
        "adam": {"name": "Christopher", "edge_id": "en-US-ChristopherNeural"},
        "sarah": {"name": "Aria", "edge_id": "en-US-AriaNeural"},
        "alex": {"name": "Guy", "edge_id": "en-US-GuyNeural"},
        "emma": {"name": "Jenny", "edge_id": "en-US-JennyNeural"},
    }

    def __init__(self, settings):
        self.settings = settings

    def generate(
        self,
        script_path: str,
        voice_id: str = "adam",
        speed: float = 1.0,
        stability: float = 0.5,
        output_format: str = "wav",
    ) -> str:
        """
        Generate voiceover audio from a script file.

        Args:
            script_path: Path to the script text file.
            voice_id: Voice preset ID or ElevenLabs voice ID.
            speed: Playback speed multiplier (0.5 - 2.0).
            stability: Voice stability (0.0 - 1.0).
            output_format: Audio format (wav, mp3).

        Returns:
            Path to the generated audio file.
        """
        logger.info(f"Generating voiceover from: {script_path}")

        script_text = Path(script_path).read_text(encoding="utf-8")
        actual_voice_id = self.VOICE_PRESETS.get(voice_id, {}).get("edge_id", "en-US-ChristopherNeural")

        try:
            return self._generate_edgetts(script_text, actual_voice_id, output_format="mp3")
        except Exception as e:
            logger.warning(f"Edge TTS failed ({e}) — falling back to pyttsx3")
            return self._generate_pyttsx3(script_text, output_format)

    def _generate_edgetts(self, text: str, voice_id: str, output_format: str) -> str:
        """Generate audio using Edge TTS CLI (100% Free)."""
        import time
        import subprocess

        output_dir = Path("output/voiceovers")
        output_dir.mkdir(parents=True, exist_ok=True)
        output_path = output_dir / f"voiceover_edge_{int(time.time())}.{output_format}"
        
        cmd = [
            "edge-tts", 
            "--voice", voice_id, 
            "--text", text, 
            "--write-media", str(output_path)
        ]
        
        subprocess.run(cmd, check=True, capture_output=True)
        
        logger.info(f"Voiceover saved to: {output_path}")
        return str(output_path)

    def _generate_pyttsx3(self, text: str, fmt: str) -> str:
        """Fallback: generate audio using local pyttsx3 engine."""
        import time
        import pyttsx3
        engine = pyttsx3.init()
        engine.setProperty("rate", 150)
        
        output_dir = Path("output/voiceovers")
        output_dir.mkdir(parents=True, exist_ok=True)
        output_path = output_dir / f"local_voiceover_{int(time.time())}.{fmt}"
        
        engine.save_to_file(text, str(output_path))
        engine.runAndWait()

        logger.info(f"Local voiceover saved to: {output_path}")
        return str(output_path)

    def list_voices(self) -> dict:
        """Return available voice presets."""
        return self.VOICE_PRESETS
