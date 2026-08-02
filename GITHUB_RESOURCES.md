# GITHUB_RESOURCES.md — Open Source Tools, MCPs, and Libraries

Everything you need to build VoxBridge AI, organized by function.

---

## 1. Speech-to-Text (ASR) — Core Engine

### Primary

| Repo | Stars | Description | Why Use It |
|---|---|---|---|
| [openai/whisper](https://github.com/openai/whisper) | 75k+ | OpenAI's speech recognition model, 99 languages | Your main ASR engine. MIT license, strong Mandarin support |
| [ggerganov/whisper.cpp](https://github.com/ggerganov/whisper.cpp) | 36k+ | C/C++ port of Whisper, runs on CPU | Offline deployment, low-resource devices (Mozambique), mobile |
| [SYSTRAN/faster-whisper](https://github.com/SYSTRAN/faster-whisper) | 13k+ | 4x faster Whisper using CTranslate2 | Production speed on desktop |
| [collabora/WhisperLive](https://github.com/collabora/WhisperLive) | 3k+ | Real-time streaming transcription | Live voice control needs streaming ASR |

### Supplementary

| Repo | Description | Use Case |
|---|---|---|
| [m-bain/whisperX](https://github.com/m-bain/whisperX) | Word-level timestamps + speaker diarization | Precise phoneme timing for scoring |
| [jianfch/stable-ts](https://github.com/jianfch/stable-ts) | Stabilized timestamps for Whisper | Better alignment for pronunciation scoring |
| [sindresorhus/awesome-whisper](https://github.com/sindresorhus/awesome-whisper) | Curated list of Whisper tools | Reference for ecosystem |

---

## 2. Text-to-Speech (TTS) — Feedback Voice

| Repo | Description | Why Use It |
|---|---|---|
| [rhasspy/piper](https://github.com/rhasspy/piper) | Fast, local TTS engine, many languages | Offline TTS for Mozambique, low latency |
| [hexgrad/kokoro](https://github.com/hexgrad/kokoro) | High-quality open TTS, ranked #1 in TTS Arena | Best quality for desktop feedback |
| [WhisperSpeech/WhisperSpeech](https://github.com/WhisperSpeech/WhisperSpeech) | Open TTS built by inverting Whisper | Voice cloning for personalized feedback |
| [coqui-ai/TTS](https://github.com/coqui-ai/TTS) | Multi-language TTS with voice cloning | Alternative TTS with good Chinese support |
| [speaches-ai/speaches](https://github.com/speaches-ai/speaches) | OpenAI-compatible STT+TTS server | Drop-in server for both STT and TTS |

---

## 3. Pronunciation Assessment & Scoring

| Repo | Description | Why Use It |
|---|---|---|
| [Thiagohgl/ai-pronunciation-trainer](https://github.com/Thiagohgl/ai-pronunciation-trainer) | AI pronunciation assessment with Whisper | Direct reference architecture for scoring |
| [speechbrain/speechbrain](https://github.com/speechbrain/speechbrain) | Full speech toolkit (ASR, TTS, scoring, enhancement) | Phoneme-level analysis, speaker verification |
| [jimbozhang/speechocean762](https://github.com/jimbozhang/speechocean762) | Non-native English pronunciation scoring dataset | Train/benchmark your scoring model |
| [speechsuper/SpeechSuper-API-Samples](https://github.com/speechsuper/SpeechSuper-API-Samples) | Pronunciation assessment API for 8 languages | Reference for scoring API design |
| [kaldi-asr/kaldi](https://github.com/kaldi-asr/kaldi) | Industry-standard speech recognition toolkit | Forced alignment for phoneme-level scoring |
| [MontrealCorpusTools/Montreal-Forced-Aligner](https://github.com/MontrealCorpusTools/Montreal-Forced-Aligner) | Forced alignment tool | Align audio to phonemes for precise scoring |

---

## 4. Voice Activity Detection (VAD)

| Repo | Description | Why Use It |
|---|---|---|
| [snakers4/silero-vad](https://github.com/snakers4/silero-vad) | Pre-trained VAD, number detector, language classifier | Know when user starts/stops speaking |
| [wiseman/py-webrtcvad](https://github.com/wiseman/py-webrtcvad) | Python wrapper for WebRTC VAD | Lightweight alternative |

---

## 5. Mandarin Chinese Specific

| Repo | Description | Why Use It |
|---|---|---|
| [fxsjy/jieba](https://github.com/fxsjy/jieba) | Chinese text segmentation | Segment Mandarin for word-level scoring |
| [mozillazg/python-pinyin](https://github.com/mozillazg/python-pinyin) | Convert Chinese to pinyin with tones | Map characters to expected tones |
| [Jackiexiao/zhuyin](https://github.com/Jackiexiao/zhuyin) | Zhuyin (Bopomofo) tools | Taiwan uses Zhuyin, not pinyin |
| [PaddlePaddle/PaddleSpeech](https://github.com/PaddlePaddle/PaddleSpeech) | Baidu's speech toolkit, strong Chinese ASR/TTS | Alternative Chinese ASR if Whisper underperforms |
| [marl/crepe](https://github.com/marl/crepe) | Pitch tracking neural network | Detect Mandarin tones from audio pitch contour |

---

## 6. OS Control & Automation

| Repo | Description | Why Use It |
|---|---|---|
| [asweigart/pyautogui](https://github.com/asweigart/pyautogui) | Cross-platform GUI automation | Keyboard, mouse, screenshot control |
| [moses-palmer/pynput](https://github.com/moses-palmer/pynput) | Monitor and control input devices | Alternative to pyautogui with listener support |
| [jquast/blessed](https://github.com/jquast/blessed) | Terminal formatting library | CLI interface for voice control |
| [nickliqian/cnocr](https://github.com/nickliqian/cnocr) | Chinese OCR | Read on-screen Chinese text for click-by-label |

---

## 7. MCP Servers (Model Context Protocol)

### Speech/Voice MCPs

| Repo | Description | Relevance |
|---|---|---|
| [Kvadratni/speech-mcp](https://github.com/Kvadratni/speech-mcp) | Voice interaction MCP with Whisper + Kokoro | Direct reference for your MCP server design |
| [CodeCraftersLLC/local-voice-mcp](https://github.com/CodeCraftersLLC/local-voice-mcp) | Local TTS MCP with voice cloning | TTS integration pattern |
| [SmartLittleApps/local-stt-mcp](https://github.com/SmartLittleApps/local-stt-mcp) | Local STT MCP with whisper.cpp | Local ASR MCP pattern |
| [vidau-ai/asr_mcp_server](https://github.com/vidau-ai/asr_mcp_server) | Whisper-based ASR MCP server | Simple ASR MCP reference |
| [blacktop/mcp-tts](https://github.com/blacktop/mcp-tts) | Multi-provider TTS MCP (ElevenLabs, Google, OpenAI, macOS) | Multi-TTS provider pattern |
| [bmorphism/say-mcp-server](https://github.com/bmorphism/say-mcp-server) | macOS text-to-speech MCP | Simple TTS MCP reference |
| [phuihock/mcp-deeinfra](https://github.com/phuihock/mcp-deeinfra) | DeepInfra MCP with speech recognition | Cloud ASR fallback pattern |
| [mcp-use/mcp-use-voice-assistant](https://github.com/mcp-use/mcp-use-voice-assistant) | Full voice assistant with MCP integration | Architecture reference for voice + MCP |

### General MCP Resources

| Repo | Description | Relevance |
|---|---|---|
| [modelcontextprotocol/servers](https://github.com/modelcontextprotocol/servers) | Official MCP server collection | Reference implementations |
| [modelcontextprotocol/typescript-sdk](https://github.com/modelcontextprotocol/typescript-sdk) | Official TypeScript SDK | Build your MCP server |
| [modelcontextprotocol/python-sdk](https://github.com/modelcontextprotocol/python-sdk) | Official Python SDK | Alternative if you prefer Python |
| [punkpeye/awesome-mcp-servers](https://github.com/punkpeye/awesome-mcp-servers) | Curated list of MCP servers | Find additional integrations |

---

## 8. Speech-to-Speech / Voice Agent Frameworks

| Repo | Description | Why Use It |
|---|---|---|
| [huggingface/speech-to-speech](https://github.com/huggingface/speech-to-speech) | Open-source modular speech-to-speech pipeline | Architecture reference for real-time voice AI |
| [livekit/agents](https://github.com/livekit/agents) | Build real-time AI voice/video agents | If you need real-time voice agent infrastructure |
| [fixie-ai/ultravox](https://github.com/fixie-ai/ultravox) | Speech-to-speech LLM | Alternative for AI conversation therapy |

---

## 9. Accessibility & Assistive Tech

| Repo | Description | Why Use It |
|---|---|---|
| [nickliqian/cnocr](https://github.com/nickliqian/cnocr) | Chinese OCR | Screen reading for voice navigation |
| [electron/electron](https://github.com/electron/electron) | Cross-platform desktop apps | Desktop app shell |
| [nicbarker/clay](https://github.com/nicbarker/clay) | High-performance UI layout library | Accessible UI rendering |

---

## 10. Gamification & Engagement

| Repo | Description | Why Use It |
|---|---|---|
| [Finesse/candy-icons](https://github.com/ArtBIT/phaser3-rex-notes) | Game framework plugins | Gamified exercises |
| [lottie-react-native/lottie-react-native](https://github.com/lottie-react-native/lottie-react-native) | Animations for React Native | Visual rewards on mobile |

---

## 11. Datasets for Training & Benchmarking

| Dataset | Description | Where |
|---|---|---|
| speechocean762 | Non-native English pronunciation scoring (Mandarin speakers!) | [GitHub](https://github.com/jimbozhang/speechocean762) / [HuggingFace](https://huggingface.co/datasets/mispeech/speechocean762) |
| Common Voice | Mozilla's multilingual speech dataset | [commonvoice.mozilla.org](https://commonvoice.mozilla.org) |
| AISHELL-1 | 170 hours of Mandarin Chinese speech | [openslr.org](https://www.openslr.org/33/) |
| LibriSpeech | 1000 hours of English read speech | [openslr.org](https://www.openslr.org/12/) |
| UASpeech | Dysarthric speech database | [University of Illinois](http://www.isle.illinois.edu/sst/data/UASpeech/) |
| TORGO | Dysarthric speech database (English) | [University of Toronto](http://www.cs.toronto.edu/~complingweb/data/TORGO/torgo.html) |

---

## 12. Recommended Build Order

### Week 1-2: Get Audio Pipeline Working
1. Set up Whisper (faster-whisper for speed)
2. Set up Silero VAD
3. Build: microphone → VAD → Whisper → text output
4. Test with your own voice in Mandarin and English

### Week 3-4: Add Voice Control
1. Integrate pyautogui
2. Build command parser (start with 10 hardcoded commands)
3. Build: speech → text → command → OS action
4. Demo: open browser, type text, scroll, switch apps by voice

### Week 5-6: Add Pronunciation Scoring
1. Integrate ai-pronunciation-trainer as reference
2. Build phoneme-level scoring with Montreal Forced Aligner
3. Add Mandarin tone detection with CREPE
4. Build: same audio → score + execute simultaneously

### Week 7-8: Build the Desktop App
1. Set up Electron + React
2. Build voice control UI (command list, visual feedback)
3. Build training exercise UI (word display, score display)
4. Build progress dashboard (charts with recharts)

### Week 9-10: Competition Demo
1. Polish the demo flow
2. Record video demo
3. Prepare poster and slides
4. Practice the 6-minute presentation

---

## Quick Links Summary

**Must-have repos to star immediately:**
- https://github.com/openai/whisper
- https://github.com/SYSTRAN/faster-whisper
- https://github.com/ggerganov/whisper.cpp
- https://github.com/snakers4/silero-vad
- https://github.com/rhasspy/piper
- https://github.com/Thiagohgl/ai-pronunciation-trainer
- https://github.com/speechbrain/speechbrain
- https://github.com/Kvadratni/speech-mcp
- https://github.com/asweigart/pyautogui
- https://github.com/jimbozhang/speechocean762
