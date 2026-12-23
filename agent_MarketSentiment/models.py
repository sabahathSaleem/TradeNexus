from datetime import datetime
from enum import Enum

from pydantic import (
    BaseModel,
    Field,
    AwareDatetime,
    ConfigDict
)

# Define the sentiment categories understood by the Market Sentiment Agent and downstream agents.
class Sentiment(str, Enum):

    BULLISH = "bullish"
    BEARISH = "bearish"
    NEUTRAL = "neutral"
    MIXED = "mixed"
    UNKNOWN = "unknown"

#Represents a cleaned and validated news article ready to be consumed by the sentiment analyzer
class NewsArticle(BaseModel):
    # Ignore intermediate fields such as published_parsed, which are needed during processing but not afterwards.
    model_config = ConfigDict(
        extra="ignore",
        str_strip_whitespace=True
    )

    source: str = Field(min_length=1)
    title: str = Field(min_length=1)
    summary: str = ""
    published: str = ""

    # Require timezone information so that news timestamps can be compared without local timezone ambiguity.
    published_utc: AwareDatetime
    link: str = ""
    id: str = ""

# Groups validated articles from a single news collection and processing cycle.
class NewsBatch(BaseModel):
    collected_at: AwareDatetime
    articles: list[NewsArticle]

    @property
    def article_count(self) -> int:
        """Calculate the count from the actual list so
        that a separately stored count cannot become stale."""

        return len(self.articles)


if __name__ == "__main__":

    from datetime import timezone

    # Sample data lets us test the models independently without relying on live RSS feeds.
    raw_article = {
        "source": "Mint",
        "title": "Nifty rises by 2%",
        "summary": "Banking stocks lead the rally",
        "published_utc": datetime.now(timezone.utc),
        "link": "https://example.com/news",
        "published_parsed": None
    }

    article = NewsArticle.model_validate(raw_article)

    batch = NewsBatch(
        collected_at=datetime.now(timezone.utc),
        articles=[article]
    )

    print("Total articles:", batch.article_count)
    print("\nVALIDATED NEWS BATCH")
    print(batch.model_dump_json(indent=4))
