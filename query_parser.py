import re

GREETINGS = {"hi", "hello", "hey", "good morning", "good afternoon", "good evening"}
SMALL_TALK_PHRASES = ("how are you", "how do you do", "what's up", "thank you", "thanks")
NEWS_KEYWORDS = ("news", "happened", "about", "incident", "issue", "report", "latest", "update", "trending")
KNOWN_COMPANIES = {
    "amazon", "google", "microsoft", "apple", "meta", "facebook", "tesla", "uber",
    "linkedin", "twitter", "netflix", "adobe", "ibm", "intel", "samsung", "oracle",
    "walmart", "cisco", "sony", "paypal", "openai", "nvidia", "tcs", "infosys", "wipro",
}


def is_valid_news_query(query: str) -> bool:
    """Return True when the input asks about company news rather than greetings or chit-chat."""
    query_lower = query.lower().strip()
    if not query_lower:
        return False

    if query_lower in GREETINGS or any(
        re.search(rf"\b{re.escape(g)}\b", query_lower) for g in GREETINGS
    ):
        if not any(kw in query_lower for kw in NEWS_KEYWORDS):
            return False

    if any(phrase in query_lower for phrase in SMALL_TALK_PHRASES) and not any(
        kw in query_lower for kw in NEWS_KEYWORDS
    ):
        return False

    if any(re.search(rf"\b{re.escape(kw)}\b", query_lower) for kw in NEWS_KEYWORDS):
        return True

    if " " not in query_lower and re.fullmatch(r"[a-z0-9&.-]+", query_lower):
        return query_lower in KNOWN_COMPANIES or query.strip().istitle()

    if "," in query:
        parts = [p.strip() for p in query.split(",") if p.strip()]
        return 1 <= len(parts) <= 5 and all(re.fullmatch(r"[A-Za-z0-9 &\.-]+", p) for p in parts)

    return False


def extract_search_query(query: str):
    """Extract the target company or topic from a natural language query."""
    query = query.strip()
    if not query:
        return None

    patterns = [
        r"about\s+([A-Za-z0-9&\.\-\s]+?)(?:\s+(?:today|yesterday|recently|this week|last week))?$",
        r"to\s+([A-Za-z0-9&\.\-\s]+?)(?:\s+(?:today|yesterday|recently|this week|last week))?$",
        r"of\s+([A-Za-z0-9&\.\-\s]+?)(?:\s+(?:today|yesterday|recently|this week|last week))?$",
        r"on\s+([A-Za-z0-9&\.\-\s]+?)(?:\s+(?:today|yesterday|recently|this week|last week))?$",
        r"for\s+([A-Za-z0-9&\.\-\s]+?)(?:\s+(?:today|yesterday|recently|this week|last week))?$",
        r"regarding\s+([A-Za-z0-9&\.\-\s]+?)$",
        r"involving\s+([A-Za-z0-9&\.\-\s]+?)$",
    ]

    for pattern in patterns:
        match = re.search(pattern, query, re.IGNORECASE)
        if match:
            name = re.sub(r"[\s\.,!?]+$", "", match.group(1).strip())
            name = re.sub(r"\s+", " ", name)
            if name:
                return name.upper() if name.lower() in {"ibm", "tcs", "gcp", "aws"} else name.title()

    words = re.findall(r"[a-zA-Z0-9&\.-]+", query)
    if words:
        candidate = words[-1]
        if candidate.lower() not in NEWS_KEYWORDS and candidate.lower() not in GREETINGS:
            return candidate.upper() if candidate.lower() in {"ibm", "tcs", "gcp", "aws"} else candidate.title()

    return None
