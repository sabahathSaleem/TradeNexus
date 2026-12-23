
import numpy as np
import pandas as pd


def generate_mock_chart_data():
    """
    Generate synthetic five-minute NIFTY candles.

    The generated data contains upward and downward movements
    so that we can test technical indicators and chart patterns
    without depending on a live market data API.
    """

    rng = np.random.default_rng(42)

    timestamps = []

    # Create three sample trading sessions.
    # These timestamps are for demonstration only.
    sample_days = pd.bdate_range(
        start="2026-12-16",
        periods=3
    )

    for day in sample_days:

        session_start = day + pd.Timedelta(
            hours=9,
            minutes=15
        )

        session = pd.date_range(
            start=session_start,
            periods=75,
            freq="5min"
        )

        timestamps.extend(session)

    count = len(timestamps)

    # Introduce different trend phases into the sample data.
    trend = np.repeat([2.0, -2.0, 3.0], 75)

    fluctuations = rng.normal(
        loc=0,
        scale=18,
        size=count
    )

    close = 24850 + np.cumsum(
        trend + fluctuations
    )

    # Each candle opens near the previous closing price.
    open_price = np.concatenate(
        ([24850], close[:-1])
    )

    # Ensure highs and lows always surround open and close.
    high = np.maximum(
        open_price, close
    ) + rng.uniform(4, 18, count)

    low = np.minimum(
        open_price, close
    ) - rng.uniform(4, 18, count)

    df = pd.DataFrame({
        "timestamp": timestamps,
        "open": open_price.round(2),
        "high": high.round(2),
        "low": low.round(2),
        "close": close.round(2)
    })

    return df


if __name__ == "__main__":

    df = generate_mock_chart_data()

    print(df.head(10))

    print("\nTotal candles:", len(df))
