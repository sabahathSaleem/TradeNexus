
import pandas as pd


def normalize_option_chain(raw_chain):
    """
    Convert the nested option chain response into a flat
    DataFrame, making calculations and UI display easier.
    """

    if not raw_chain:
        raise ValueError("Option chain data is empty.")

    records = []

    for row in raw_chain:

        # Extract Call and Put market data separately.
        call = row["call_options"]["market_data"]
        put = row["put_options"]["market_data"]

        records.append({
            "strike": row["strike_price"],
            "spot_price": row["underlying_spot_price"],
            "expiry": row["expiry"],

            "call_oi": call["oi"],
            "call_change_oi": call["oi"] - call["prev_oi"],
            "call_ltp": call["ltp"],
            "call_volume": call["volume"],

            "put_oi": put["oi"],
            "put_change_oi": put["oi"] - put["prev_oi"],
            "put_ltp": put["ltp"],
            "put_volume": put["volume"]
        })

    return pd.DataFrame(records).sort_values("strike").reset_index(drop=True)


def calculate_max_pain(df):
    """
    Find the candidate settlement strike with the lowest
    aggregate intrinsic-value payout for open options.

    This is a simplified expiry-based calculation.
    """

    payouts = {}

    for settlement_price in df["strike"]:

        # Calls have intrinsic value when settlement
        # is above their strike price.
        call_payout = (
            (settlement_price - df["strike"]).clip(lower=0)
            * df["call_oi"]
        ).sum()

        # Puts have intrinsic value when settlement
        # is below their strike price.
        put_payout = (
            (df["strike"] - settlement_price).clip(lower=0)
            * df["put_oi"]
        ).sum()

        payouts[settlement_price] = call_payout + put_payout

    return min(payouts, key=payouts.get)


def calculate_option_metrics(df):
    """
    Calculate important option chain indicators from
    the normalized DataFrame.
    """

    if df.empty:
        raise ValueError("Cannot analyze an empty option chain.")

    spot_price = df["spot_price"].iloc[0]

    # Find the strike with the smallest distance from spot.
    atm_index = (df["strike"] - spot_price).abs().idxmin()
    atm_strike = df.loc[atm_index, "strike"]

    total_call_oi = df["call_oi"].sum()
    total_put_oi = df["put_oi"].sum()

    # Avoid division by zero.
    pcr = (
        total_put_oi / total_call_oi
        if total_call_oi > 0
        else None
    )

    # Look for Put OI concentration below or at ATM.
    support_rows = df[df["strike"] <= atm_strike]

    support = support_rows.loc[
        support_rows["put_oi"].idxmax(), "strike"
    ]

    # Look for Call OI concentration above or at ATM.
    resistance_rows = df[df["strike"] >= atm_strike]

    resistance = resistance_rows.loc[
        resistance_rows["call_oi"].idxmax(), "strike"
    ]

    return {
        "spot_price": spot_price,
        "atm_strike": atm_strike,
        "total_call_oi": total_call_oi,
        "total_put_oi": total_put_oi,
        "pcr": pcr,
        "support": support,
        "resistance": resistance,
        "max_pain": calculate_max_pain(df)
    }


if __name__ == "__main__":

    from agent_OptionChain.mock_option_data import (
        generate_mock_option_chain
    )

    raw_data = generate_mock_option_chain()

    df = normalize_option_chain(raw_data)

    print("\nOPTION CHAIN\n")
    print(df.to_string(index=False))

    metrics = calculate_option_metrics(df)

    print("\nOPTION CHAIN METRICS\n")

    for key, value in metrics.items():
        print(f"{key}: {value}")
