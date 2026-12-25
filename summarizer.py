import os
import requests
from dotenv import load_dotenv

load_dotenv()

OLLAMA_BASE_URL = os.getenv("OLLAMA_URL", "http://localhost:11434").rstrip("/")
OLLAMA_GENERATE_URL = f"{OLLAMA_BASE_URL}/api/generate"
MODEL = os.getenv("OLLAMA_MODEL", "mistral")


def summarize_news(news_items, style="Formal business summary"):
    """Summarize news articles using a local LLM via the Ollama API."""
    if not news_items:
        return "No news items to summarize."

    prompt = f"Summarize the following news in the style: {style}.\n\n"
    for i, item in enumerate(news_items, 1):
        prompt += f"{i}. {item.get('title', '')}\n"
        if item.get("link"):
            prompt += f"   Link: {item['link']}\n"
        if item.get("text"):
            snippet = item["text"][:1000] + ("..." if len(item["text"]) > 1000 else "")
            prompt += f"   Article: {snippet}\n"
    prompt += "\nSummary:"

    try:
        response = requests.post(
            OLLAMA_GENERATE_URL,
            json={"model": MODEL, "prompt": prompt, "stream": False},
            timeout=60,
        )
        response.raise_for_status()
        data = response.json()
        return data.get("response", "[No summary returned]")
    except Exception as e:
        return f"[Error contacting Ollama ({MODEL}): {e}]"
