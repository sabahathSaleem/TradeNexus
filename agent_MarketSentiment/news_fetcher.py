#Collect raw news from the configured RSS providers.
import feedparser
from config import RSS_FEEDS, NEWS_LIMIT_PER_SOURCE
import requests
from config import REQUEST_TIMEOUT

#Fetch up to limit articles from one RSS source. Return an empty list if the request fails or the feed has no usable entries.
def fetch_news(source, rss_url, limit=5):

    try:
        response = requests.get(
            rss_url,
            timeout=REQUEST_TIMEOUT
        )

        # Turn HTTP errors such as 403 or 404 into exceptions.
        response.raise_for_status()

        # requests downloads the bytes; feedparser interprets the RSS XML.
        feed = feedparser.parse(response.content)

        if not feed.version:
            print(f"Invalid RSS feed: {source}")
            return []

        if not feed.entries:
            print(f"No articles received from {source}")
            return []

        # A malformed feed may still contain readable entries.
        if feed.bozo:
            print(f"RSS parsing warning: {source}")

        news_articles = []

        for article in feed.entries[:limit]:

            # Use the same fields for every publisher. Missing fields get defaults.
            news = {
                "source": source,
                "title": article.get("title", ""),
                "summary": article.get("summary", ""),
                "published": article.get("published", ""),
                "published_parsed": article.get("published_parsed"),
                "link": article.get("link", ""),
                "id": article.get("id", "")
            }

            news_articles.append(news)

        return news_articles

    except requests.exceptions.Timeout:

        print(f"Timeout while fetching {source}")
        return []

    except requests.exceptions.RequestException as error:

        print(f"Error fetching {source}: {error}")
        return []

#Collect news from every configured source into one flat list.
def fetch_all_news():

    all_news = []

    for source, url in RSS_FEEDS.items():

        print(f"Fetching news from {source}...")

        articles = fetch_news(
            source,
            url,
            NEWS_LIMIT_PER_SOURCE
        )

        print(f"Received {len(articles)} articles")

        # extend adds individual articles, rather than nesting another list.
        all_news.extend(articles)

    return all_news

# Test the fetcher directly without triggering network calls when imported.
if __name__ == "__main__":

    articles = fetch_all_news()

    print("\nTotal articles:", len(articles))

    for article in articles:

        print(f"[{article['source']}] {article['title']}")
