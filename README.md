<div align="center">

# 🎬 YouTube Automation — Command Center

**AI-powered end-to-end YouTube content production pipeline**

*Research → Script → Voiceover → Render — fully automated.*

[![Python](https://img.shields.io/badge/Python-3.10+-3776AB?logo=python&logoColor=white)](https://python.org)
[![Remotion](https://img.shields.io/badge/Remotion-4.0-0B84F3?logo=react&logoColor=white)](https://remotion.dev)
[![License](https://img.shields.io/badge/License-MIT-green.svg)](LICENSE)

</div>

---

## 🏗️ Architecture

```
youtube-automation/
├── dashboard/                  # Web-based control center UI
│   ├── index.html
│   ├── styles.css
│   └── app.js
├── pipeline/                   # Core orchestration
│   ├── orchestrator.py         # Chains all pipeline stages
│   └── config.py               # Pydantic settings from .env
├── modules/
│   ├── research/               # Content research
│   │   ├── trending.py         # Trending topic discovery
│   │   ├── keyword_analyzer.py # SEO keyword analysis
│   │   └── competitor.py       # Competitor channel analysis
│   ├── scriptwriting/          # AI scriptwriting
│   │   ├── script_generator.py # LLM-powered script generation
│   │   ├── templates.py        # Video format templates
│   │   └── seo_optimizer.py    # Title/description/tag optimization
│   ├── voiceover/              # AI voiceover
│   │   ├── tts_engine.py       # ElevenLabs + pyttsx3 fallback
│   │   └── audio_processor.py  # Normalization, noise reduction
│   └── video/                  # Video editing
│       ├── editor.py           # Remotion render orchestrator
│       └── asset_manager.py    # Raw materials cataloguing
├── remotion/                   # Remotion video project (Node.js)
│   ├── src/
│   │   ├── index.tsx           # Entry point
│   │   └── Video.tsx           # Video compositions
│   └── package.json
├── utils/                      # Shared utilities
│   ├── logger.py               # Rich console + file logging
│   └── file_helpers.py         # JSON/YAML/text I/O
├── raw_materials/              # Source assets (images, clips, music)
├── final_renders/              # Rendered output videos
├── main.py                     # CLI entry point
├── pyproject.toml              # Python project config
├── requirements.txt            # Dependencies
├── .env.example                # Environment template
└── .gitignore
```

## 🚀 Quick Start

### 1. Clone & Install

```bash
cd youtube-automation
python -m venv .venv
.venv\Scripts\activate          # Windows
pip install -r requirements.txt
```

### 2. Configure Environment

```bash
cp .env.example .env
# Edit .env with your API keys (OpenAI, YouTube, ElevenLabs)
```

### 3. Run the Pipeline

```bash
# Full pipeline
python main.py run --topic "10 AI Tools for 2026" --tone casual --length medium

# Individual stages
python main.py research --topic "AI Automation"
python main.py script --topic "Python Tips" --tone educational
python main.py voiceover scripts/my_script.txt --voice adam
python main.py render --project-dir ./remotion
```

### 4. Launch Dashboard

Open `dashboard/index.html` in your browser for the visual control center.

### 5. Setup Remotion (Video Rendering)

```bash
cd remotion
npm install
npx remotion studio   # Live preview
npx remotion render MainVideo out/video.mp4
```

## 📦 Pipeline Stages

| Stage | Module | Description |
|-------|--------|-------------|
| 🔍 Research | `modules/research/` | Discover trending topics, analyze keywords, study competitors |
| ✍️ Script | `modules/scriptwriting/` | AI-generated scripts with SEO optimization |
| 🎙️ Voiceover | `modules/voiceover/` | ElevenLabs TTS with audio post-processing |
| 🎬 Video | `modules/video/` | Remotion-based video rendering with asset management |

## 🔑 Required API Keys

| Service | Purpose | Get Key |
|---------|---------|---------|
| OpenAI | Script generation | [platform.openai.com](https://platform.openai.com) |
| YouTube Data API | Trend research | [console.cloud.google.com](https://console.cloud.google.com) |
| ElevenLabs | Voiceover TTS | [elevenlabs.io](https://elevenlabs.io) |

## 📄 License

MIT License — see [LICENSE](LICENSE) for details.
