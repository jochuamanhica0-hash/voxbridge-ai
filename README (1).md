# VoxBridge AI

**Voice Computer Control + AI Speech Training — Integrated Assistive Technology Platform**

> The assistive tool IS the therapy. Every voice command trains your speech.

---

## What Is This?

VoxBridge AI is an integrated platform that combines two capabilities into one system:

1. **Voice Computer Control** — lets people with speech or motor disabilities operate a computer entirely through voice commands
2. **AI Speech Training** — provides real-time pronunciation feedback and personalized therapy exercises

The key innovation: these two functions share the same speech processing pipeline. When a user gives a voice command to open a browser, the system simultaneously analyzes their pronunciation, tracks improvement over time, and adapts difficulty. Using the computer *is* the therapy.

## Why Does This Exist?

- 1.2 million registered disabled people in Taiwan, with hearing/speech impairment among the top 3 categories
- 727,000+ disabled people in Mozambique, virtually zero speech therapists in the entire country
- Speech therapy utilization is critically low even in developed healthcare systems (5.3% of stroke patients in Taiwan)
- Existing solutions are either voice control OR speech training — never both integrated

## Target Users

- People with speech disabilities (dysarthria, apraxia, aphasia)
- Stroke survivors in speech rehabilitation
- Children with developmental speech delays
- Deaf/hard-of-hearing individuals learning spoken language
- Aging adults with voice deterioration

---

## Architecture Overview

```
┌─────────────────────────────────────────────────────┐
│                   VoxBridge AI App                     │
│                                                       │
│  ┌──────────────┐    ┌──────────────────────────┐    │
│  │  Voice Input  │───▶│  Speech Processing Core   │    │
│  │  (Microphone) │    │  (Whisper / Custom ASR)   │    │
│  └──────────────┘    └──────────┬───────────────┘    │
│                                  │                     │
│                    ┌─────────────┼──────────────┐     │
│                    ▼             ▼              ▼     │
│           ┌──────────────┐ ┌──────────┐ ┌──────────┐ │
│           │ Command       │ │ Pronunci-│ │ Progress │ │
│           │ Interpreter   │ │ ation    │ │ Tracker  │ │
│           │ (OS Control)  │ │ Analyzer │ │ (DB)     │ │
│           └──────┬───────┘ └────┬─────┘ └────┬─────┘ │
│                  │              │             │       │
│                  ▼              ▼             ▼       │
│           ┌──────────────┐ ┌──────────┐ ┌──────────┐ │
│           │ System        │ │ Feedback │ │ Reports  │ │
│           │ Actions       │ │ Engine   │ │ & Stats  │ │
│           │ (keyboard,    │ │ (TTS +   │ │ (Charts, │ │
│           │  mouse, apps) │ │  visual) │ │  export) │ │
│           └──────────────┘ └──────────┘ └──────────┘ │
│                                                       │
│  ┌────────────────────────────────────────────────┐  │
│  │           MCP Server Interface                   │  │
│  │  (Exposes tools for LLM-driven therapy agents)  │  │
│  └────────────────────────────────────────────────┘  │
└─────────────────────────────────────────────────────┘
```

## Tech Stack

| Layer | Technology | Why |
|-------|-----------|-----|
| Speech-to-Text | OpenAI Whisper (local via whisper.cpp) | Multilingual, runs offline, MIT license |
| Text-to-Speech | Kokoro / Piper | Open source, offline capable, multiple languages |
| Pronunciation Scoring | Custom model + SpeechBrain | Phoneme-level accuracy assessment |
| Voice Activity Detection | Silero VAD | Lightweight, accurate, open source |
| OS Control | pyautogui + platform APIs | Cross-platform keyboard/mouse/app control |
| Backend | Python (FastAPI) | Async, fast, good ML ecosystem |
| Frontend | Electron + React | Cross-platform desktop app |
| Mobile | React Native | iOS + Android for therapy exercises |
| Database | SQLite (local) / PostgreSQL (cloud) | Offline-first with sync capability |
| MCP Server | TypeScript (@modelcontextprotocol/sdk) | Enables LLM-powered therapy agents |

## Project Structure

```
voxbridge-ai/
├── README.md
├── SPECIFICATION.md
├── LICENSE
├── .env.example
│
├── core/                       # Shared speech processing
│   ├── asr/                    # Automatic Speech Recognition
│   │   ├── whisper_engine.py   # Whisper integration
│   │   ├── streaming.py        # Real-time streaming ASR
│   │   └── mandarin_tones.py   # Mandarin tone detection
│   ├── tts/                    # Text-to-Speech
│   │   ├── kokoro_engine.py    # Kokoro TTS integration
│   │   └── piper_engine.py     # Piper TTS fallback
│   ├── pronunciation/          # Pronunciation analysis
│   │   ├── scorer.py           # Phoneme-level scoring
│   │   ├── tone_analyzer.py    # Mandarin tone accuracy
│   │   └── feedback.py         # Generate improvement suggestions
│   └── vad/                    # Voice Activity Detection
│       └── silero_vad.py       # Silence/speech detection
│
├── voice_control/              # Computer control module
│   ├── command_parser.py       # Parse voice into OS commands
│   ├── command_registry.py     # Register custom commands
│   ├── os_actions.py           # Execute system actions
│   ├── app_launcher.py         # Open/switch applications
│   └── dictation.py            # Free-form text dictation
│
├── speech_training/            # Therapy module
│   ├── exercises/              # Exercise generators
│   │   ├── word_repetition.py
│   │   ├── sentence_reading.py
│   │   ├── tone_practice.py    # Mandarin-specific
│   │   └── conversation.py     # Guided dialogue practice
│   ├── adaptive_engine.py      # Adjusts difficulty based on progress
│   ├── session_manager.py      # Manages therapy sessions
│   └── gamification.py         # Points, streaks, achievements
│
├── progress/                   # Progress tracking
│   ├── models.py               # Database models
│   ├── tracker.py              # Record scores over time
│   ├── reports.py              # Generate progress reports
│   └── export.py               # Export for therapists (PDF/CSV)
│
├── mcp_server/                 # MCP server for LLM integration
│   ├── src/
│   │   ├── index.ts            # MCP server entry point
│   │   ├── tools/              # MCP tool definitions
│   │   │   ├── speech_tools.ts
│   │   │   ├── exercise_tools.ts
│   │   │   └── progress_tools.ts
│   │   └── types/
│   └── package.json
│
├── app/                        # Desktop application
│   ├── electron/               # Electron main process
│   ├── src/                    # React frontend
│   │   ├── components/
│   │   │   ├── VoiceControl/
│   │   │   ├── SpeechTraining/
│   │   │   ├── Dashboard/
│   │   │   └── Settings/
│   │   ├── hooks/
│   │   └── utils/
│   └── package.json
│
├── mobile/                     # Mobile app (therapy exercises)
│   ├── src/
│   └── package.json
│
├── server/                     # Cloud API (optional)
│   ├── api/
│   ├── auth/
│   └── sync/
│
├── scripts/                    # Dev & deployment scripts
│   ├── setup.sh
│   ├── download_models.sh
│   └── build.sh
│
├── tests/
│   ├── core/
│   ├── voice_control/
│   ├── speech_training/
│   └── integration/
│
├── docs/
│   ├── api/
│   ├── deployment/
│   └── contributing.md
│
├── requirements.txt
├── pyproject.toml
└── docker-compose.yml
```

## Quick Start

```bash
# Clone the repository
git clone https://github.com/your-org/voxbridge-ai.git
cd voxbridge-ai

# Run setup (downloads Whisper model, installs dependencies)
chmod +x scripts/setup.sh
./scripts/setup.sh

# Copy environment variables
cp .env.example .env

# Start the backend
cd core
python -m uvicorn server:app --reload --port 8000

# In another terminal, start the desktop app
cd app
npm install
npm run dev
```

## Key Commands (Voice Control)

| Voice Command | Action |
|---|---|
| "Open browser" | Launches default web browser |
| "Type hello world" | Types text via keyboard simulation |
| "Click search" | Clicks UI element matching "search" |
| "Scroll down" | Scrolls the active window |
| "Switch to [app]" | Alt-tabs to specified application |
| "Start training" | Switches to speech therapy mode |
| "Show my progress" | Opens the progress dashboard |

## Supported Languages

| Language | Voice Control | Speech Training | Pronunciation Scoring |
|---|---|---|---|
| Mandarin Chinese (Traditional) | Yes | Yes | Yes (with tone analysis) |
| English | Yes | Yes | Yes |
| Portuguese | Yes | Yes | Planned |
| More languages | Via Whisper | Extensible | Extensible |

## Contributing

See [docs/contributing.md](docs/contributing.md) for development guidelines.

## License

MIT License — see [LICENSE](LICENSE) for details.

## Competition

This project is being developed for the **2026 MCUT International Youth Entrepreneurship Competition**. See our [business proposal](docs/business_proposal.md) for market analysis and monetization strategy.

---

Built with purpose. Built for people who deserve to be heard.
