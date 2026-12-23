#Prepare raw RSS articles for the Market Sentiment Agent.

import calendar
from bs4 import BeautifulSoup
from datetime import datetime, timezone, timedelta
from config import NEWS_MAX_AGE_HOURS

# Convert the RSS publication timestamp into a timezone-aware UTC datetime. Return None when the publisher has not supplied a parsed timestamp.
def normalize_date(article):
    parsed_date = article.get("published_parsed")
    if parsed_date is None:
        return None

    timestamp = calendar.timegm(parsed_date)
    published_utc = datetime.fromtimestamp(
        timestamp,
        tz=timezone.utc
    )

    return published_utc

#Keep articles published within the allowed time window, without changing the original dictionaries.
def filter_recent_news(articles, max_age_hours=24):

    now = datetime.now(timezone.utc)
    cutoff_time = now - timedelta(
        hours=max_age_hours
    )

    recent_articles = []
    for article in articles:
        published_utc = normalize_date(article)

        # Do not guess the publication time when it is missing.
        if published_utc is None:
            continue
        
        # Reject both stale articles and timestamps that are in the future.
        if cutoff_time <= published_utc <= now:
            
            # Copy before adding a field so the original article stays unchanged.
            updated_article = article.copy()
            updated_article["published_utc"] = published_utc
            recent_articles.append(updated_article)

    return recent_articles

#Remove HTML and normalize whitespace so the text is ready for analysis.
def clean_text(text):

    if not text:
        return ""

    soup = BeautifulSoup(text, "html.parser")

    # Remove script and style content, not just the surrounding tags.
    for tag in soup(["script", "style"]):
        tag.decompose()

    plain_text = soup.get_text(
        separator=" ",
        strip=True
    )

    # Collapse repeated spaces, tabs and newlines.
    return " ".join(plain_text.split())

#Clean headlines and summaries, skipping articles without a usable headline.
def clean_articles(articles):

    cleaned_articles = []

    for article in articles:

        cleaned = article.copy()

        cleaned["title"] = clean_text(
            article.get("title", "")
        )

        cleaned["summary"] = clean_text(
            article.get("summary", "")
        )

        if not cleaned["title"]:
            continue

        cleaned_articles.append(cleaned)

    return cleaned_articles

#Create a case-insensitive headline key for exact duplicate checks.
def normalize_title(title):
    title = title.casefold()
    title = " ".join(title.split())
    return title

#Keep the first article matching a URL, source-specific ID or normalized title. This does not detect differently worded reports of the same event.
def remove_duplicates(articles):

    # Sets make repeated membership checks efficient.
    seen_links = set()
    seen_ids = set()
    seen_titles = set()
    unique_articles = []

    for article in articles:
        link = article.get("link", "").strip()
        article_id = article.get("id", "").strip()
        source = article.get("source", "")

       # Different publishers can use the same ID for unrelated articles.
        id_key = (source, article_id)
        title = normalize_title(
            article.get("title", "")
        )

        # Ignore empty identifiers so missing values do not count as duplicates.
        if link and link in seen_links:
            continue

        if article_id and id_key in seen_ids:
            continue

        if title and title in seen_titles:
            continue

        # Remember identifiers only for articles we keep.
        if link:
            seen_links.add(link)

        if article_id:
            seen_ids.add(id_key)

        if title:
            seen_titles.add(title)

        unique_articles.append(article)

    return unique_articles

#Return a new list ordered from newest to oldest publication time.
def sort_by_latest(articles):

    return sorted(
        articles,
        key=lambda article: article["published_utc"],
        reverse=True
    )

#Run the processing stages in order and return the cleaned, recent, unique articles.
def process_news(articles):

    print("Raw articles:", len(articles))

    articles = filter_recent_news(
        articles,
        NEWS_MAX_AGE_HOURS
    )

    print("After freshness filtering:", len(articles))

    articles = clean_articles(articles)

    print("After cleaning:", len(articles))

    # Sort first because deduplication keeps the first matching article.
    articles = sort_by_latest(articles)

    articles = remove_duplicates(articles)

    print("After deduplication:", len(articles))

    return articles

# Run the complete news processing pipeline when this file is executed directly. 
# This also helps us test the processor independently before connecting it to the sentiment agent.
if __name__ == "__main__":

    from news_fetcher import fetch_all_news

    raw_news = fetch_all_news()

    processed_news = process_news(raw_news)

    print("\nFINAL PROCESSED NEWS")
    print("Total usable articles:", len(processed_news))

    for article in processed_news[:5]:

        print("\n" + "=" * 60)

        print("Source:", article["source"])
        print("Title:", article["title"])
        print("Published UTC:", article["published_utc"])
        print("Summary:", article["summary"])
        print("Link:", article["link"])