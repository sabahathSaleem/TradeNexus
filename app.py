from agent_Hedging.hedging_page import show_option_hedging_page
from agent_Summary.summary_page import show_summary_trade_page
import plotly.graph_objects as go
import sys
from pathlib import Path

import streamlit as st
from agent_OptionChain.option_page import show_options_page as render_option_chain_page
from agent_TechnicalAnalysis.chart_page import show_technical_chart_page

# Make the existing agent modules accessible without
# restructuring our working backend at this stage.
PROJECT_ROOT = Path(__file__).resolve().parent

sys.path.insert(
    0,
    str(PROJECT_ROOT / "agent_MarketSentiment")
)


# Configure the browser page and dashboard layout.
st.set_page_config(
    page_title="TradingNexus",
    page_icon="📈",
    layout="wide"
)


def show_sentiment_result(result):
    """Render the validated sentiment assessment,
    including directional signals, market drivers and risks."""

    st.subheader("AI Market Intelligence")

    sentiment = result.sentiment.value.upper()

    col1, col2, col3, col4 = st.columns(4)

    col1.metric("Sentiment", sentiment)

    col2.metric(
        "Sentiment Score",
        f"{result.sentiment_score:+.2f}"
    )

    col3.metric(
        "Model Confidence",
        f"{result.confidence:.2f}"
    )

    col4.metric(
        "Potential Impact",
        result.impact.value.upper()
    )

    st.caption(
        "Model confidence is an uncalibrated assessment, "
        "not the probability of a successful trade."
    )

    # Avoid displaying a neutral-looking gauge when
    # there is insufficient evidence to assess sentiment.
    if sentiment != "UNKNOWN":

        fig = go.Figure(go.Indicator(

            mode="gauge+number",

            value=result.sentiment_score,

            title={"text": "Market Sentiment"},

            gauge={
                "axis": {
                    "range": [-1, 1],
                    "tickvals": [-1, 0, 1],
                    "ticktext": [
                        "Bearish",
                        "Neutral",
                        "Bullish"
                    ]
                },

                "bar": {"color": "#2563eb"},

                "steps": [
                    {"range": [-1, -0.2],
                     "color": "#ef4444"},

                    {"range": [-0.2, 0.2],
                     "color": "#94a3b8"},

                    {"range": [0.2, 1],
                     "color": "#22c55e"}
                ]
            }
        ))

        fig.update_layout(height=280)

        st.plotly_chart(fig)

    else:
        st.warning("Insufficient evidence to assess sentiment.")

    st.subheader("Market Summary")

    st.info(result.summary)

    st.subheader("Key Market Drivers")

    for driver in result.key_market_drivers:

        direction = driver.sentiment.value.upper()

        message = (
            f"{direction} | {driver.description}"
        )

        if direction == "BULLISH":
            st.success(message)

        elif direction == "BEARISH":
            st.error(message)

        else:
            st.info(message)

        st.caption(
            "Evidence: " +
            ", ".join(driver.evidence_ids)
        )

    st.subheader("Affected Sectors")

    if result.affected_sectors:
        st.write(", ".join(result.affected_sectors))
    else:
        st.write("No sectors identified.")

    st.subheader("Risks and Uncertainty")

    for risk in result.risks:
        st.warning(risk)

    with st.expander("View Complete AI Response"):

        st.json(result.model_dump(mode="json"))


def analyze_market_sentiment(articles):
    """Convert processed news into a validated news batch
    and delegate sentiment analysis to the Groq-based analyzer."""

    from datetime import datetime, timezone
    from models import NewsArticle, NewsBatch
    from llm_client import LLMClient
    from sentiment_analyzer import SentimentAnalyzer

    validated_articles = [
        NewsArticle.model_validate(article)
        for article in articles
    ]

    batch = NewsBatch(
        collected_at=datetime.now(timezone.utc),
        articles=validated_articles
    )

    llm = LLMClient()

    try:
        analyzer = SentimentAnalyzer(llm)

        return analyzer.analyze(
            batch,
            instrument="NIFTY 50"
        )

    finally:
        llm.close()


def show_sentiment_page():
    """Fetch and display news, then analyze it on demand.
    Keep results in session state so navigation does not trigger API calls."""

    st.header("📰 Market Sentiment")
    st.caption("Financial news intelligence for NIFTY 50")

    if st.button("Fetch Latest News", type="primary"):

        # A new batch invalidates the previous analysis and article count.
        st.session_state.pop("news", None)
        st.session_state.pop("raw_count", None)
        st.session_state.pop("sentiment_result", None)

        try:
            with st.spinner("Collecting financial news..."):
                from news_fetcher import fetch_all_news
                from news_processor import process_news

                raw_news = fetch_all_news()
                processed_news = process_news(raw_news)

                st.session_state["news"] = processed_news
                st.session_state["raw_count"] = len(raw_news)

        except Exception as error:
            st.error(f"News collection failed: {error}")

    if "news" not in st.session_state:
        st.info("Click Fetch Latest News to begin.")
        return

    articles = st.session_state["news"]

    # Run the analysis before rendering the metrics so the sentiment
    # changes immediately on the same Streamlit rerun.
    if articles and st.button("Analyze Sentiment", type="primary"):

        st.session_state.pop("sentiment_result", None)

        try:
            with st.spinner("AI is analyzing market sentiment..."):
                result = analyze_market_sentiment(articles)
                st.session_state["sentiment_result"] = result

        except Exception as error:
            st.error(f"Sentiment analysis failed: {error}")

    saved_result = st.session_state.get("sentiment_result")

    col1, col2, col3 = st.columns(3)

    col1.metric("Raw Articles", st.session_state.get("raw_count", 0))
    col2.metric("Usable Articles", len(articles))

    col3.metric(
        "Market Sentiment",
        saved_result.sentiment.value.upper()
        if saved_result is not None else "Not analyzed"
    )

    if not articles:
        st.warning("No usable recent news is available.")
        return

    # Display saved analysis even after other widgets trigger reruns.
    if saved_result is not None:
        show_sentiment_result(saved_result)

    st.divider()
    st.subheader("Latest Financial News")

    for index, article in enumerate(articles, start=1):

        # Use the same N1, N2, ... IDs as the sentiment analyzer
        # so market-driver evidence can be traced to the news list.
        with st.expander(f"N{index} | {article['title']}"):

            st.caption(
                f"{article['source']} | "
                f"{article['published_utc']}"
            )

            st.write(article["summary"])

            if article.get("link"):
                st.write("Original article:", article["link"])


def show_charts_page():
    """Display candlestick charts and technical analysis."""

    st.header("📈 Technical Chart Analysis")

    timeframe = st.selectbox(
        "Timeframe",
        ["5 minutes", "15 minutes", "1 hour", "1 day"]
    )

    st.info(f"{timeframe} chart data integration is pending.")

    st.write("- Candlestick charts")
    st.write("- EMA, RSI and VWAP")
    st.write("- Demand and Supply Zones")
    st.write("- Fair Value Gaps (FVG)")
    st.write("- Break of Structure (BOS)")
    st.write("- Change of Character (CHoCH)")
    st.write("- Liquidity Zones")


def show_trade_page():
    """Combine signals from other agents before
    producing a hypothetical trade recommendation."""

    st.header("🎯 Summary & Trade Suggestion")

    col1, col2, col3 = st.columns(3)

    col1.metric("News Signal", "Pending")
    col2.metric("Options Signal", "Pending")
    col3.metric("Technical Signal", "Pending")

    st.warning("NO TRADE — insufficient market analysis.")


def show_hedging_page():
    """Display hedging strategies and risk calculations."""

    st.header("🛡️ Option Hedging")

    st.selectbox(
        "Strategy",
        ["Bull Call Spread",
         "Bear Put Spread",
         "Protective Put",
         "Iron Condor"]
    )

    st.info("Option pricing and payoff calculator pending.")


def main():
    """Render the common navigation and selected page."""

    st.title("TradingNexus")

    st.caption(
        "Market Intelligence | Technical Analysis | Risk Management"
    )

    st.sidebar.title("TradingNexus")

    st.sidebar.selectbox(
        "Instrument",
        ["NIFTY 50"]
    )

    pages = {
        "Market Sentiment": show_sentiment_page,
        "Option Chain": render_option_chain_page,
        "Technical Charts": show_technical_chart_page,
        "Summary & Trade": show_summary_trade_page,
        "Option Hedging": show_option_hedging_page
    }

    selected_page = st.sidebar.radio(
        "Navigation",
        list(pages.keys())
    )

    st.sidebar.divider()

    st.sidebar.caption("Research and paper trading prototype")

    # Each dictionary value is a function. Execute only
    # the function corresponding to the selected page.
    pages[selected_page]()


if __name__ == "__main__":
    main()
