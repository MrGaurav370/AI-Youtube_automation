"""
YouTube Automation — Pipeline Orchestrator
Chains all stages: Research → Script → Voiceover → Video Render.
"""
import os
import shutil
import math
import subprocess
from pathlib import Path
from rich.console import Console
from rich.progress import Progress, SpinnerColumn, TextColumn

from pipeline.config import Settings
from modules.research.trending import TrendingAnalyzer
from modules.research.keyword_analyzer import KeywordAnalyzer
from modules.research.competitor import CompetitorAnalyzer
from modules.scriptwriting.script_generator import ScriptGenerator
from modules.scriptwriting.seo_optimizer import SEOOptimizer
from modules.voiceover.tts_engine import TTSEngine
from modules.voiceover.audio_processor import AudioProcessor
from modules.video.editor import VideoEditor
from modules.video.asset_manager import AssetManager
from utils.logger import get_logger
from mutagen.mp3 import MP3

console = Console()
logger = get_logger(__name__)


class PipelineOrchestrator:
    """Central orchestrator that chains pipeline stages and manages state."""

    def __init__(self, settings: Settings):
        self.settings = settings
        settings.ensure_directories()

        # Initialize modules
        self.trending = TrendingAnalyzer(settings)
        self.keywords = KeywordAnalyzer(settings)
        self.competitor = CompetitorAnalyzer(settings)
        self.script_gen = ScriptGenerator(settings)
        self.seo = SEOOptimizer(settings)
        self.tts = TTSEngine(settings)
        self.audio = AudioProcessor(settings)
        self.video_editor = VideoEditor(settings)
        self.assets = AssetManager(settings)

    def run(self, topic: str, tone: str = "casual", length: str = "medium", skip_render: bool = False) -> dict:
        """Execute the full pipeline end-to-end."""
        logger.info(f"Starting pipeline for topic: {topic}")
        result = {}

        with Progress(SpinnerColumn(), TextColumn("[progress.description]{task.description}"), console=console) as progress:
            # Stage 1: Research
            task = progress.add_task("🔍 Researching topic...", total=None)
            result["research"] = self.run_research(topic)
            progress.update(task, description="✅ Research complete")

            # Stage 2: Script Generation
            task = progress.add_task("✍️  Generating script...", total=None)
            result["script"] = self.run_script(topic, tone, length)
            progress.update(task, description="✅ Script generated")

            # Stage 3: Voiceover
            task = progress.add_task("🎙️  Generating voiceover...", total=None)
            script_path = result["script"].get("output_path", "")
            if script_path:
                result["voiceover"] = self.run_voiceover(script_path)
            progress.update(task, description="✅ Voiceover generated")

            # Stage 4: Video Render
            if not skip_render:
                task = progress.add_task("🎬 Rendering video...", total=None)
                vid_title = result.get("script", {}).get("seo_title", topic)
                audio_path = result.get("voiceover", {}).get("audio_path", "")
                result["render"] = self.run_render(str(self.settings.remotion_project_dir), title=vid_title, audio_path=audio_path)
                progress.update(task, description="✅ Video rendered")

        console.print("\n[bold green]✅ Pipeline complete![/]")
        logger.info("Pipeline finished successfully")
        return result

    def run_research(self, topic: str) -> dict:
        """Execute only the research stage."""
        logger.info(f"Running research for: {topic}")
        trending = self.trending.analyze(topic)
        keywords = self.keywords.analyze(topic)
        competitors = self.competitor.analyze(topic)
        return {
            "trending": trending,
            "keywords": keywords,
            "competitors": competitors,
        }

    def run_script(self, topic: str, tone: str = "casual", length: str = "medium") -> dict:
        """Execute only the scriptwriting stage."""
        logger.info(f"Generating script for: {topic}")
        script = self.script_gen.generate(topic=topic, tone=tone, length=length)
        optimized = self.seo.optimize(script)
        return optimized

    def run_voiceover(self, script_path: str, voice: str = "adam") -> dict:
        """Execute only the voiceover stage."""
        logger.info(f"Generating voiceover from: {script_path}")
        audio_path = self.tts.generate(script_path=script_path, voice_id=voice)
        processed = self.audio.process(audio_path)
        return {"audio_path": processed}

    def run_render(self, project_dir: str, title: str = "YouTube Video", audio_path: str = "", script_path: str = "", progress_callback = None) -> dict:
        """Execute only the video render stage with optional progress callback."""
        logger.info(f"Rendering video from: {project_dir}")
        safe_name = "".join([c if c.isalnum() else "_" for c in title]).strip("_") + ".mp4"
        
        frames = 600
        sections = ["Research & Topics", "Script Generation", "AI Voiceover", "Remotion Render"]
        props: dict = {"title": title}

        # Resolve Background Image (Upgrade 2)
        bg_asset = self.assets.get_background_for_topic(title)
        if bg_asset:
            if isinstance(bg_asset, Path):
                pub_dir = Path(project_dir) / "public"
                pub_dir.mkdir(exist_ok=True)
                ext = bg_asset.suffix
                dest_bg = pub_dir / f"background{ext}"
                try:
                    shutil.copy2(bg_asset, dest_bg)
                    props["background_image"] = f"background{ext}"
                    logger.info(f"Using local background: {bg_asset.name}")
                except Exception as e:
                    logger.error(f"Failed to copy background image: {e}")
            elif isinstance(bg_asset, str) and bg_asset.startswith("http"):
                props["background_image"] = bg_asset
                logger.info(f"Using remote background URL: {bg_asset}")
        
        # Try to pull actual script sections if script_path provided
        if script_path and Path(script_path).exists():
            try:
                content = Path(script_path).read_text(encoding="utf-8")
                # Split by double newlines and filter out empty or very short lines
                paragraphs = [p.strip() for p in content.split('\n\n') if len(p.strip()) > 10]
                if paragraphs:
                    sections = paragraphs
                    logger.info(f"Segmented script into {len(sections)} scenes")
            except Exception as e:
                logger.error(f"Failed to parse script for video sections: {e}")

        if audio_path:
            # Removing mutagen dependency in favor of ffprobe
            
            pub_dir = Path(project_dir) / "public"
            pub_dir.mkdir(exist_ok=True)
            dest_audio = pub_dir / "voiceover.mp3"
            shutil.copy2(audio_path, dest_audio)
            
            # Use ffprobe to get duration
            try:
                cmd = [
                    "ffprobe", "-v", "error", "-show_entries", "format=duration",
                    "-of", "default=noprint_wrappers=1:nokey=1", str(dest_audio)
                ]
                duration_str = subprocess.check_output(cmd, text=True).strip()
                duration = float(duration_str)
                frames = math.ceil(duration * 30)
                logger.info(f"Audio duration: {duration}s -> {frames} frames")
            except Exception as e:
                logger.warning(f"Failed to get audio duration via ffprobe ([{e}]), falling back to mutagen")
                try:
                    audio_info = MP3(dest_audio)
                    duration = audio_info.info.length
                    frames = math.ceil(duration * 30)
                    logger.info(f"Audio duration (mutagen): {duration}s -> {frames} frames")
                except Exception as ex:
                    logger.error(f"Failed to get audio duration via mutagen: {ex}")
                    frames = 300 
                
            props["audio_filename"] = "voiceover.mp3"
            
        props["sections"] = sections
        props["durationInFrames"] = frames
            
        output = self.video_editor.render(
            project_dir=project_dir, 
            output_name=safe_name,
            props=props,
            frames=frames,
            progress_callback=progress_callback
        )
        return {"output_path": output}
