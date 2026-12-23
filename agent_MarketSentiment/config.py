
# Central configuration for the Market Sentiment Agent.
# Keep RSS sources, API settings and processing limits
# here so that other modules do not hardcode them.

import os
from pathlib import Path
from dotenv import load_dotenv


# Locate the .env file in the project root.
# This avoids depending on the current working directory.
PROJECT_ROOT = Path(__file__).resolve().parent.parent

load_dotenv(
    dotenv_path=PROJECT_ROOT / ".env",
    override=False
)


# ---------------- RSS CONFIGURATION ----------------

RSS_FEEDS = {
    "Economic Times":
        "https://economictimes.indiatimes.com/markets/rssfeeds/1977021501.cms",

    "Mint Markets":
        "https://www.livemint.com/rss/markets",

    "BBC Business":
        "https://feeds.bbci.co.uk/news/business/rss.xml"
}

NEWS_LIMIT_PER_SOURCE = 10

NEWS_MAX_AGE_HOURS = 24

REQUEST_TIMEOUT = 15


# ---------------- LLM CONFIGURATION ----------------

GROQ_API_KEY = os.getenv(
    "GROQ_API_KEY", ""
)

GROQ_BASE_URL = os.getenv(
    "GROQ_BASE_URL",
    "https://api.groq.com/openai/v1"
)

GROQ_MODEL = os.getenv(
    "GROQ_MODEL",
    "openai/gpt-oss-120b"
)

GROQ_TIMEOUT_SECONDS = float(
    os.getenv("GROQ_TIMEOUT_SECONDS", "30")
)

GROQ_MAX_RETRIES = int(
    os.getenv("GROQ_MAX_RETRIES", "2")
)

GROQ_MAX_OUTPUT_TOKENS = int(
    os.getenv("GROQ_MAX_OUTPUT_TOKENS", "1000")
)
