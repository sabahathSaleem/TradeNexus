
STRATEGIES = [
    "Bull Call Spread",
    "Bull Put Spread",
    "Bear Put Spread",
    "Bear Call Spread",
    "Iron Condor"
]


def create_option_leg(df, action, option_type, strike):
    """
    Retrieve the requested option premium from the
    existing option chain and construct one strategy leg.
    """

    matches = df[df["strike"] == strike]

    if matches.empty:
        raise ValueError(
            f"Strike {strike} is not available."
        )

    row = matches.iloc[0]

    if option_type == "CE":
        premium = row["call_ltp"]

    else:
        premium = row["put_ltp"]

    return {
        "action": action,
        "option_type": option_type,
        "strike": float(strike),
        "premium": float(premium),
        "expiry": str(row["expiry"])
    }


def build_strategy(df, strategy, atm, width=100):
    """
    Construct equal-quantity, same-expiry strategy legs.

    The selected ATM strike and width determine the
    strikes used in this synthetic example.
    """

    if width <= 0:
        raise ValueError("Strike width must be positive.")

    if df["expiry"].nunique() != 1:
        raise ValueError("A single expiry is required.")

    if strategy == "Bull Call Spread":

        leg_specs = [
            ("BUY", "CE", atm),
            ("SELL", "CE", atm + width)
        ]

    elif strategy == "Bull Put Spread":

        leg_specs = [
            ("SELL", "PE", atm),
            ("BUY", "PE", atm - width)
        ]

    elif strategy == "Bear Put Spread":

        leg_specs = [
            ("BUY", "PE", atm),
            ("SELL", "PE", atm - width)
        ]

    elif strategy == "Bear Call Spread":

        leg_specs = [
            ("SELL", "CE", atm),
            ("BUY", "CE", atm + width)
        ]

    elif strategy == "Iron Condor":

        leg_specs = [
            ("BUY", "PE", atm - 2 * width),
            ("SELL", "PE", atm - width),

            ("SELL", "CE", atm + width),
            ("BUY", "CE", atm + 2 * width)
        ]

    else:

        raise ValueError("Unsupported strategy.")

    legs = []

    for action, option_type, strike in leg_specs:

        leg = create_option_leg(
            df,
            action,
            option_type,
            strike
        )

        legs.append(leg)

    return legs


if __name__ == "__main__":

    from agent_OptionChain.mock_option_data import (
        generate_mock_option_chain
    )

    from agent_OptionChain.option_analyzer import (
        normalize_option_chain
    )

    df = normalize_option_chain(
        generate_mock_option_chain()
    )

    legs = build_strategy(
        df,
        "Bull Call Spread",
        atm=24850,
        width=100
    )

    for leg in legs:
        print(leg)
