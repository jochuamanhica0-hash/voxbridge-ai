VOXBRIDGE AI – TECHNICAL SPECIFICATION & DEVELOPMENT ROADMAP
Document Version: 1.0
Date: March 4, 2026
Project: Ming Chi University of Technology – International Youth Entrepreneurship Competition
Team: [Your Team Name]

1. EXECUTIVE SUMMARY
VoxBridge AI is an integrated platform combining voice-based computer control with AI-powered speech therapy. The core innovation is the "therapeutic loop": every voice command also serves as a pronunciation exercise, providing real-time feedback that helps users improve their speech while controlling their devices.

Aspect	Detail
Primary Users	Individuals with speech disabilities, stroke patients, children with articulation disorders
Target Markets	Taiwan (initial revenue), Mozambique (social impact), Lusophone Africa (scale)
Key Innovation	Integration of assistive control + therapeutic feedback in one seamless loop
Competition Goal	Working MVP by May 2026 for demo at Ming Chi University
2. CORE FEATURES (MVP SCOPE)
Feature	Description
Voice Command Recognition	Wake word detection ("Hey Vox") + speech-to-text conversion
Command Execution	System actions: open apps, adjust volume, click, type, scroll
Pronunciation Scoring	Phoneme-level analysis with score (0-100) and corrective feedback
Therapeutic Loop	Display transcription, highlight errors, offer "Try again" practice
User Dashboard	Track progress over time, view frequently mispronounced words
Offline Mode	Core functionality works without internet (on-device models)
Language Support	Mandarin Chinese (primary), English (secondary)
3. TECHNOLOGY STACK
Layer	Technology	Purpose
Frontend	Tauri (Rust + HTML/JS)	Lightweight, secure desktop application
Backend	Python 3.9+	AI processing, system control, database
Wake Word	Porcupine (Picovoice)	On-device wake word detection
Speech-to-Text	faster-whisper (OpenAI Whisper)	Offline Mandarin/English transcription
Pronunciation	Wav2Vec2-BERT (Hugging Face)	Phoneme recognition and scoring
Text-to-Speech	Coqui TTS	Auditory feedback (optional)
System Control	PyAutoGUI + platform modules	Keyboard/mouse simulation
Database	SQLite	Local progress tracking
IPC Communication	FastAPI + WebSockets	Frontend-backend communication
Packaging	PyInstaller + Tauri bundler	Standalone executables
4. SYSTEM ARCHITECTURE DIAGRAM
text
┌─────────────────────────────────────────────────────────────┐
│                    FRONTEND (TAURI)                          │
│  ┌─────────────┐  ┌─────────────┐  ┌─────────────────────┐  │
│  │ Main Control│  │ Progress    │  │ Practice Mode       │  │
│  │ Interface   │  │ Dashboard   │  │ Exercise Manager    │  │
│  └─────────────┘  └─────────────┘  └─────────────────────┘  │
└─────────────────────────┬───────────────────────────────────┘
                          │ WebSocket / HTTP
                          ▼
┌─────────────────────────────────────────────────────────────┐
│                    BACKEND (PYTHON)                          │
│  ┌─────────────────────────────────────────────────────┐   │
│  │              AUDIO PIPELINE                          │   │
│  │  ┌─────────┐  ┌─────────┐  ┌─────────────────────┐  │   │
│  │  │Wake Word│→│   STT   │→│ Command Parser       │  │   │
│  │  │Detector │  │(Whisper)│  │                     │  │   │
│  │  └─────────┘  └─────────┘  └──────────┬──────────┘  │   │
│  │                                        ▼              │   │
│  │  ┌─────────┐  ┌─────────────────────┐  ┌──────────┐  │   │
│  │  │System   │←│   Intent Mapping     │←│ Command  │  │   │
│  │  │Controller│ │                      │ │ Execution│  │   │
│  │  └─────────┘  └─────────────────────┘  └──────────┘  │   │
│  │                                                        │   │
│  │  ┌─────────────────────────────────────┐              │   │
│  │  │      PRONUNCIATION PIPELINE          │              │   │
│  │  │  ┌─────────┐  ┌─────────┐  ┌──────┐  │              │   │
│  │  │  │Audio    │→│Phoneme  │→│Score │  │              │   │
│  │  │  │Buffer   │ │Aligner  │ │Engine│  │              │   │
│  │  │  └─────────┘  └─────────┘  └──────┘  │              │   │
│  │  └─────────────────────────────────────┘              │   │
│  └─────────────────────────────────────────────────────┘   │
│                                                            │
│  ┌─────────────────────────────────────────────────────┐   │
│  │              DATA LAYER                               │   │
│  │  ┌─────────────┐  ┌─────────────────────────────┐   │   │
│  │  │ SQLite DB   │  │ Progress Logger & Analytics │   │   │
│  │  └─────────────┘  └─────────────────────────────┘   │   │
│  └─────────────────────────────────────────────────────┘   │
└─────────────────────────────────────────────────────────────┘
5. DATA FLOW – VOICE COMMAND MODE
text
Step 1: WAKE WORD
       ↓
Step 2: AUDIO RECORDING (2-5 seconds)
       ↓
Step 3: SPEECH-TO-TEXT (Whisper)
       ↓
Step 4: COMMAND PARSING
       ├─→ If command recognized → Execute system action
       └─→ If not recognized → Show "Command not understood"
       ↓
Step 5: PRONUNCIATION SCORING (parallel processing)
       ├─→ Phoneme alignment
       ├─→ Score calculation (0-100)
       └─→ Error detection (mispronounced phonemes)
       ↓
Step 6: FEEDBACK DISPLAY
       ├─→ Transcribed text
       ├─→ Score with color coding (red/yellow/green)
       ├─→ Highlighted errors
       └─→ "Practice this phrase" button
       ↓
Step 7: LOGGING
       └─→ Save to SQLite (timestamp, phrase, score, errors)
6. DATA FLOW – THERAPY/PRACTICE MODE
text
Step 1: USER SELECTS EXERCISE
       ├─→ Pre-defined word lists (by difficulty)
       ├─→ Custom phrases
       └─→ Recent commands with low scores
       ↓
Step 2: PROMPT DISPLAYED
       ├─→ Text shown on screen
       └─→ Optional: TTS audio playback
       ↓
Step 3: USER SPEAKS PHRASE
       ↓
Step 4: PRONUNCIATION SCORING (as above)
       ↓
Step 5: DETAILED FEEDBACK
       ├─→ Word-by-word breakdown
       ├─→ Tone analysis (for Mandarin)
       ├─→ Tips for improvement
       └─→ Record/playback user's audio
       ↓
Step 6: PROGRESS TRACKING
       ├─→ Update skill level
       ├─→ Unlock harder exercises
       └─→ Show improvement graph
7. DETAILED MODULE SPECIFICATIONS
7.1 Wake Word Detector
Library: Porcupine (Picovoice)

Wake Word: "Hey Vox" (custom training optional)

Sensitivity: Configurable (0.0-1.0), default 0.5

Implementation:

python
import pvporcupine

porcupine = pvporcupine.create(
    keywords=["hey vox"],
    sensitivities=[0.5]
)
7.2 Speech-to-Text Engine
Model: faster-whisper (base model, ~75MB)

Languages: Mandarin (zh), English (en)

Auto-detect: Use language detection or manual setting

Implementation:

python
from faster_whisper import WhisperModel

model = WhisperModel("base", device="cpu", compute_type="int8")
segments, info = model.transcribe(audio_file, language="zh")
text = " ".join([segment.text for segment in segments])
7.3 Command Parser & Intent Mapping
Approach: Rule-based keyword matching (simpler for MVP)

Command Categories:

Category	Example Phrases	System Action
Application	"open browser", "launch word", "start spotify"	Launch program
Volume	"volume up", "louder", "mute", "volume 50"	Adjust system volume
Navigation	"scroll down", "scroll up", "go back"	Simulate keys/mouse
Typing	"type hello world", "enter"	Keyboard input
Click	"click", "double click", "right click"	Mouse clicks
System	"shutdown", "restart", "sleep"	OS commands
Fallback: If no match, show "Command not recognized" and offer to add custom command

7.4 System Controller
Cross-platform wrappers:

python
import subprocess
import platform
import pyautogui

class SystemController:
    def __init__(self):
        self.os = platform.system()
    
    def open_app(self, app_name):
        if self.os == "Windows":
            subprocess.Popen(f"start {app_name}", shell=True)
        elif self.os == "Darwin":  # macOS
            subprocess.Popen(["open", "-a", app_name])
        else:  # Linux
            subprocess.Popen([app_name])
    
    def volume_up(self):
        if self.os == "Windows":
            # Use Windows API or keyboard shortcut
            pyautogui.press('volumeup')
        # ... etc.
7.5 Pronunciation Scorer
Model: Wav2Vec2-BERT fine-tuned for Mandarin

Forced Alignment: Montreal Forced Aligner or CTC segmentation

Scoring Algorithm:

python
def calculate_pronunciation_score(reference_text, audio, sample_rate):
    # 1. Get reference phonemes from lexicon
    reference_phonemes = text_to_phonemes(reference_text)
    
    # 2. Get predicted phonemes from audio
    predicted_phonemes = wav2vec2_predict(audio)
    
    # 3. Align sequences
    alignment = align_phonemes(reference_phonemes, predicted_phonemes)
    
    # 4. Calculate per-phoneme accuracy
    correct = 0
    total = len(alignment)
    for ref, pred in alignment:
        if phoneme_match(ref, pred, tolerance=0.8):
            correct += 1
    
    # 5. Overall score (0-100)
    score = (correct / total) * 100
    
    # 6. Identify problem phonemes
    errors = [ref for ref, pred in alignment if not phoneme_match(ref, pred)]
    
    return score, errors
Mandarin-specific considerations:

Tone accuracy (separate scoring)

Initial/final distinction

Common error patterns (e.g., zh/ch/sh confusion)

7.6 Frontend (Tauri)
Main Window Components:

Component	Function
Status Bar	Wake word listening indicator, microphone level
Command Display	Shows last transcribed command
Score Card	Large score display with color (red<60, yellow 60-80, green>80)
Feedback Panel	Word-by-word breakdown with error highlighting
Practice Button	"Practice this phrase" – enters practice mode
Dashboard Tab	Progress charts, history, achievements
Settings Tab	Language, sensitivity, commands, models
Wireframe Concept:

text
┌─────────────────────────────────────────────┐
│  VOXBRIDGE AI                      [⚙️]    │
├─────────────────────────────────────────────┤
│  🎤 [Listening for "Hey Vox"...]            │
├─────────────────────────────────────────────┤
│  ┌─────────────────────────────────────┐   │
│  │  You said:                          │   │
│  │  "打开浏览器" (open browser)         │   │
│  │                                     │   │
│  │  Score: 78%  [🟡 Good]              │   │
│  │                                     │   │
│  │  Word breakdown:                    │   │
│  │  • 打开 (dǎ kāi)    85%  ✓          │   │
│  │  • 浏览 (liú lǎn)   72%  ⚠ tone     │   │
│  │  • 器 (qì)          76%  ⚠ final    │   │
│  │                                     │   │
│  │  [ Practice this phrase ]           │   │
│  └─────────────────────────────────────┘   │
│                                             │
│  [Home] [Progress] [Practice] [Settings]   │
└─────────────────────────────────────────────┘
7.7 Database Schema (SQLite)
sql
CREATE TABLE users (
    id INTEGER PRIMARY KEY,
    name TEXT,
    created_at DATETIME DEFAULT CURRENT_TIMESTAMP
);

CREATE TABLE sessions (
    id INTEGER PRIMARY KEY,
    user_id INTEGER,
    start_time DATETIME,
    end_time DATETIME,
    FOREIGN KEY(user_id) REFERENCES users(id)
);

CREATE TABLE utterances (
    id INTEGER PRIMARY KEY,
    session_id INTEGER,
    timestamp DATETIME,
    text TEXT,
    command_recognized BOOLEAN,
    command_executed TEXT,
    audio_path TEXT,
    FOREIGN KEY(session_id) REFERENCES sessions(id)
);

CREATE TABLE pronunciation_scores (
    id INTEGER PRIMARY KEY,
    utterance_id INTEGER,
    overall_score INTEGER,
    phoneme_details TEXT,  -- JSON of phoneme-level scores
    error_patterns TEXT,    -- JSON of common errors
    FOREIGN KEY(utterance_id) REFERENCES utterances(id)
);

CREATE TABLE exercises (
    id INTEGER PRIMARY KEY,
    name TEXT,
    language TEXT,
    difficulty INTEGER,  -- 1-5
    phrases TEXT  -- JSON array of phrases
);

CREATE TABLE practice_history (
    id INTEGER PRIMARY KEY,
    user_id INTEGER,
    exercise_id INTEGER,
    phrase TEXT,
    score INTEGER,
    attempted_at DATETIME,
    FOREIGN KEY(user_id) REFERENCES users(id),
    FOREIGN KEY(exercise_id) REFERENCES exercises(id)
);
8. DEVELOPMENT ROADMAP (8 WEEKS)
Week 1: Foundation (March 9-15)
Set up Git repository

Install development environment (Python, Node, Rust)

Create basic project structure

Implement simple "Hello World" Tauri app

Set up FastAPI backend with WebSocket

Create SQLite database with schema

Week 2: Voice Control Core (March 16-22)
Integrate Porcupine wake word detector

Implement audio recording and buffering

Integrate faster-whisper STT

Create basic command parser (open apps, volume)

Implement system controller for your primary OS

Test end-to-end: wake word → STT → command execution

Week 3: Pronunciation Scoring (March 23-29)
Research and select pronunciation model

Implement phoneme lexicon for Mandarin

Create forced alignment module

Develop scoring algorithm

Test with sample recordings

Document accuracy metrics

Week 4: Integration & Frontend (March 30-April 5)
Connect pronunciation scorer to audio pipeline

Design frontend UI (Figma or similar)

Implement main control interface

Display transcription and score in real-time

Add color-coded feedback (red/yellow/green)

Week 5: Practice Mode & Progress Tracking (April 6-12)
Create exercise library (pre-defined phrases)

Implement practice mode UI

Add TTS for exercise prompts

Build progress dashboard with charts

Implement data logging to SQLite

Week 6: Polish & Offline Mode (April 13-19)
Bundle all models inside app package

Ensure no internet required for core features

Add error handling and edge cases

Improve UI/UX (accessibility, large buttons)

Cross-platform testing (Windows, macOS)

Week 7: Competition Prep (April 20-26)
Create demo script (6 minutes)

Record backup demo video

Prepare Q&A responses (especially Voiceitt comparison)

Design poster (A0, English)

Create presentation slides (20 slides max)

Week 8: Final Polish & Submission (April 27-May 4)
Final bug fixes

Practice pitch with team

Upload final materials by May 4 deadline

Prepare for May 9 finals

9. API INTEGRATION DETAILS
9.1 Frontend-Backend Communication (WebSocket)
javascript
// Frontend (Tauri) - Connect to backend
const socket = new WebSocket('ws://localhost:8000/ws');

socket.onmessage = (event) => {
    const data = JSON.parse(event.data);
    if (data.type === 'transcription') {
        updateCommandDisplay(data.text);
    } else if (data.type === 'score') {
        updateScoreDisplay(data.score, data.details);
    } else if (data.type === 'command_executed') {
        showConfirmation(data.command);
    }
};

// Send audio data
function sendAudio(audioBlob) {
    socket.send(JSON.stringify({
        type: 'audio',
        data: audioBlob
    }));
}
python
# Backend (FastAPI WebSocket)
@app.websocket("/ws")
async def websocket_endpoint(websocket: WebSocket):
    await websocket.accept()
    while True:
        data = await websocket.receive_json()
        if data['type'] == 'audio':
            # Process audio
            text = await stt_model.transcribe(data['data'])
            await websocket.send_json({
                'type': 'transcription',
                'text': text
            })
            # Parse command
            command = parse_command(text)
            if command:
                execute_command(command)
                await websocket.send_json({
                    'type': 'command_executed',
                    'command': command
                })
            # Score pronunciation
            score, details = await pronunciation_scorer.score(data['data'], text)
            await websocket.send_json({
                'type': 'score',
                'score': score,
                'details': details
            })
10. INSTALLATION & SETUP GUIDE
10.1 Prerequisites
Python 3.9 or higher

Node.js 18+ (for Tauri)

Rust (install via curl --proto '=https' --tlsv1.2 -sSf https://sh.rustup.rs | sh)

Git

4GB RAM minimum (8GB recommended)

10.2 Clone Repository
bash
git clone https://github.com/yourusername/voxbridge-ai.git
cd voxbridge-ai
10.3 Backend Setup
bash
# Create virtual environment
python -m venv venv
# Activate (Windows)
venv\Scripts\activate
# Activate (macOS/Linux)
source venv/bin/activate

# Install dependencies
pip install -r requirements.txt

# Download models (script provided)
python scripts/download_models.py
10.4 Frontend Setup
bash
cd frontend
npm install
npm run tauri dev  # For development
10.5 Configuration
Create config.yaml in project root:

yaml
wake_word:
  keyword: "hey vox"
  sensitivity: 0.5

stt:
  model: "base"
  language: "zh"  # or "en"
  device: "cpu"

pronunciation:
  model: "wav2vec2-large-xlsr-53-chinese-zh-cn"
  lexicon: "data/mandarin_lexicon.txt"

database:
  path: "data/voxbridge.db"

logging:
  level: "INFO"
  file: "logs/voxbridge.log"
10.6 Run Application
bash
# Start backend (in one terminal)
python main.py

# Start frontend (in another terminal)
cd frontend
npm run tauri dev
11. DEPENDENCIES (requirements.txt)
txt
# Core
fastapi==0.115.0
uvicorn[standard]==0.30.0
websockets==12.0

# Speech
faster-whisper==1.0.0
pvporcupine==3.0.2
torch==2.2.0
transformers==4.36.0
datasets==2.16.0
librosa==0.10.1
soundfile==0.12.1
pydub==0.25.1

# System Control
pyautogui==0.9.54
pynput==1.7.6
pygetwindow==0.0.9

# Database
sqlite3  # built-in

# Utilities
numpy==1.26.0
pyyaml==6.0.1
python-dotenv==1.0.0
loguru==0.7.2
pypinyin==0.51.0  # For Mandarin phonemes

# Optional (for development)
jupyter==1.0.0
matplotlib==3.8.0
pytest==8.0.0
12. FILE STRUCTURE
text
voxbridge-ai/
├── README.md
├── requirements.txt
├── config.yaml
├── main.py                      # Backend entry point
├── scripts/
│   ├── download_models.py       # Download ML models
│   └── test_audio.py            # Testing utilities
├── src/
│   ├── wake_word/
│   │   ├── __init__.py
│   │   └── detector.py
│   ├── stt/
│   │   ├── __init__.py
│   │   └── transcriber.py
│   ├── pronunciation/
│   │   ├── __init__.py
│   │   ├── scorer.py
│   │   ├── aligner.py
│   │   └── lexicon.py
│   ├── command/
│   │   ├── __init__.py
│   │   ├── parser.py
│   │   └── executor.py
│   ├── system/
│   │   ├── __init__.py
│   │   └── controller.py
│   ├── database/
│   │   ├── __init__.py
│   │   └── db_manager.py
│   └── api/
│       ├── __init__.py
│       └── websocket.py
├── data/
│   ├── lexicon/
│   │   └── mandarin_lexicon.txt
│   ├── exercises/
│   │   └── beginner.json
│   └── database/
│       └── voxbridge.db
├── models/                      # Downloaded models (gitignored)
│   ├── whisper-base/
│   └── wav2vec2-chinese/
├── logs/
│   └── voxbridge.log
├── tests/
│   ├── test_stt.py
│   ├── test_pronunciation.py
│   └── test_commands.py
└── frontend/                     # Tauri app
    ├── src/
    │   ├── main.js
    │   ├── App.svelte            # or React/Vue
    │   └── assets/
    ├── public/
    ├── package.json
    ├── tauri.conf.json
    └── src-tauri/
        ├── Cargo.toml
        └── src/
            └── main.rs
13. RISK ASSESSMENT & MITIGATION
Risk	Impact	Mitigation
Model accuracy too low	High – poor user experience	Start with cloud API for MVP, research better on-device models; collect user data to fine-tune
Offline models too large	Medium – app size >500MB	Use quantized models (int8); allow separate download
Latency >2 seconds	Medium – feels sluggish	Optimize with faster-whisper, use smaller models, implement streaming
Cross-platform bugs	Medium – demo fails on competition machine	Test early on target OS; have backup video
Mandarin tone scoring	High – core differentiator	Dedicate research time; consult linguistics resources
Voiceitt comparison	Low – we have unique angle	Prepare crisp 30-second answer (integration + Mandarin focus)
14. DEMO SCRIPT OUTLINE (6 MINUTES)
Time	Section	Content
0:00-0:30	Hook	Show someone struggling to communicate → "What if their voice could also heal?"
0:30-1:15	Problem	1 billion people with disabilities; speech therapy access is limited; existing tools are separate (control OR therapy)
1:15-2:00	Solution	VoxBridge AI – integrated platform where every voice command is speech therapy
2:00-3:30	Live Demo	1. Wake word → "open browser" → shows score (78%)
2. Practice mode → repeat phrase → score improves (85%)
3. Dashboard – progress tracking
3:30-4:15	Business Model	Taiwan: NHI subsidies, hospitals, special education
Mozambique: NGOs, government partnerships
Scalable to Lusophone Africa
4:15-5:00	Market & Competition	Assistive tech market growing 15% annually
Unlike Voiceitt (recognition only), we integrate therapy
Unlike Constant Therapy (exercises only), we add control
5:00-5:30	Team	Introduce members, roles, passion
5:30-6:00	Ask & Close	Seeking NT$1M seed funding to pilot in 3 hospitals
Join us in giving everyone a voice
15. Q&A PREPARATION
Q: How is this different from Voiceitt?
A: Voiceitt focuses on recognizing non-standard speech. We integrate that recognition with structured speech therapy, creating a feedback loop. Also, we're optimized for Mandarin Chinese tones—a market they don't serve.

Q: Can you really build this?
A: We're using proven open-source models (Whisper, Wav2Vec2) and integrating them in a novel way. Our MVP focuses on the core loop; we'll refine with user testing.

Q: Why Taiwan and Mozambique?
A: Taiwan gives us revenue through NHI subsidies and hospital partnerships. Mozambique gives us social impact and a pathway to Lusophone Africa. This dual-market strategy de-risks our business.

Q: What about privacy?
A: All processing is on-device. No audio leaves the user's computer. We comply with GDPR and Taiwan's data protection laws.

Q: How will you get users?
A: Taiwan: partner with Chang Gung Hospital for stroke rehabilitation trials. Mozambique: work with FAMOD (disability umbrella organization) to reach rehabilitation centers.

16. APPENDIX: MANDARIN PHONEME LEXICON SAMPLE
text
# Format: word (pinyin) → phoneme sequence
# Tones indicated by numbers 1-5 (5 = neutral)

妈妈 (mā ma) → m a1 m a5
爸爸 (bà ba) → b a4 b a5
你好 (nǐ hǎo) → n i3 h ao3
谢谢 (xiè xie) → x ie4 x ie5
打开 (dǎ kāi) → d a3 k ai1
浏览器 (liú lǎn qì) → l iu2 l an3 q i4
电脑 (diàn nǎo) → d ian4 n ao3
声音 (shēng yīn) → sh eng1 y in1
17. CONCLUSION
This specification provides a complete blueprint for building VoxBridge AI. The architecture is modular, the technology choices are proven, and the roadmap is realistic for an 8‑week sprint. With focused execution, your team can deliver an impressive MVP that clearly demonstrates the core innovation: the seamless integration of voice control and speech therapy.

Good luck with the competition! 🚀