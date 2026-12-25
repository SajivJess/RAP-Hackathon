# Contributing to PulseAI

Thank you for contributing to **PulseAI**! Please follow these guidelines to keep the scraper, local Ollama summarization pipeline, and optional voice interface clean and portable.

## Local Development Setup

1. Fork and clone the repository.
2. Create and activate a Python 3.10+ virtual environment and install dependencies:
   ```bash
   python -m venv .venv
   # Windows PowerShell: .\.venv\Scripts\Activate.ps1
   # Linux / macOS:      source .venv/bin/activate
   pip install -r requirements.txt
   ```
3. Copy `.env.example` to `.env` if customizing `OLLAMA_URL`, `OLLAMA_MODEL`, or `VOSK_MODEL_PATH`.
4. Ensure [Ollama](https://ollama.com/) is installed and running (`ollama serve` with `ollama pull mistral`).

## Verification Checks

Run syntax and parser/UI checks before opening a pull request:

```bash
python -m compileall -q .
python -c "import query_parser, news_scraper, summarizer, typo_check, utils; print('OK')"
streamlit run app.py
```

## Pull Request Guidelines

- Never hardcode local drive paths (such as `Vosk` model paths), personal details, or API keys.
- Clean up any temporary article `.txt` files created during scraping (`_read_and_cleanup` in `app.py`).
- Keep `requirements.txt` tracked (`!requirements.txt` in `.gitignore`) and document new environment variables in `.env.example` and `README.md`.
