
def normalize_direction(value):
    """
    Convert different agent classifications into
    a common directional representation.
    """

    # Handle both enums and ordinary strings.
    value = getattr(value, "value", value)

    direction = str(value).upper().replace("_", " ").strip()

    if direction in ["BULLISH", "SLIGHTLY BULLISH"]:
        return "BULLISH"

    if direction in ["BEARISH", "SLIGHTLY BEARISH"]:
        return "BEARISH"

    # Mixed sentiment, range bound and unavailable evidence
    # do not establish a directional consensus.
    return "INDETERMINATE"


def determine_consensus(news, options, technical):
    """
    Establish a directional consensus only when all
    three agents agree.

    This intentionally conservative rule is for
    prototype testing.
    """

    directions = [
        normalize_direction(news),
        normalize_direction(options),
        normalize_direction(technical)
    ]

    if all(direction == "BULLISH" for direction in directions):

        return "BULLISH"

    if all(direction == "BEARISH" for direction in directions):

        return "BEARISH"

    return "INDETERMINATE"


def consolidate_agent_results(
    news_result,
    option_result,
    technical_result
):
    """
    Combine the structured outputs of all three agents.

    This function does not fetch market data or call
    the LLM again. It works with existing analysis results.
    """

    news_direction = (
        news_result.sentiment.value.upper()
        if news_result is not None
        else "NOT ANALYZED"
    )

    option_direction = (
        option_result.direction.value
        if option_result is not None
        else "NOT ANALYZED"
    )

    technical_direction = (
        technical_result.direction
        if technical_result is not None
        else "NOT ANALYZED"
    )

    consensus = determine_consensus(
        news_direction,
        option_direction,
        technical_direction
    )

    signals = [
        {
            "Agent": "Market Sentiment",
            "Signal": news_direction
        },
        {
            "Agent": "Option Chain",
            "Signal": option_direction
        },
        {
            "Agent": "Technical Analysis",
            "Signal": technical_direction
        }
    ]

    if any(
        result is None
        for result in [
            news_result,
            option_result,
            technical_result
        ]
    ):

        reason = "One or more agents have not been analyzed."

    elif consensus == "INDETERMINATE":

        reason = (
            "Signals conflict or do not provide "
            "sufficient directional confirmation."
        )

    else:

        reason = (
            f"All three agents agree on a "
            f"{consensus.lower()} directional bias "
            "under the prototype consensus rule."
        )

    # Select a strategy family only for simulation.
    # No actual trade is authorized by this module.
    if consensus == "BULLISH":

        demo_strategy = "Bull Call Spread"

    elif consensus == "BEARISH":

        demo_strategy = "Bear Put Spread"

    else:

        demo_strategy = "No Setup"

    return {
        "signals": signals,
        "consensus": consensus,
        "reason": reason,
        "demo_strategy": demo_strategy,
        "live_trade_allowed": False,
        "live_trade_block_reason": (
            "News and synthetic market snapshots are "
            "not synchronized and validated."
        )
    }


if __name__ == "__main__":

    examples = [
        ("BULLISH", "BULLISH", "BULLISH"),
        ("BEARISH", "BEARISH", "BEARISH"),
        ("BULLISH", "SLIGHTLY BULLISH", "BULLISH"),
        ("BULLISH", "BEARISH", "BULLISH"),
        ("MIXED", "BULLISH", "BULLISH")
    ]

    for news, options, technical in examples:

        result = determine_consensus(
            news, options, technical
        )

        print(
            f"{news} | {options} | {technical} "
            f"=> {result}"
        )
