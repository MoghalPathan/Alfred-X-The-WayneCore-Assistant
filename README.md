# AlfredX

![Python application](https://github.com/MoghalPathan/Alfred-X-The-WayneCore-Assistant/actions/workflows/python-app.yml/badge.svg)

**AlfredX** is a JARVIS-style AI desktop voice assistant for Windows, built with Python and PyQt5. It pairs a HUD-style interface and wake-word voice control with a Groq (Llama 3) streaming LLM, an offline Ollama fallback, persistent SQLite memory and a FastAPI + WebSocket mobile companion. Inspired by Alfred Pennyworth (DC Comics) and JARVIS (Marvel).

- **Windows build:** [Download AlfredX v2.1.0](https://github.com/MoghalPathan/Alfred-X-The-WayneCore-Assistant/releases/latest) — `AlfredX_v2.1_Windows.zip`, no Python required
- **Published paper:** [A Result Paper on ALFRED-X: The WayneCore Assistant](https://journals.mriindia.com/index.php/ijeecs/article/view/3395) — IJEECS Vol. 15, No. 1 (2026), pp. 21–26 · [DOI 10.65521/ijeecs.v15i1.3395](https://doi.org/10.65521/ijeecs.v15i1.3395)
- **Portfolio case study:** [navedkorabu.vercel.app/projects/alfredx](https://navedkorabu.vercel.app/projects/alfredx)

A final-year team project (team of 4) at S.B. Patil College of Engineering, Pune. **100+ commands** cover system control, media, files and reminders; anything else goes to the LLM. Answers stream to the HUD and are spoken with Edge-TTS, and multi-turn chat history and personal facts persist in SQLite across sessions.

## Table of Contents

- [Features](#features)
- [Publication](#publication)
- [Installation](#installation)
- [Usage](#usage)
- [Command Reference](#command-reference)
- [Tech Stack](#tech-stack)
- [Project Structure](#project-structure)
- [Screenshots](#screenshots)
- [Author](#author)
- [License](#license)
- [Acknowledgments](#acknowledgments)

---

## Features

| Feature | Status |
|---------|--------|
| Voice input (speech-to-text) | Complete |
| Voice output (text-to-speech) | Complete |
| AI conversation (Groq / Llama 3, streaming) | Complete |
| Offline fallback (Ollama) | Complete |
| Bilingual support (English / Turkish, manual toggle) | Complete |
| Voice and text login ("Winter Soldier Protocol") | Complete |
| HUD-style interface | Complete |
| Animated AI core | Complete |
| System monitor gauges | Complete |
| Voice waveform visualizer | Complete |
| Custom knowledge base | Complete |
| Timers and reminders | Complete |
| To-do list | Complete |
| Mobile companion control | Complete |
| Packaged Windows build (PyInstaller) | Complete |

### Authentication (Winter Soldier Protocol)

There are two ways to log in.

**Option A: 10-word activation sequence.** Speak or type the words in order:

```
Thomas, Martha, Shadow, Legacy, Protocol,
Guardian, Vengeance, Justice, Batman, Activate
```

**Option B: Text password.** Type `MEZEYAT`.

### Bilingual Support

- **English:** British butler personality (formal, witty, addresses the user as "Sir" or "Master").
- **Turkish:** Casual, friendly assistant.
- **Language toggle:** Switch at any time with the EN/TR button. The language is not auto-detected mid-conversation.

### System Control

Open and close applications, take screenshots, view system information, lock the screen, shut down or restart, adjust brightness, access the clipboard, search for files and navigate folders.

### Media Control

Volume up, down and mute; play, pause and skip tracks; Spotify integration.

### AI Conversation and Memory

- Natural language understanding through the Groq API (Llama 3), streamed token by token with automatic retry on rate limits.
- Offline fallback to a local Ollama model when Groq is unavailable.
- Multi-turn context retention in SQLite.
- Persistent memory of personal facts (name, birthday, favorite color and so on) stored in a local SQLite database.
- Custom knowledge base ("Alfred Codex") built from reference documents.

### Interface

Cyan/teal HUD layout with a rotating AI core animation, circular system gauges, a voice waveform visualizer and a real-time activity log.

### Mobile Companion (Remote Web Control)

A companion web interface styled with the Waynecore HUD theme, powered by FastAPI and WebSockets:
- **Real-time Bidirectional WebSocket:** Supports voice and text input from any smartphone with real-time AI streaming and audio response.
- **Local Network Access:** Open `http://<your-PC-IP>:8000` on any device connected to the same Wi-Fi network.
- **Anywhere / Global Remote Access:** Expose the embedded server with full HTTPS/WSS (via Ngrok or Cloudflare Tunnel) to enable secure mobile voice access and microphone support over cellular data (4G/5G).
- **Home Screen App Mode:** Can be added to the mobile home screen as a standalone web app.

### Additional Features

System tray with background running, global hotkey (`Ctrl+Shift+A`), wake word detection ("Alfred" / "Hey Alfred"), timers and reminders, to-do list, unit conversion, calculator, and weather and news (optional API keys).

---

## Publication

**A Result Paper on ALFRED-X: The WayneCore Assistant**

*International Journal of Electrical, Electronics and Computer Systems (IJEECS)*, Vol. 15, No. 1 (2026), pp. 21–26. Published June 05, 2026.

- Paper: [journals.mriindia.com/index.php/ijeecs/article/view/3395](https://journals.mriindia.com/index.php/ijeecs/article/view/3395)
- DOI: [10.65521/ijeecs.v15i1.3395](https://doi.org/10.65521/ijeecs.v15i1.3395)

The paper covers the first version of AlfredX — a modular GPT-based Python assistant built with Flask, SQLite, voice control, QR-code login, reminders and system/media automation. The assistant was later rebuilt with Groq Llama 3 and FastAPI, which is the version documented in this repository.

---

## Installation

### Option 1: Standalone Windows App (No Python Required)

1. Download `AlfredX_v2.1_Windows.zip` from [GitHub Releases](https://github.com/MoghalPathan/Alfred-X-The-WayneCore-Assistant/releases).
2. Extract the folder and double-click **`AlfredX.exe`**.
3. On first launch, the **Setup Wizard** will automatically pop up to guide you through entering your free Groq API key and optional credentials.

---

### Option 2: Run from Source (Python)

#### Prerequisites

- Python 3.10 or later
- Windows 10 or 11
- Microphone
- Internet connection (required for AI features)

#### 1. Clone the repository

```bash
git clone https://github.com/MoghalPathan/Alfred-X-The-WayneCore-Assistant.git
cd Alfred-X-The-WayneCore-Assistant
```

### 2. Create a virtual environment

```bash
python -m venv venv
venv\Scripts\activate
```

### 3. Install dependencies

```bash
pip install -r requirements.txt
```

### 4. Configure API keys

Copy the example environment file:

```bash
cp .env.example .env
```

Then edit `.env` and add your keys:

```
# Required: free key from https://console.groq.com
GROQ_API_KEY=your_groq_key_here

# Optional: free key from https://openweathermap.org/api
WEATHER_API_KEY=your_weather_key_here

# Optional: free key from https://newsapi.org
NEWS_API_KEY=your_news_key_here

# Optional: Gmail (must be an App Password, not your normal password)
GMAIL_ADDRESS=your.email@gmail.com
GMAIL_APP_PASSWORD=xxxx xxxx xxxx xxxx

# Optional: Spotify integration
SPOTIFY_CLIENT_ID=your_client_id
SPOTIFY_CLIENT_SECRET=your_client_secret
SPOTIFY_REDIRECT_URI=https://localhost:8888/callback
```

> **Note:** Never commit your real `.env` file. It is listed in `.gitignore`; only `.env.example`, which contains placeholder values, is pushed to GitHub.

---

## Usage

Run the application:

```bash
python main.py
```

### Login options

1. **Voice activation:** speak the 10 activation words in order.
2. **Text password:** enter `MEZEYAT`.

### Mobile Companion Access

1. **Local Wi-Fi:** Open `http://<YOUR_PC_IP>:8000` in your phone browser.
2. **Anywhere via Tunnel (Ngrok / Cloudflare):**
   ```bash
   ngrok http 127.0.0.1:8000
   ```
   Open the generated HTTPS URL on your phone to talk to AlfredX from anywhere.

---

## Command Reference

Anything that does not match a command below is passed to the AI, so you can ask it to write a poem, help with code, recommend a book, summarize text, or simply talk.

### Time and Date

```
what time is it
current time
what day is today
today's date
```

### Calculations and Conversions

```
calculate 25 * 4
what is 20% of 500
convert 5 km to miles
convert 100 fahrenheit to celsius
convert 10 kg to pounds
```

### Applications

```
open chrome
open notepad
open calculator
open file explorer
launch vscode
close notepad
open spotify
open discord
```

### Web and Knowledge

```
search for python tutorials
google machine learning
who is albert einstein
what is quantum computing
tell me about mars
```

### Media and Volume

```
volume up
volume down
mute
max volume
pause music
next track
play spotify imagine dragons
```

### System

```
system info
battery
my ip
wifi info
lock computer
empty recycle bin
sleep mode
```

### Files and Folders

```
open downloads
open desktop
take a screenshot
create folder TestFolder on desktop
find files named test
```

### Timers and Reminders

```
set timer for 10 seconds
remind me to drink water in 30 seconds
show reminders
```

### Memory and Personalization

```
my name is Bruce
what is my name?
remember that my favorite color is blue
what is my favorite color
forget my favorite color
```

### To-Do List

```
add todo buy groceries
show todos
complete task 1
delete task 2
```

### Fun

```
tell me a joke
give me a quote
flip a coin
roll a dice
generate password
```

### Turkish Examples

```
Chrome'u aç
Saat kaç?
Ekran görüntüsü al
Sesi aç
Hava durumu
```

---

## Tech Stack

| Component | Purpose |
|-----------|---------|
| PyQt5 | Desktop GUI framework |
| SpeechRecognition | Voice input (Google API, free) |
| Edge-TTS | Voice output (Microsoft, free, no key needed) |
| Groq API / Ollama | LLM backend (Groq cloud & Ollama local fallback) |
| FastAPI + WebSocket | Mobile companion remote control |
| psutil, pycaw | System and audio monitoring |
| JSON / SQLite | Persistent memory and conversation storage |
| PyInstaller | Windows executable packaging |
| OpenCV, spotipy, pywhatkit, yt-dlp | Media and automation extras |

---

## Project Structure

```
AlfredX/
├── main.py                     # Entry point
├── config.py                   # Configuration
├── setup_wizard.py             # First-time API key setup GUI
├── AlfredX.spec                # PyInstaller build configuration
├── Launch_AlfredX.bat          # 1-click Windows & tunnel launcher
├── requirements.txt            # Dependencies
├── .env.example                # API key template (safe to commit)
├── LICENSE                     # MIT License
├── core/
│   ├── ai_engine.py            # Groq LLM & Ollama integration
│   ├── tts_engine.py           # Edge-TTS voice output
│   ├── speech_engine.py        # Speech recognition
│   ├── wake_word.py            # "Alfred" wake word detection
│   ├── global_hotkey.py        # Ctrl+Shift+A hotkey
│   ├── language_switcher.py    # EN/TR toggle
│   ├── memory.py               # Persistent memory system
│   ├── chat_history.py         # Conversation history
│   ├── commands.py             # Command parsing and routing
│   ├── music_service.py        # Media and Spotify control
│   └── embedded_server.py      # Mobile companion server (FastAPI + WebSocket)
├── gui/
│   ├── login_screen.py         # Login UI
│   ├── main_window.py          # Main HUD interface
│   └── styles.py               # QSS stylesheet
└── data/
    ├── mobile_ui.html          # Mobile companion web interface
    ├── naved_poetry.json       # Built-in poetry collection
    ├── alfred_memory.json      # Persistent AI memory (gitignored)
    ├── alfredx_history.json    # Conversation history (gitignored)
    ├── codex/Alfred_Codex.pdf  # Knowledge base source document (gitignored)
    ├── knowledge/              # Custom knowledge JSON files
    └── music/                  # Local music files (gitignored)
```

---

## Screenshots

<img width="960" height="540" alt="1" src="https://github.com/user-attachments/assets/43fb8ee2-f797-4e92-8c47-b32b138a1e04" />
<img width="960" height="540" alt="2" src="https://github.com/user-attachments/assets/dae8f7d6-8b83-4aa7-b9aa-58dc75d9f187" />
<img width="960" height="540" alt="3" src="https://github.com/user-attachments/assets/cec9e760-6174-41b0-98ca-fde43c7031bb" />
<img width="960" height="540" alt="4" src="https://github.com/user-attachments/assets/c1ed11eb-2134-4f72-82ef-b8bf294f440e" />
<img width="960" height="540" alt="5" src="https://github.com/user-attachments/assets/5e0e101a-e85b-4f9c-851c-2a8ea5a2fdc7" />
<img width="960" height="540" alt="6" src="https://github.com/user-attachments/assets/489b6f6c-55fb-487b-95af-85acc4b2ad98" />

---

## Author

**Naved Korabu** (Korabu Naved Arif)

- Final Year Computer Engineering Project, S.B. Patil College of Engineering, Pune
- Portfolio: [navedkorabu.vercel.app](https://navedkorabu.vercel.app)
- LinkedIn: [linkedin.com/in/korabu-naved](https://www.linkedin.com/in/korabu-naved/)
- Email: navedmoghalpathan@proton.me
- GitHub: [@MoghalPathan](https://github.com/MoghalPathan)

Built with teammates Bhagat, Mansi and Sayali.

## License

This project is licensed under the MIT License — see the [LICENSE](LICENSE) file for details.

## Acknowledgments

- JARVIS from Marvel
- Alfred Pennyworth from DC Comics
- Winter Soldier activation sequence from Marvel
