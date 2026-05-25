# 🧠 JARVIS AI Assistant

A voice-controlled AI assistant for **Windows** with real-time speech, PC automation, and a cyberpunk HUD interface using your webcam as the background.

[![Python](https://img.shields.io/badge/Python-3.10%2B-blue)](https://python.org)
[![FastAPI](https://img.shields.io/badge/FastAPI-0.104-009688)](https://fastapi.tiangolo.com)
[![License](https://img.shields.io/badge/license-MIT-green)](LICENSE)

---

## ✨ Features

- **🎤 Voice Input** — Always-listening speech recognition. Just talk naturally.
- **🗣️ Voice Output** — Speaks back via text-to-speech.
- **💻 PC Control** — Say "Open Chrome", "Write a Python clock and run it", "Search the web", "Install Spotify", and more.
- **⏹️ Stop Command** — Say "stop", "shut up", "be quiet" to interrupt anytime.
- **📷 Camera Background** — Uses your webcam as the live UI backdrop with a radial gradient overlay.
- **🌐 Web-Based UI** — Runs locally in your browser at `http://127.0.0.1:8765`.
- **🧠 Remembers Facts** — JARVIS can remember personal information about you.
- **🔌 Extensible** — Built with FastAPI + WebSockets. Add more tools easily.

## 🎥 Demo

![JARVIS Screenshot](frontend/favicon.ico)

---

## 🚀 Quick Start

### Option 1: Windows Installer (Recommended)

1. Download the latest installer from [Releases](https://github.com/meetquackafg-cyber/jarvis/releases)
2. Run `JARVIS_Setup_v1.0.0.exe`
3. Follow the installation wizard
4. Edit the installed `config.json` and add your OpenRouter API key
5. Launch JARVIS from the Start Menu or Desktop shortcut

### Option 2: Manual Setup

```powershell
# Clone the repo
git clone https://github.com/meetquackafg-cyber/jarvis.git
cd jarvis

# Install dependencies
pip install -r requirements.txt

# Rename config.json.example to config.json and add your API key
# Get a free API key at https://openrouter.ai/keys

# Run JARVIS
./run.ps1
```

### Get Your API Key

1. Go to [OpenRouter.ai/keys](https://openrouter.ai/keys)
2. Sign up for a free account
3. Create a new API key
4. Open `config.json` and paste your key: `"openrouter_api_key": "sk-or-v1-..."`

---

## 🎮 How to Use

| Say this | What happens |
|----------|-------------|
| "Open Chrome" | Opens Chrome browser |
| "Open a new tab" | Opens a new Chrome tab |
| "Open YouTube" | Opens YouTube in Chrome |
| "Write a Python clock and run it" | Creates and runs a Python script |
| "Search the web for..." | Searches the internet |
| "Install Spotify" | Installs via winget |
| "Take a screenshot" | Captures the screen |
| "Shut down my PC" | Shuts down Windows |
| "Stop" / "Shut up" | Interrupts JARVIS immediately |

---

## 🗂️ Project Structure

```
jarvis/
├── backend/
│   ├── assistant.py    # AI logic & tool-calling loop
│   ├── server.py       # FastAPI + WebSocket server
│   ├── audio.py        # TTS & speech-to-text
│   ├── tools.py        # PC control tools (terminal, files, apps)
│   └── memory.py       # Fact memory storage
├── frontend/
│   ├── index.html      # UI with camera background + HUD
│   └── favicon.ico
├── run.ps1             # PowerShell launcher
├── run.bat             # Batch launcher
├── config.json         # Your API key & settings
├── requirements.txt    # Python dependencies
├── installer.iss       # Inno Setup script
└── install_deps.ps1    # Dependency installer
```

---

## 🛠️ Tech Stack

- **Backend:** Python, FastAPI, Uvicorn, WebSockets
- **AI:** OpenRouter API (GPT-4o)
- **Frontend:** HTML/CSS/JS, Web Speech API, Camera API
- **PC Control:** PowerShell subprocess execution
- **Installer:** Inno Setup

---

## ⚠️ Security Notes

- Your OpenRouter API key is stored **locally** in `config.json` — never shared.
- The Windows installer does **not** include any API key.
- JARVIS runs **only on your local machine** (`127.0.0.1`).
- PC control commands are executed via PowerShell.

---

## 📝 License

MIT License — free to use, modify, and share.

---

## 🙌 Contributing

Pull requests are welcome! Feel free to add new tools, improve the UI, or fix bugs.

---

<p align="center">Built with ❤️ for Windows</p>
