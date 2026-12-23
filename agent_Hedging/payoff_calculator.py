
import numpy as np
import pandas as pd


def calculate_payoff(settlement_price, legs):
    """
    Calculate the combined expiry profit or loss
    per unit across all option legs.

    Supports both a single settlement price and
    a NumPy array of possible settlement prices.
    """

    prices = np.asarray(
        settlement_price,
        dtype=float
    )

    total_payoff = np.zeros_like(prices)

    for leg in legs:

        strike = leg["strike"]
        premium = leg["premium"]

        if leg["option_type"] == "CE":

            intrinsic = np.maximum(
                prices - strike,
                0
            )

        elif leg["option_type"] == "PE":

            intrinsic = np.maximum(
                strike - prices,
                0
            )

        else:

            raise ValueError("Invalid option type.")

        if leg["action"] == "BUY":

            leg_payoff = intrinsic - premium

        elif leg["action"] == "SELL":

            leg_payoff = premium - intrinsic

        else:

            raise ValueError("Invalid option action.")

        total_payoff += leg_payoff

    return total_payoff


def calculate_strategy_metrics(legs, quantity=1):
    """
    Calculate exact expiry maximum profit, maximum loss
    and breakeven prices for our supported defined-risk
    strategies.
    """

    if not legs or quantity <= 0:
        raise ValueError("Invalid legs or quantity.")

    if len({leg["expiry"] for leg in legs}) != 1:
        raise ValueError("All legs must have the same expiry.")

    # A balanced Call position ensures there is no
    # unbounded right-tail exposure in supported spreads.
    net_calls = sum(
        1 if leg["action"] == "BUY" else -1
        for leg in legs
        if leg["option_type"] == "CE"
    )

    if net_calls != 0:
        raise ValueError("Unbalanced call exposure.")

    # Expiry option payoff is piecewise linear.
    # Its slope changes only at the strike prices.
    breakpoints = sorted({
        0.0,
        *[leg["strike"] for leg in legs]
    })

    payoff = calculate_payoff(
        breakpoints,
        legs
    )

    max_profit = float(np.max(payoff))
    max_loss = float(-np.min(payoff))

    if max_profit <= 0 or max_loss <= 0:

        raise ValueError(
            "Premiums do not produce a conventional "
            "positive-reward, positive-risk spread."
        )

    # Find exact zero crossings between consecutive
    # payoff breakpoints using linear interpolation.
    breakevens = []

    for i in range(len(breakpoints) - 1):

        x1 = breakpoints[i]
        x2 = breakpoints[i + 1]

        y1 = payoff[i]
        y2 = payoff[i + 1]

        if np.isclose(y1, 0):

            breakevens.append(float(x1))

        if y1 * y2 < 0:

            breakeven = (
                x1 - y1 * (x2 - x1) / (y2 - y1)
            )

            breakevens.append(float(breakeven))

    if np.isclose(payoff[-1], 0):

        breakevens.append(float(breakpoints[-1]))

    breakevens = sorted({
        round(value, 2)
        for value in breakevens
    })

    # Positive net premium means credit received.
    # Negative net premium means debit paid.
    net_premium = sum(
        leg["premium"]
        if leg["action"] == "SELL"
        else -leg["premium"]
        for leg in legs
    )

    return {
        "max_profit": max_profit * quantity,
        "max_loss": max_loss * quantity,
        "breakevens": breakevens,
        "net_premium": net_premium * quantity,
        "reward_risk": max_profit / max_loss
    }


def generate_payoff_curve(legs, spot, quantity=1):
    """
    Generate settlement prices and their corresponding
    expiry profit or loss for the interactive chart.
    """

    strikes = [leg["strike"] for leg in legs]

    lower = max(
        0,
        min(min(strikes), spot) - 500
    )

    upper = max(max(strikes), spot) + 500

    # Include the exact strike prices as chart points
    # so payoff corners appear in the correct locations.
    prices = np.unique(
        np.concatenate([
            np.linspace(lower, upper, 400),
            strikes
        ])
    )

    pnl = calculate_payoff(
        prices,
        legs
    ) * quantity

    return pd.DataFrame({
        "settlement_price": prices,
        "profit_loss": pnl
    })


if __name__ == "__main__":

    from agent_Hedging.strategy_builder import (
        build_strategy
    )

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

    metrics = calculate_strategy_metrics(
        legs,
        quantity=1
    )

    print(metrics)
