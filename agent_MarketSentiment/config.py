# Settings for the Market Sentiment Agent. 

# Add or remove news providers here without changing the fetcher.
from dotenv import load_dotenv
import os
from pathlib import Path

RSS_FEEDS = {
    "Economic Times": "https://economictimes.indiatimes.com/markets/rssfeeds/1977021501.cms",
    "Mint Markets": "https://www.livemint.com/rss/markets",
    "BBC Business": "https://feeds.bbci.co.uk/news/business/rss.xml"
}

# Maximum number of entries we keep from each feed.
NEWS_LIMIT_PER_SOURCE = 10

# Ignore articles older than this many hours.
NEWS_MAX_AGE_HOURS = 24

# Network connection/read timeout in seconds, not a total download deadline.
REQUEST_TIMEOUT = 15

#ENV_PATH = Path(__file__).resolve().parents[1] / ".env"
#load_dotenv(dotenv_path=ENV_PATH, override=False)