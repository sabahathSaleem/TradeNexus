
import pandas as pd


def calculate_rsi(close, period=14):
    """
    Calculate RSI using Wilder's smoothing method.

    RSI measures the strength of recent upward and
    downward price movements.
    """

    rsi = pd.Series(
        float("nan"),
        index=close.index
    )

    if len(close) <= period:
        return rsi

    changes = close.diff()

    gains = changes.clip(lower=0)
    losses = -changes.clip(upper=0)

    # Wilder's initial average uses a simple mean.
    avg_gain = gains.iloc[1:period + 1].mean()
    avg_loss = losses.iloc[1:period + 1].mean()

    for i in range(period, len(close)):

        if i > period:

            avg_gain = (
                avg_gain * (period - 1) + gains.iloc[i]
            ) / period

            avg_loss = (
                avg_loss * (period - 1) + losses.iloc[i]
            ) / period

        if avg_loss == 0:

            rsi.iloc[i] = 100 if avg_gain > 0 else 50

        else:

            relative_strength = avg_gain / avg_loss

            rsi.iloc[i] = (
                100 - 100 / (1 + relative_strength)
            )

    return rsi


def identify_swings(df, window=2):
    """
    Identify confirmed local swing highs and swing lows.

    A swing is only confirmed after 'window' future
    candles have closed.
    """

    swings = []

    for i in range(window, len(df) - window):

        current = df.iloc[i]

        surrounding = df.iloc[
            i - window:i + window + 1
        ]

        neighbors = surrounding.drop(
            index=current.name
        )

        if current["high"] > neighbors["high"].max():

            swings.append({
                "type": "HIGH",
                "timestamp": current["timestamp"],
                "price": current["high"],
                "confirmed_at":
                    df.iloc[i + window]["timestamp"]
            })

        if current["low"] < neighbors["low"].min():

            swings.append({
                "type": "LOW",
                "timestamp": current["timestamp"],
                "price": current["low"],
                "confirmed_at":
                    df.iloc[i + window]["timestamp"]
            })

    return swings


def calculate_indicators(df):
    """
    Add technical indicators and determine an initial
    EMA-based directional classification.
    """

    df = df.sort_values(
        "timestamp"
    ).reset_index(drop=True).copy()

    # EMA gives more importance to recent prices.
    df["ema20"] = df["close"].ewm(
        span=20,
        adjust=False,
        min_periods=20
    ).mean()

    df["ema50"] = df["close"].ewm(
        span=50,
        adjust=False,
        min_periods=50
    ).mean()

    df["rsi"] = calculate_rsi(df["close"])

    swings = identify_swings(df)

    latest = df.iloc[-1]

    # This is a simple trend classification rule.
    # It is not a complete ICT or trading signal.
    if latest["close"] > latest["ema20"] > latest["ema50"]:

        direction = "BULLISH"

    elif latest["close"] < latest["ema20"] < latest["ema50"]:

        direction = "BEARISH"

    else:

        direction = "INDETERMINATE"

    metrics = {
        "close": float(latest["close"]),
        "ema20": float(latest["ema20"]),
        "ema50": float(latest["ema50"]),
        "rsi": float(latest["rsi"]),
        "direction": direction
    }

    return df, metrics, swings


if __name__ == "__main__":

    from agent_TechnicalAnalysis.mock_chart_data import (
        generate_mock_chart_data
    )

    df = generate_mock_chart_data()

    df, metrics, swings = calculate_indicators(df)

    print("\nTechnical Metrics")

    for key, value in metrics.items():
        print(f"{key}: {value}")

    print("\nRecent Swing Points:")

    for swing in swings[-5:]:
        print(swing)
