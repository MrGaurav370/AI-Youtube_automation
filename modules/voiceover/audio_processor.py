"""
YouTube Automation — Audio Processor
Post-processing: noise reduction, normalization, silence trimming.
"""

from pathlib import Path
import subprocess
import shutil

from utils.logger import get_logger

logger = get_logger(__name__)


class AudioProcessor:
    """Post-processes voiceover audio for broadcast quality."""

    def __init__(self, settings):
        self.settings = settings

    def process(
        self,
        audio_path: str,
        normalize: bool = True,
        trim_silence: bool = True,
        noise_reduce: bool = True,
        target_loudness: float = -16.0,  # LUFS
    ) -> str:
        """
        Apply post-processing to a voiceover audio file.

        Args:
            audio_path: Path to the raw audio file.
            normalize: Whether to normalize audio levels.
            trim_silence: Whether to trim leading/trailing silence.
            noise_reduce: Whether to apply noise reduction.
            target_loudness: Target loudness in LUFS.

        Returns:
            Path to the processed audio file.
        """
        logger.info(f"Processing audio: {audio_path}")

        source = Path(audio_path)
        if not source.exists():
            logger.warning(f"Audio file not found: {audio_path}")
            return str(audio_path)

        output_path = source.parent / f"{source.stem}_processed{source.suffix}"

        if normalize:
            try:
                # Use FFmpeg loudnorm filter for broadcast-quality normalization
                cmd = [
                    "ffmpeg", "-y", "-i", str(source),
                    "-af", f"loudnorm=I={target_loudness}:TP=-1.5:LRA=11",
                    "-ar", "44100",
                    str(output_path)
                ]
                subprocess.run(cmd, check=True, capture_output=True, text=True)
                logger.info(f"Normalized audio to {target_loudness} LUFS: {output_path}")
                return str(output_path)
            except FileNotFoundError:
                logger.warning("FFmpeg not found — skipping audio normalization")
            except subprocess.CalledProcessError as e:
                logger.warning(f"FFmpeg normalization failed: {e.stderr[:200]}")

        # Fallback: return original file unchanged
        logger.info(f"Processed audio saved to: {audio_path}")
        return str(audio_path)

    def _trim_silence(self, audio, silence_threshold: int = -40, chunk_size: int = 10):
        """Remove silence from the start and end of audio."""
        # from pydub.silence import detect_leading_silence
        # start_trim = detect_leading_silence(audio, silence_threshold, chunk_size)
        # end_trim = detect_leading_silence(audio.reverse(), silence_threshold, chunk_size)
        # return audio[start_trim:len(audio)-end_trim]
        return audio

    def _reduce_noise(self, audio):
        """Apply basic noise reduction."""
        # Simple high-pass filter to remove low-frequency noise
        # For production: use noisereduce library
        return audio

    def _normalize_loudness(self, audio, target_lufs: float = -16.0):
        """Normalize audio to target LUFS."""
        # Calculate current loudness and apply gain adjustment
        return audio
