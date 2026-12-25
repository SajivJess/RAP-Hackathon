# PulseAI — Real-Time Company News Chatbot

<div align="center">

[![Python](https://img.shields.io/badge/Python-3.10%2B-3776AB?style=for-the-badge&logo=python&logoColor=white)](https://www.python.org/)
[![Streamlit](https://img.shields.io/badge/Streamlit-1.25%2B-FF4B4B?style=for-the-badge&logo=streamlit&logoColor=white)](https://streamlit.io/)
[![Ollama](https://img.shields.io/badge/Ollama-Local%20Mistral-000000?style=for-the-badge)](https://ollama.com/)
[![License: MIT](https://img.shields.io/badge/License-MIT-blue.svg?style=for-the-badge)](LICENSE)

**A local, privacy-preserving company news assistant that fetches live web coverage without paid news APIs, summarizes articles via local Ollama models, and supports optional offline voice queries via Vosk and pyttsx3.**

</div>

---

## Table of Contents

- [Purpose & What Problem Does It Solve?](#purpose--what-problem-does-it-solve)
- [Innovation & Key Highlights](#innovation--key-highlights)
- [Features](#features)
- [Tech Stack](#tech-stack)
- [Prerequisites & Step-by-Step Installation](#prerequisites--step-by-step-installation)
- [Step-by-Step How to Use](#step-by-step-how-to-use)
- [Environment Variables](#environment-variables)
- [Project Structure](#project-structure)
- [Contributing & License](#contributing--license)

---

## Purpose & What Problem Does It Solve?

Analysts, founders, and researchers often need fast summaries of breaking news across multiple companies or specific leadership/security incidents without paying for commercial news APIs or sending scraped text to cloud LLM providers.

**PulseAI** solves this by combining:
- **Zero-API-key web news retrieval (`news_scraper.py`)**: Queries Bing News and extracts full article text locally through a 3-tier fallback pipeline (`BeautifulSoup` → `newspaper3k` → `trafilatura`).
- **Local LLM summarization (`summarizer.py`)**: Summarizes retrieved articles locally via Ollama (`mistral` by default) in selectable styles (*Formal business summary*, *Casual conversation*, *Quick bullet points*).
- **Query intent & incident mode (`query_parser.py`, `app.py`)**: Handles greetings/small talk cleanly, parses natural-language company queries or comma-separated multi-company comparisons, and switches to combined cross-article synthesis when incident keywords (`ceo`, `lawsuit`, `breach`, `accident`, etc.) appear.

---

## Innovation & Key Highlights

- **3-Stage Resilient Article Scraper (`news_scraper.py`)**: Attempts fast HTML paragraph extraction via `BeautifulSoup`, falls back to `newspaper3k` and `trafilatura` when pages strip standard tags, and filters out short/empty payloads.
- **Incident-Aware Summarization Mode (`app.py`)**: Automatically switches between per-article summaries (general company news) and unified cross-source summarization when leadership or incident keywords are detected.
- **100% Local AI Inference (`summarizer.py`, `typo_check.py`)**: Points to a configurable `OLLAMA_URL` and `OLLAMA_MODEL` so users can swap `mistral` for any local Ollama model (`llama3.2`, `qwen2.5`, etc.) without changing code.
- **Optional Offline Voice Input & TTS (`app.py`)**: Supports push-to-record speech queries via `sounddevice` + `vosk` (with live microphone dB meter) and spoken responses via `pyttsx3`, while remaining fully optional if voice libraries or models are absent.

---

## Features

- **Natural-Language & Multi-Company Queries**: Ask `"Get me the latest news about Amazon"`, `"Tell me what happened to Nvidia yesterday"`, or pass comma-separated lists like `"Amazon, Google, Nvidia"`.
- **Direct Source Links**: Lists clickable headline links for every retrieved article above the AI summary.
- **Selectable Output Styles**: Switch between `Formal business summary`, `Casual conversation`, and `Quick bullet points`.
- **Optional Voice Mode**: Toggle **Voice Chat** in the Streamlit header to speak a 5-second query and hear summaries read aloud.

---

## Tech Stack

| Layer | Technology | Purpose |
| :--- | :--- | :--- |
| **Web Interface** | Streamlit (`>=1.25.0`) | Interactive chat input, voice toggle, style selector, and markdown output |
| **News Scraping** | `requests`, `beautifulsoup4`, `newspaper3k` (opt.), `trafilatura` (opt.) | Live news link discovery and full-text article extraction |
| **Local LLM** | Ollama (`mistral` or custom `OLLAMA_MODEL`) | Local summarization (`summarizer.py`) and optional typo correction (`typo_check.py`) |
| **Optional Voice** | `vosk`, `sounddevice`, `pyttsx3`, `numpy` | Offline speech-to-text input and text-to-speech playback |

---

## Prerequisites & Step-by-Step Installation

### Prerequisites
- **Python 3.10+** and `pip`
- **Git**
- **[Ollama](https://ollama.com/download)** installed locally for summarization
- *(Optional, only for Voice Chat)* A downloaded [Vosk model](https://alphacephei.com/vosk/models) (e.g., `vosk-model-small-en-us-0.15`) and a working microphone

### Step 1: Clone the Repository
```bash
git clone https://github.com/SajivJess/RAP-Hackathon.git
cd RAP-Hackathon
```

### Step 2: Create & Activate a Virtual Environment
```bash
python -m venv .venv
# Windows PowerShell
.\.venv\Scripts\Activate.ps1
# Windows CMD
.venv\Scripts\activate.bat
# macOS / Linux
source .venv/bin/activate
```

### Step 3: Install Python Dependencies
```bash
pip install -r requirements.txt
```
*(Optional Voice Chat dependencies: `pip install vosk sounddevice pyttsx3` — on Linux/macOS, install system `portaudio` first if needed for `sounddevice`.)*

### Step 4: Start Ollama & Pull a Model
```bash
# Terminal 1: Start the Ollama server
ollama serve

# Terminal 2: Pull the default Mistral model (or any model you prefer)
ollama pull mistral
```

### Step 5: Configure Environment Variables (Optional)
```bash
cp .env.example .env
# Windows PowerShell: Copy-Item .env.example .env
```
Edit `.env` if you want to change `OLLAMA_URL`, `OLLAMA_MODEL`, or point `VOSK_MODEL_PATH` to an extracted Vosk speech model directory.

---

## Step-by-Step How to Use

1. Confirm `ollama serve` is running with `mistral` (or your configured `OLLAMA_MODEL`) pulled.
2. Start the Streamlit app:
   ```bash
   streamlit run app.py
   ```
3. Open `http://localhost:8501` in your browser.
4. Pick a summary format from **Choose Output Style** (`Formal business summary`, `Casual conversation`, or `Quick bullet points`).
5. Type a query such as:
   - `Get me the latest news about Microsoft`
   - `What happened to the CEO of Apple?`
   - `Amazon, Google, Nvidia`
6. Click **Get News** to view source links and local AI summaries.
7. *(Optional Voice Chat)* Extract a Vosk model into `models/vosk-model-small-en-us-0.15` (or set `VOSK_MODEL_PATH`), toggle **Voice Chat** on, and click **Start Recording**.

---

## Environment Variables

Configure optional overrides in `.env` (see [`.env.example`](.env.example)):

| Variable | Required | Default | Description |
| :--- | :--- | :--- | :--- |
| `OLLAMA_URL` | Optional | `http://localhost:11434` | Base URL for the local Ollama API (`summarizer.py`, `typo_check.py`) |
| `OLLAMA_MODEL` | Optional | `mistral` | Ollama model tag used for summarization and typo correction |
| `VOSK_MODEL_PATH` | Optional (Voice only) | `models/vosk-model-small-en-us-0.15` | Directory path to an extracted Vosk speech-to-text model |

---

## Project Structure

```text
RAP-Hackathon/
├── .env.example        # Optional Ollama & Vosk configuration template
├── .gitignore          # Excludes .env*, .venv/, vosk-model-*/, temp *.txt files
├── CONTRIBUTING.md     # Contribution and testing guidelines
├── LICENSE             # MIT License
├── README.md           # Documentation
├── requirements.txt    # Python dependencies
├── app.py              # Streamlit UI, query routing, summarization & optional voice I/O
├── news_scraper.py     # Bing News search + BeautifulSoup / newspaper3k / trafilatura extractor
├── query_parser.py     # Greeting/news classifier & company extraction
├── summarizer.py       # Local Ollama summarization client
├── typo_check.py       # Optional Ollama company-name spelling helper
└── utils.py            # Lightweight Bing News headline/link fetcher
```

---

## Contributing & License

Contributions are welcome! Please read [CONTRIBUTING.md](CONTRIBUTING.md) before opening a pull request.

This project is released under the **MIT License** — see [LICENSE](LICENSE) for full terms.
