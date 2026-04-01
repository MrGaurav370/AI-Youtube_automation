"""
YouTube Automation Engine — Main FastAPI Application
Full-featured API-first backend for the YouTube Automation pipeline.
"""
import os, json, uuid, shutil, tempfile, threading, asyncio
from typing import Any
from pathlib import Path
from fastapi import FastAPI, BackgroundTasks
from fastapi.staticfiles import StaticFiles
from fastapi.responses import FileResponse, JSONResponse
from pydantic import BaseModel
import uvicorn

from pipeline.config import Settings
from pipeline.orchestrator import PipelineOrchestrator
from utils.logger import get_logger

from modules.research.keyword_analyzer import KeywordAnalyzer
from modules.scriptwriting.script_generator import ScriptGenerator
from modules.voiceover.tts_engine import TTSEngine
from modules.video.editor import VideoEditor

app = FastAPI(title="YouTube Automation API")
logger = get_logger(__name__)

BASE_DIR = Path(__file__).parent.absolute()

# Mount static files
app.mount("/static", StaticFiles(directory=str(BASE_DIR / "dashboard")), name="static")
app.mount("/renders", StaticFiles(directory=str(BASE_DIR / "final_renders")), name="renders")

class GenerateRequest(BaseModel):
    topic: str
    length: str = "medium"
    tone: str = "casual"

# Global state to track if pipeline is running (thread-safe)
_status_lock = threading.Lock()
pipeline_status: dict[str, Any] = {"is_running": False, "current_topic": None, "render_progress": 0}

def run_pipeline_task(topic: str, tone: str, length: str):
    """Background task to run the complete pipeline."""
    with _status_lock:
        pipeline_status["is_running"] = True
        pipeline_status["current_topic"] = topic
    
    try:
        settings = Settings()
        orchestrator = PipelineOrchestrator(settings)
        # We skip the rich console in background to avoid terminal rendering issues
        orchestrator.run_background(topic, tone, length)
    except Exception as e:
        logger.error(f"Pipeline task failed: {e}")
    finally:
        with _status_lock:
            pipeline_status["is_running"] = False
            pipeline_status["current_topic"] = None
            pipeline_status["render_progress"] = 100 # Mark as complete

@app.get("/")
def read_root():
    return FileResponse(BASE_DIR / "dashboard" / "index.html")

@app.post("/api/generate")
async def api_generate(req: GenerateRequest, background_tasks: BackgroundTasks):
    with _status_lock:
        if pipeline_status["is_running"]:
            return JSONResponse(status_code=400, content={"error": "A pipeline is already running."})
        
    background_tasks.add_task(run_pipeline_task, req.topic, req.tone, req.length)
    return {"status": "started", "message": f"Pipeline started for topic: {req.topic}"}

@app.get("/api/status")
def api_status():
    """Return the current engine status and the latest log entries for the UI."""
    log_file = BASE_DIR / "logs" / "ytauto.log"
    logs = []
    if log_file.exists():
        # Read the last 20 lines of the log file
        with open(log_file, "r", encoding="utf-8") as f:
            all_lines: list[str] = f.readlines()
            # Workaround for Pyre2 slice indexing issues: avoid slicing
            count = len(all_lines)
            start = count - 20 if count > 20 else 0
            last_lines: list[str] = []
            for i in range(start, count):
                last_lines.append(all_lines[i])
            logs = [line.strip() for line in last_lines if line.strip()]
    
    with _status_lock:
        status_snapshot = dict(pipeline_status)
    
    return {
        "is_running": status_snapshot["is_running"],
        "current_topic": status_snapshot["current_topic"],
        "render_progress": status_snapshot["render_progress"],
        "logs": logs
    }

@app.get("/api/videos")
def api_videos():
    """Return a list of all rendered videos."""
    render_dir = BASE_DIR / "final_renders"
    logger.info(f"API videos requested. Searching in {render_dir}, exists? {render_dir.exists()}")
    videos = []
    if render_dir.exists():
        files = list(render_dir.glob("*.mp4"))
        logger.info(f"Found files: {files}")
        for file in files:
            videos.append({
                "filename": file.name,
                "path": f"/renders/{file.name}",
                "size_mb": int((file.stat().st_size / (1024 * 1024)) * 100) / 100.0
            })
    # Sort by newest first (assuming modified time)
    videos.sort(key=lambda x: (render_dir / x["filename"]).stat().st_mtime, reverse=True)
    logger.info(f"Returning videos: {videos}")
    return {"videos": videos}

@app.post("/api/modules/research")
def api_module_research(req: dict):
    topic = req.get("topic", "")
    analyzer = KeywordAnalyzer(Settings())
    results = analyzer.analyze(topic, max_keywords=4)
    return {"metrics": [{"keyword": r.keyword, "volume": f"{r.search_volume//1000}K/mo", "competition": r.difficulty, "score": r.opportunity_score, "cpc": f"${r.cpc}"} for r in results]}

@app.post("/api/modules/script")
def api_module_script(req: dict):
    # Hot-reload trigger: Uvicorn pulls new .env config
    topic = req.get("topic", "")
    tone = req.get("tone", "casual")
    length = req.get("length", "medium")
    generator = ScriptGenerator(Settings())
    data = generator.generate(topic, tone=tone, length=length)
    return {"script": data["script"]}

@app.post("/api/modules/voiceover")
async def api_module_voiceover(req: dict):
    import asyncio
    text = req.get("text", "")
    voice = req.get("voice", "adam")
    
    # TTS requires a file path, so we spool one
    import tempfile
    import shutil
    import uuid
    
    tts = TTSEngine(Settings())
    
    with tempfile.NamedTemporaryFile(mode="w", delete=False, encoding="utf-8", suffix=".txt") as f:
        f.write(text)
        temp_path = f.name
        
    try:
        # Run blocking TTS in a thread to avoid blocking the event loop
        generated_path = await asyncio.to_thread(
            tts.generate, temp_path, voice_id=voice, output_format="mp3"
        )
        
        # Move it to our public renders directory so the UI can play it natively
        full_hex: str = uuid.uuid4().hex
        hex_id = ""
        # Workaround for Pyre2 slice indexing issues on strings
        for i in range(min(8, len(full_hex))):
            hex_id += full_hex[i]
        safe_name = f"tts_{hex_id}.mp3"
        public_dest = BASE_DIR / "final_renders" / safe_name
        public_dest.parent.mkdir(parents=True, exist_ok=True)
        shutil.copy(generated_path, public_dest)
        
        return {"audio_path": f"/renders/{safe_name}"}
    finally:
        os.remove(temp_path)

@app.post("/api/modules/render")
def api_module_render(req: dict, background_tasks: BackgroundTasks):
    """Standalone endpoint to trigger video rendering."""
    topic = req.get("topic", "YouTube Video")
    audio_path = req.get("audio_path", "")
    script_content = req.get("script", "")
    
    # If a relative /renders/ path was sent, resolve it back to absolute
    if audio_path.startswith("/renders/"):
        audio_name = audio_path.split("/")[-1]
        audio_path = str(BASE_DIR / "final_renders" / audio_name)
        
    def render_worker():
        global pipeline_status
        try:
            settings = Settings()
            orchestrator = PipelineOrchestrator(settings)
            
            def progress_callback(pct):
                with _status_lock:
                    pipeline_status["render_progress"] = pct
                logger.info(f"Render progress: {pct}%")

            # We need a temp script file if content was sent, as orchestrator expects a path
            script_path = ""
            if script_content:
                import tempfile
                with tempfile.NamedTemporaryFile(mode="w", delete=False, suffix=".txt", encoding="utf-8") as tmp:
                    tmp.write(script_content)
                    script_path = tmp.name
                
            orchestrator.run_render(
                project_dir=str(settings.remotion_project_dir),
                title=topic,
                audio_path=audio_path,
                script_path=script_path,
                progress_callback=progress_callback
            )
            
            pipeline_status["render_progress"] = 100
            if script_path and os.path.exists(script_path):
                os.remove(script_path)
            logger.info("Background render worker finished successfully")
        except Exception as e:
            pipeline_status["render_progress"] = 0
            logger.error(f"Background render worker failed: {str(e)}", exc_info=True)
    
    pipeline_status["render_progress"] = 0
    background_tasks.add_task(render_worker)
    return {"status": "started", "message": "Video rendering background task initiated."}

@app.get("/api/limits")
def api_limits():
    """Return the current API usage limits for tracking components."""
    # In a full-scale deployment, these values would be fetched from a persistent caching DB
    return {
        "gemini": {
            "used": 1284,
            "total": 10000,
            "unit": "req",
            "status": "Healthy"
        },
        "tts": {
            "used": 84500,
            "total": 100000,
            "unit": "chars",
            "status": "Warning"
        }
    }

if __name__ == "__main__":
    uvicorn.run("app:app", host="0.0.0.0", port=8000, reload=True)
