"""
YouTube Automation — Video Editor
Python-side orchestrator: prepares assets, invokes Remotion render, collects output.
"""

import subprocess
import json
from pathlib import Path
from typing import Optional

from utils.logger import get_logger

logger = get_logger(__name__)


class VideoEditor:
    """Orchestrates video rendering using Remotion from Python."""

    RESOLUTION_MAP = {
        "1080p": {"width": 1920, "height": 1080},
        "4k":    {"width": 3840, "height": 2160},
        "720p":  {"width": 1280, "height": 720},
        "shorts": {"width": 1080, "height": 1920},
    }

    def __init__(self, settings):
        self.settings = settings
        self.remotion_dir = settings.remotion_project_dir
        self.output_dir = settings.remotion_output_dir

    def render(
        self,
        project_dir: Optional[str] = None,
        composition: str = "MainVideo",
        resolution: str = "1080p",
        fps: int = 30,
        output_name: str = "output.mp4",
        props: Optional[dict] = None,
        frames: Optional[int] = None,
        progress_callback = None
    ) -> str:
        """
        Render a video using Remotion with real-time progress parsing.
        """
        project = Path(project_dir or self.remotion_dir)
        output_path = (Path(self.output_dir) / output_name).absolute()
        output_path.parent.mkdir(parents=True, exist_ok=True)

        res = self.RESOLUTION_MAP.get(resolution, self.RESOLUTION_MAP["1080p"])

        logger.info(f"Starting Remotion render (Progress-aware): {composition} @ {resolution} {fps}fps")

        cmd = [
            "npx", "remotion", "render",
            composition,
            str(output_path),
            "--codec", "h264",
            "--fps", str(fps),
            "--width", str(res["width"]),
            "--height", str(res["height"]),
            "--log", "verbose"
        ]

        if props:
            props_file = project / "props.json"
            props_file.write_text(json.dumps(props), encoding="utf-8")
            cmd.extend(["--props", "props.json"])
            
        if frames:
            cmd.extend(["--frames", f"0-{frames-1}"])

        import sys
        if sys.platform == "win32":
            cmd[0] = "npx.cmd"
            
        # Use Popen to read real-time output
        process = subprocess.Popen(
            cmd, 
            cwd=str(project), 
            stdout=subprocess.PIPE, 
            stderr=subprocess.STDOUT, 
            text=True,
            bufsize=1,
        )

        import re
        # Regex for "Rendering... (15/100 frames)" or similar
        # Remotion verbose output: " [rendering] [21/600 frames] (3 seconds passed)"
        progress_regex = re.compile(r"\[(\d+)/(\d+) frames\]")

        if process.stdout:
            for line in process.stdout:
                line = line.strip()
                if not line: continue
                
                # Match progress
                match = progress_regex.search(line)
                if match and progress_callback:
                    current_frame = int(match.group(1))
                    total_frames = int(match.group(2))
                    percentage = int((current_frame / total_frames) * 100)
                    progress_callback(percentage)
            
            # Log significant milestones or errors
            if "error" in line.lower() or "failed" in line.lower():
                logger.error(f"Remotion: {line}")
            elif "success" in line.lower() or "written" in line.lower():
                logger.info(f"Remotion: {line}")

        process.wait()
        
        if process.returncode != 0:
            raise RuntimeError(f"Remotion render failed with code {process.returncode}")

        logger.info(f"Render production complete: {output_path}")
        return str(output_path)

    def preview(self, project_dir: Optional[str] = None) -> None:
        """Start Remotion preview server for live editing."""
        project = Path(project_dir or self.remotion_dir)
        logger.info(f"Starting Remotion preview at: {project}")
        # subprocess.Popen(["npx", "remotion", "preview"], cwd=str(project))

    def get_compositions(self, project_dir: Optional[str] = None) -> list[str]:
        """List available Remotion compositions."""
        # TODO: Parse remotion project for registered compositions
        return ["MainVideo", "ShortClip", "Thumbnail"]
