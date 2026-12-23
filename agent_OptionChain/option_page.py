from agent_OptionChain.option_ai_analyzer import (
    analyze_option_chain_with_ai
)
import os

import streamlit as st
import plotly.express as px

from dotenv import load_dotenv

from agent_OptionChain.mock_option_data import (
    generate_mock_option_chain
)

from agent_OptionChain.option_analyzer import (
    normalize_option_chain,
    calculate_option_metrics
)


def show_options_page():
    """
    Display the Option Chain Intelligence dashboard.

    Data generation and calculations are handled by separate
    modules. This function focuses mainly on presenting results.
    """

    load_dotenv()

    data_mode = os.getenv("OPTION_DATA_MODE", "demo").lower()

    st.title("Option Chain Intelligence")
    st.caption("NIFTY 50 | Open Interest & Options Analysis")

    # Prevent synthetic data from being silently shown as live data.
    if data_mode != "demo":
        st.error("Live Upstox integration is not configured yet.")
        return

    st.warning("DEMO MODE — Synthetic data, not live market data.")

    # Fetch, normalize and analyze the sample option chain.
    raw_data = generate_mock_option_chain()
    df = normalize_option_chain(raw_data)
    metrics = calculate_option_metrics(df)

    st.caption(f"Sample expiry: {df['expiry'].iloc[0]}")

    # Display the most important metrics in a compact row.
    col1, col2, col3, col4 = st.columns(4)

    col1.metric(
        "NIFTY Spot",
        f"{metrics['spot_price']:,.2f}"
    )

    col2.metric(
        "ATM Strike",
        f"{metrics['atm_strike']:,.0f}"
    )

    pcr = metrics["pcr"]

    col3.metric(
        "Put Call Ratio",
        f"{pcr:.2f}" if pcr is not None else "N/A"
    )

    col4.metric(
        "Max Pain",
        f"{metrics['max_pain']:,.0f}"
    )

    # Second row contains OI-based levels and total open interest.
    col5, col6, col7, col8 = st.columns(4)

    col5.metric(
        "Potential Support",
        f"{metrics['support']:,.0f}"
    )

    col6.metric(
        "Potential Resistance",
        f"{metrics['resistance']:,.0f}"
    )

    col7.metric(
        "Total Call OI",
        f"{metrics['total_call_oi'] / 100000:.2f} L"
    )

    col8.metric(
        "Total Put OI",
        f"{metrics['total_put_oi'] / 100000:.2f} L"
    )

    st.divider()

    # Use tabs to keep the dashboard compact.
    tab1, tab2, tab3 = st.tabs([
        "OI Distribution",
        "Change in OI",
        "Option Chain"
    ])

    with tab1:

        fig = px.bar(
            df,
            x="strike",
            y=["call_oi", "put_oi"],
            barmode="group",
            color_discrete_sequence=["#EF5350", "#26A69A"],
            template="plotly_dark"
        )

        fig.add_vline(
            x=metrics["atm_strike"],
            line_dash="dash",
            line_color="#FBBF24",
            annotation_text="ATM"
        )

        fig.update_layout(
            height=400,
            xaxis_title="Strike Price",
            yaxis_title="Open Interest",
            legend_title_text="Option Type",
            paper_bgcolor="#0E1117",
            plot_bgcolor="#0E1117"
        )

        st.plotly_chart(fig, use_container_width=True)

    with tab2:

        fig = px.bar(
            df,
            x="strike",
            y=["call_change_oi", "put_change_oi"],
            barmode="group",
            color_discrete_sequence=["#EF5350", "#26A69A"],
            template="plotly_dark"
        )

        fig.update_layout(
            height=400,
            xaxis_title="Strike Price",
            yaxis_title="Change in OI",
            legend_title_text="Option Type",
            paper_bgcolor="#0E1117",
            plot_bgcolor="#0E1117"
        )

        st.plotly_chart(fig, use_container_width=True)

    with tab3:

        # Arrange columns in the familiar Call | Strike | Put format.
        display_df = df[[
            "call_volume",
            "call_change_oi",
            "call_oi",
            "call_ltp",
            "strike",
            "put_ltp",
            "put_oi",
            "put_change_oi",
            "put_volume"
        ]].copy()

        display_df.columns = [
            "CE Volume",
            "CE Chg OI",
            "CE OI",
            "CE LTP",
            "Strike",
            "PE LTP",
            "PE OI",
            "PE Chg OI",
            "PE Volume"
        ]

        st.dataframe(
            display_df,
            use_container_width=True,
            hide_index=True,
            height=500
        )

    st.caption(
        "Research prototype only. OI-based levels and Max Pain "
        "are not guaranteed price predictions."
    )

    
    st.divider()
    st.subheader("AI Option Chain Intelligence")

    st.caption("AOC scenario analysis with RAG")

    states = [
        "Unknown",
        "Strong",
        "Weak to Top",
        "Weak to Bottom"
    ]

    # Manually select conditions to test our AOC rule engine.
    col1, col2 = st.columns(2)

    support_state = col1.selectbox(
        "Demo Support State",
        states
    )

    resistance_state = col2.selectbox(
        "Demo Resistance State",
        states
    )

    st.caption(
        "Manually assumed conditions for demo testing."
    )

    snapshot = (
        df.to_json(orient="records"),
        support_state,
        resistance_state
    )

    # Remove outdated analysis if inputs have changed.
    if st.session_state.get("option_ai_snapshot") != snapshot:

        st.session_state.pop("option_ai_result", None)

        st.session_state["option_ai_snapshot"] = snapshot

    if st.button(
        "Analyze Option Chain with AI",
        type="primary"
    ):

        st.session_state.pop("option_ai_result", None)

        try:

            with st.spinner("Retrieving AOC knowledge..."):

                result = analyze_option_chain_with_ai(
                    df,
                    metrics,
                    support_state,
                    resistance_state
                )

                st.session_state["option_ai_result"] = result

        except Exception as error:

            st.error(f"Option chain analysis failed: {error}")

    result = st.session_state.get("option_ai_result")

    if result is not None:

        direction = result.direction.value

        if "BULLISH" in direction:
            st.success(direction)

        elif "BEARISH" in direction:
            st.error(direction)

        else:
            st.warning(direction)

        if result.scenario_number is not None:

            st.caption(
                f"AOC Scenario {result.scenario_number}"
                f" — {result.scenario_name}"
            )

        else:
            st.caption("AOC scenario not determined.")

        table_data = [
            item.model_dump()
            for item in result.indicators
        ]

        st.dataframe(
            table_data,
            use_container_width=True,
            hide_index=True
        )

        st.markdown("**AI Summary**")
        st.write(result.summary)

        st.markdown("**Risk Flags**")

        for risk in result.risks:
            st.write(f"- {risk}")

        with st.expander("RAG Knowledge Sources"):

            for reference in result.references:
                st.write(reference)

