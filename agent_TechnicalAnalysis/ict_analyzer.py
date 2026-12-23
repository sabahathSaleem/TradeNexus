
def detect_fair_value_gaps(df):
    """
    Identify bullish and bearish three-candle price imbalances.

    A gap remains active until subsequent price data reaches
    its far boundary.
    """

    gaps = []

    for i in range(2, len(df)):

        first = df.iloc[i - 2]
        third = df.iloc[i]

        # Avoid treating overnight gaps as intraday FVGs.
        if (
            third["timestamp"] - first["timestamp"]
        ).total_seconds() != 600:
            continue

        if third["low"] > first["high"]:

            gap_type = "BULLISH"
            lower = first["high"]
            upper = third["low"]

        elif third["high"] < first["low"]:

            gap_type = "BEARISH"
            lower = third["high"]
            upper = first["low"]

        else:
            continue

        future = df.iloc[i + 1:]

        status = "UNTOUCHED"

        # Track whether prices later reach the gap.
        if not future.empty:

            if gap_type == "BULLISH":

                if future["low"].min() <= lower:
                    status = "FAR_EDGE_REACHED"

                elif future["low"].min() <= upper:
                    status = "TOUCHED"

            else:

                if future["high"].max() >= upper:
                    status = "FAR_EDGE_REACHED"

                elif future["high"].max() >= lower:
                    status = "TOUCHED"

        gaps.append({
            "type": gap_type,
            "lower": float(lower),
            "upper": float(upper),
            "timestamp": third["timestamp"],
            "status": status
        })

    return gaps


def detect_market_structure(df, swings):
    """
    Detect breaks of confirmed swing levels.

    The first break establishes an initial direction.
    Further breaks in that direction are labelled BOS.
    Opposite breaks are labelled CHoCH candidates.
    """

    events = []
    last_direction = None

    levels = {
        "HIGH": None,
        "LOW": None
    }

    pending_swings = sorted(
        swings,
        key=lambda item: item["confirmed_at"]
    )

    swing_index = 0
    previous_close = None

    for row in df.itertuples(index=False):

        # Only use swings that are already confirmed
        # at the current candle.
        while swing_index < len(pending_swings):

            swing = pending_swings[swing_index]

            if swing["confirmed_at"] > row.timestamp:
                break

            levels[swing["type"]] = swing

            swing_index += 1

        if previous_close is None:

            previous_close = row.close
            continue

        direction = None
        broken_level = None

        high = levels["HIGH"]
        low = levels["LOW"]

        if (
            high is not None
            and previous_close <= high["price"]
            and row.close > high["price"]
        ):

            direction = "BULLISH"
            broken_level = high["price"]

            # Do not report another break of the same swing.
            levels["HIGH"] = None

        elif (
            low is not None
            and previous_close >= low["price"]
            and row.close < low["price"]
        ):

            direction = "BEARISH"
            broken_level = low["price"]

            levels["LOW"] = None

        if direction is not None:

            if last_direction is None:
                event_type = "Initial Break"

            elif direction == last_direction:
                event_type = "BOS"

            else:
                event_type = "CHoCH"

            events.append({
                "event": event_type,
                "direction": direction,
                "price": float(broken_level),
                "timestamp": row.timestamp,
                "close": float(row.close)
            })

            last_direction = direction

        previous_close = row.close

    return events


def identify_demand_supply_zones(df, swings):
    """
    Create simplified candidate demand and supply zones
    from confirmed swing candles.

    A zone is invalidated when a later candle closes
    beyond its outer boundary.
    """

    zones = []

    for swing in swings:

        matches = df[
            df["timestamp"] == swing["timestamp"]
        ]

        if matches.empty:
            continue

        candle = matches.iloc[0]

        future = df[
            df["timestamp"] > swing["confirmed_at"]
        ]

        if swing["type"] == "LOW":

            zone_type = "DEMAND"

            lower = candle["low"]

            upper = min(
                candle["open"],
                candle["close"]
            )

            invalidated = (
                future["close"] < lower
            ).any()

        else:

            zone_type = "SUPPLY"

            lower = max(
                candle["open"],
                candle["close"]
            )

            upper = candle["high"]

            invalidated = (
                future["close"] > upper
            ).any()

        if upper <= lower:
            continue

        zones.append({
            "type": zone_type,
            "lower": float(lower),
            "upper": float(upper),
            "timestamp": swing["confirmed_at"],
            "status": (
                "INVALIDATED"
                if invalidated else "ACTIVE"
            )
        })

    return zones


if __name__ == "__main__":

    from agent_TechnicalAnalysis.mock_chart_data import (
        generate_mock_chart_data
    )

    from agent_TechnicalAnalysis.chart_analyzer import (
        calculate_indicators
    )

    df = generate_mock_chart_data()

    df, metrics, swings = calculate_indicators(df)

    gaps = detect_fair_value_gaps(df)

    events = detect_market_structure(df, swings)

    zones = identify_demand_supply_zones(df, swings)

    print("Fair Value Gaps:", len(gaps))
    print("Structure Events:", len(events))
    print("Demand/Supply Zones:", len(zones))

    print("\nRecent Structure Events:")

    for event in events[-5:]:
        print(event)
