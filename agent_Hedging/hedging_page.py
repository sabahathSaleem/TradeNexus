
import streamlit as st
import plotly.graph_objects as go
import numpy as np

from agent_OptionChain.mock_option_data import (
    generate_mock_option_chain
)

from agent_OptionChain.option_analyzer import (
    normalize_option_chain
)

from agent_Hedging.strategy_builder import (
    STRATEGIES,
    build_strategy
)

from agent_Hedging.payoff_calculator import (
    calculate_payoff,
    calculate_strategy_metrics,
    generate_payoff_curve
)


def show_option_hedging_page():
    """
    Display an interactive options strategy simulator.

    All premiums come from the existing synthetic
    option chain. No real orders are generated.
    """

    st.title("Option Hedging & Risk Management")

    st.warning(
        "DEMO MODE — Synthetic premiums and expiry payoff only."
    )

    df = normalize_option_chain(
        generate_mock_option_chain()
    )

    spot = float(df["spot_price"].iloc[0])

    # Find the closest available strike to spot.
    atm_index = (
        df["strike"] - spot
    ).abs().idxmin()

    atm = float(df.loc[atm_index, "strike"])

    st.caption(
        f"Sample NIFTY Spot: {spot:,.2f} | "
        f"Sample expiry: {df['expiry'].iloc[0]}"
    )

    col1, col2 = st.columns(2)

    strategy = col1.selectbox(
        "Strategy",
        STRATEGIES
    )

    width = col2.selectbox(
        "Strike Width",
        [50, 100, 150, 200],
        index=1
    )

    col3, col4 = st.columns(2)

    lot_size = col3.number_input(
        "Assumed Lot Size (Demo)",
        min_value=1,
        value=1,
        step=1
    )

    lots = col4.number_input(
        "Number of Lots",
        min_value=1,
        value=1,
        step=1
    )

    quantity = int(lot_size * lots)

    st.caption(
        "Lot size is an assumed simulation input, "
        "not an exchange-verified contract specification."
    )

    try:

        legs = build_strategy(
            df,
            strategy,
            atm,
            width
        )

        metrics = calculate_strategy_metrics(
            legs,
            quantity
        )

        curve = generate_payoff_curve(
            legs,
            spot,
            quantity
        )

    except ValueError as error:

        st.error(str(error))
        return

    st.subheader("Strategy Legs")

    st.dataframe(
        legs,
        hide_index=True,
        use_container_width=True
    )

    profit_col, loss_col, be_col, rr_col = st.columns(4)

    profit_col.metric(
        "Maximum Profit",
        f"₹{metrics['max_profit']:,.2f}"
    )

    loss_col.metric(
        "Maximum Loss",
        f"₹{metrics['max_loss']:,.2f}"
    )

    breakevens = ", ".join(
        f"{value:,.2f}"
        for value in metrics["breakevens"]
    )

    be_col.metric(
        "Breakeven",
        breakevens or "N/A"
    )

    rr_col.metric(
        "Reward / Risk",
        f"{metrics['reward_risk']:.2f} : 1"
    )

    premium_type = (
        "Net Credit"
        if metrics["net_premium"] >= 0
        else "Net Debit"
    )

    st.metric(
        premium_type,
        f"₹{abs(metrics['net_premium']):,.2f}"
    )

    st.divider()

    st.subheader("Expiry Payoff Diagram")

    fig = go.Figure()

    # Green shading for profitable settlement prices.
    fig.add_trace(
        go.Scatter(
            x=curve["settlement_price"],
            y=np.maximum(
                curve["profit_loss"], 0
            ),
            fill="tozeroy",
            line=dict(color="#26A69A"),
            name="Profit"
        )
    )

    # Red shading for loss-making settlement prices.
    fig.add_trace(
        go.Scatter(
            x=curve["settlement_price"],
            y=np.minimum(
                curve["profit_loss"], 0
            ),
            fill="tozeroy",
            line=dict(color="#EF5350"),
            name="Loss"
        )
    )

    fig.add_hline(
        y=0,
        line_color="#94A3B8",
        line_dash="dash"
    )

    fig.add_vline(
        x=spot,
        line_color="#60A5FA",
        annotation_text="Spot"
    )

    for breakeven in metrics["breakevens"]:

        fig.add_vline(
            x=breakeven,
            line_color="#FBBF24",
            line_dash="dot",
            annotation_text="Breakeven"
        )

    fig.update_layout(
        template="plotly_dark",
        paper_bgcolor="#0E1117",
        plot_bgcolor="#0E1117",
        height=450,

        xaxis_title="Settlement Price at Expiry",

        yaxis_title="Total Profit / Loss (₹)"
    )

    st.plotly_chart(
        fig,
        use_container_width=True
    )

    st.subheader("Settlement Price Simulator")

    settlement = st.slider(
        "Hypothetical NIFTY settlement price",
        min_value=int(curve["settlement_price"].min()),
        max_value=int(curve["settlement_price"].max()),
        value=int(spot),
        step=50
    )

    pnl = float(
        calculate_payoff(
            settlement,
            legs
        )
    ) * quantity

    st.metric(
        "Projected Expiry P&L",
        f"₹{pnl:,.2f}"
    )

    if pnl > 0:
        st.success("Profitable in this settlement scenario.")

    elif pnl < 0:
        st.error("Loss in this settlement scenario.")

    else:
        st.info("Breakeven in this settlement scenario.")

    st.caption(
        "Payoff excludes brokerage, taxes, slippage, margin "
        "requirements and changes in option value before expiry."
    )
