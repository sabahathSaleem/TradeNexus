from datetime import datetime
from enum import Enum

from pydantic import (
    BaseModel,
    Field,
    AwareDatetime,
    ConfigDict, 
    model_validator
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


class MarketImpact(str, Enum):
    """Defines the possible levels of market impact."""

    LOW = "low"
    MODERATE = "moderate"
    HIGH = "high"
    UNKNOWN = "unknown"


class MarketDriver(BaseModel):
    """Represents a financial development that may
    influence the market, along with its supporting
    news article references."""

    model_config = ConfigDict(
        extra="forbid",
        str_strip_whitespace=True
    )

    description: str = Field(min_length=1)

    sentiment: Sentiment

    impact: MarketImpact

    # These IDs refer to articles supplied to the LLM,
    # not IDs invented by the model.
    evidence_ids: list[str] = Field(min_length=1)


class MarketSentimentResult(BaseModel):
    """Structured sentiment analysis consumed by
    TradingNexus and its downstream agents."""

    model_config = ConfigDict(
        extra="forbid",
        str_strip_whitespace=True
    )

    instrument: str = Field(min_length=1)

    sentiment: Sentiment

    sentiment_score: float = Field(
        ge=-1.0,
        le=1.0
    )

    confidence: float = Field(
        ge=0.0,
        le=1.0
    )

    impact: MarketImpact

    summary: str = Field(min_length=1)

    affected_sectors: list[str]

    key_market_drivers: list[MarketDriver]

    risks: list[str]

    articles_analyzed: int = Field(ge=0)

    @model_validator(mode="after")
    def validate_sentiment_consistency(self):
        """Check relationships between fields that
        cannot be validated independently."""

        if (
            self.sentiment == Sentiment.BULLISH
            and self.sentiment_score <= 0.2
        ):
            raise ValueError(
                "Bullish sentiment requires a score above 0.2."
            )

        if (
            self.sentiment == Sentiment.BEARISH
            and self.sentiment_score >= -0.2
        ):
            raise ValueError(
                "Bearish sentiment requires a score below -0.2."
            )

        if (
            self.sentiment == Sentiment.NEUTRAL
            and abs(self.sentiment_score) > 0.2
        ):
            raise ValueError(
                "Neutral sentiment requires a score "
                "between -0.2 and 0.2."
            )

        if self.sentiment == Sentiment.UNKNOWN:

            if (
                self.sentiment_score != 0
                or self.confidence != 0
                or self.impact != MarketImpact.UNKNOWN
            ):
                raise ValueError(
                    "Unknown sentiment requires zero score, "
                    "zero confidence and unknown impact."
                )

        else:

            if not self.key_market_drivers:
                raise ValueError(
                    "Known sentiment requires supporting evidence."
                )

            if self.articles_analyzed == 0:
                raise ValueError(
                    "Known sentiment requires analyzed articles."
                )

        return self


#########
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
