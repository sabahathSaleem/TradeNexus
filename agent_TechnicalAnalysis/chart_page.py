from agent_TechnicalAnalysis.chart_ai_analyzer import (
    analyze_chart_with_ai
)
from agent_TechnicalAnalysis.ict_analyzer import (
    detect_fair_value_gaps,
    detect_market_structure,
    identify_demand_supply_zones
)
import streamlit as st
import plotly.graph_objects as go

from plotly.subplots import make_subplots

from agent_TechnicalAnalysis.mock_chart_data import (
    generate_mock_chart_data
)

from agent_TechnicalAnalysis.chart_analyzer import (
    calculate_indicators
)


def show_technical_chart_page():
    """
    Render the technical analysis dashboard with candlesticks,
    moving averages, RSI and confirmed swing points.
    """

    st.title("Technical Chart Intelligence")

    st.warning(
        "DEMO MODE — Synthetic five-minute NIFTY candles."
    )

    raw_data = generate_mock_chart_data()

    df, metrics, swings = calculate_indicators(
        raw_data
    )

    gaps = detect_fair_value_gaps(df)

    structure_events = detect_market_structure(
        df, swings
    )

    zones = identify_demand_supply_zones(
        df, swings
    )

    col1, col2, col3, col4 = st.columns(4)

    col1.metric(
        "Latest Price",
        f"{metrics['close']:,.2f}"
    )

    col2.metric(
        "EMA 20",
        f"{metrics['ema20']:,.2f}"
    )

    col3.metric(
        "EMA 50",
        f"{metrics['ema50']:,.2f}"
    )

    col4.metric(
        "RSI 14",
        f"{metrics['rsi']:.2f}"
    )

    direction = metrics["direction"]

    if direction == "BULLISH":
        st.success("EMA Trend: BULLISH")

    elif direction == "BEARISH":
        st.error("EMA Trend: BEARISH")

    else:
        st.warning("EMA Trend: INDETERMINATE")

    # Give the user control over chart overlays.
    settings1, settings2, settings3 = st.columns(3)

    show_ema20 = settings1.checkbox(
        "EMA 20", value=True
    )

    show_ema50 = settings2.checkbox(
        "EMA 50", value=True
    )

    show_swings = settings3.checkbox(
        "Swing Points", value=True
    )

    ict1, ict2, ict3 = st.columns(3)

    show_fvg = ict1.checkbox(
        "Fair Value Gaps",
        value=True
    )

    show_structure = ict2.checkbox(
        "BOS / CHoCH",
        value=True
    )

    show_zones = ict3.checkbox(
        "Demand / Supply",
        value=True
    )

    # Use formatted timestamps as categories so overnight
    # gaps do not create large empty spaces on the demo chart.
    x = df["timestamp"].dt.strftime(
        "%d %b %H:%M"
    )

    # Main price chart above; RSI panel below.
    fig = make_subplots(
        rows=2,
        cols=1,
        shared_xaxes=True,
        vertical_spacing=0.04,
        row_heights=[0.78, 0.22]
    )

    fig.add_trace(

        go.Candlestick(
            x=x,
            open=df["open"],
            high=df["high"],
            low=df["low"],
            close=df["close"],
            name="NIFTY 50",
            increasing_line_color="#26A69A",
            decreasing_line_color="#EF5350"
        ),

        row=1,
        col=1
    )

    if show_ema20:

        fig.add_trace(

            go.Scatter(
                x=x,
                y=df["ema20"],
                name="EMA 20",
                line=dict(color="#3B82F6", width=1.5)
            ),

            row=1,
            col=1
        )

    if show_ema50:

        fig.add_trace(

            go.Scatter(
                x=x,
                y=df["ema50"],
                name="EMA 50",
                line=dict(color="#F59E0B", width=1.5)
            ),

            row=1,
            col=1
        )

    if show_swings:

        for swing_type, color, symbol in [
            ("HIGH", "#EF5350", "triangle-down"),
            ("LOW", "#26A69A", "triangle-up")
        ]:

            points = [
                swing for swing in swings
                if swing["type"] == swing_type
            ]

            fig.add_trace(

                go.Scatter(
                    x=[
                        point["timestamp"].strftime(
                            "%d %b %H:%M"
                        )
                        for point in points
                    ],
                    y=[
                        point["price"]
                        for point in points
                    ],
                    mode="markers",
                    name=f"Swing {swing_type}",
                    marker=dict(
                        color=color,
                        size=8,
                        symbol=symbol
                    )
                ),

                row=1,
                col=1
            )


    last_timestamp = x.iloc[-1]

    if show_fvg:

        active_gaps = [
            gap for gap in gaps
            if gap["status"] != "FAR_EDGE_REACHED"
        ]

        # Limit visible zones to avoid cluttering the chart.
        for gap in active_gaps[-6:]:

            color = (
                "#26A69A"
                if gap["type"] == "BULLISH"
                else "#EF5350"
            )

            fig.add_shape(
                type="rect",

                x0=gap["timestamp"].strftime(
                    "%d %b %H:%M"
                ),

                x1=last_timestamp,

                y0=gap["lower"],
                y1=gap["upper"],

                fillcolor=color,
                opacity=0.18,

                line=dict(
                    color=color,
                    width=1,
                    dash="dot"
                ),

                row=1,
                col=1
            )

    if show_structure:

        # Display recent structure events only.
        for event in structure_events[-8:]:

            color = (
                "#26A69A"
                if event["direction"] == "BULLISH"
                else "#EF5350"
            )

            fig.add_annotation(

                x=event["timestamp"].strftime(
                    "%d %b %H:%M"
                ),

                y=event["close"],

                text=event["event"],

                font=dict(
                    color=color,
                    size=10
                ),

                showarrow=True,
                arrowcolor=color,

                ay=(
                    -25
                    if event["direction"] == "BULLISH"
                    else 25
                ),

                row=1,
                col=1
            )

    if show_zones:

        for zone_type, color in [
            ("DEMAND", "#22C55E"),
            ("SUPPLY", "#EF4444")
        ]:

            active_zones = [
                zone for zone in zones
                if zone["type"] == zone_type
                and zone["status"] == "ACTIVE"
            ]

            # Show only the two newest active zones
            # of each type to keep the UI readable.
            for zone in active_zones[-2:]:

                fig.add_shape(
                    type="rect",

                    x0=zone["timestamp"].strftime(
                        "%d %b %H:%M"
                    ),

                    x1=last_timestamp,

                    y0=zone["lower"],
                    y1=zone["upper"],

                    fillcolor=color,
                    opacity=0.12,

                    line=dict(
                        color=color,
                        width=1
                    ),

                    row=1,
                    col=1
                )

    # RSI is displayed in its own lower panel.
    fig.add_trace(

        go.Scatter(
            x=x,
            y=df["rsi"],
            name="RSI",
            line=dict(color="#A78BFA", width=1.5)
        ),

        row=2,
        col=1
    )

    fig.add_hline(
        y=70,
        line_dash="dash",
        line_color="#EF5350",
        row=2,
        col=1
    )

    fig.add_hline(
        y=30,
        line_dash="dash",
        line_color="#26A69A",
        row=2,
        col=1
    )

    fig.update_yaxes(
        range=[0, 100],
        title_text="RSI",
        row=2,
        col=1
    )

    fig.update_xaxes(
        type="category",
        categoryorder="array",
        categoryarray=x.tolist(),
        rangeslider_visible=False,
        nticks=10
    )

    fig.update_layout(
        template="plotly_dark",
        height=650,
        paper_bgcolor="#0E1117",
        plot_bgcolor="#0E1117",
        margin=dict(l=15, r=15, t=40, b=20),

        legend=dict(
            orientation="h",
            y=1.06,
            x=0
        )
    )

    st.plotly_chart(
        fig,
        use_container_width=True
    )

    st.caption(
        "Swing markers are plotted at their original candle, "
        "but become known only after two later candles close."
    )

    st.divider()

    st.subheader("Technical Indicator Summary")

    rsi = metrics["rsi"]

    if rsi > 70:
        rsi_status = "Overbought region"
    elif rsi < 30:
        rsi_status = "Oversold region"
    else:
        rsi_status = "Intermediate region"

    table_data = [

        {
            "Indicator": "EMA Alignment",
            "Value": direction,
            "Interpretation": "Initial trend assessment"
        },

        {
            "Indicator": "RSI 14",
            "Value": f"{rsi:.2f}",
            "Interpretation": rsi_status
        },

        {
            "Indicator": "Confirmed Swings",
            "Value": str(len(swings)),
            "Interpretation": "Local market structure"
        }
    ]

    st.dataframe(
        table_data,
        hide_index=True,
        use_container_width=True
    )


    st.subheader("ICT & Market Structure Summary")

    latest_event = (
        structure_events[-1]
        if structure_events else None
    )

    latest_bullish_fvg = [
        gap for gap in gaps
        if gap["type"] == "BULLISH"
        and gap["status"] != "FAR_EDGE_REACHED"
    ]

    latest_bearish_fvg = [
        gap for gap in gaps
        if gap["type"] == "BEARISH"
        and gap["status"] != "FAR_EDGE_REACHED"
    ]

    ict_summary = [

        {
            "Indicator": "Latest Structure Event",
            "Value": (
                latest_event["event"]
                if latest_event else "None"
            ),
            "Interpretation": (
                latest_event["direction"]
                if latest_event else "Not determined"
            )
        },

        {
            "Indicator": "Active Bullish FVGs",
            "Value": str(len(latest_bullish_fvg)),
            "Interpretation": "Far boundary not reached"
        },

        {
            "Indicator": "Active Bearish FVGs",
            "Value": str(len(latest_bearish_fvg)),
            "Interpretation": "Far boundary not reached"
        },

        {
            "Indicator": "Active Demand Zones",
            "Value": str(sum(
                zone["type"] == "DEMAND"
                and zone["status"] == "ACTIVE"
                for zone in zones
            )),
            "Interpretation": "Candidate support areas"
        },

        {
            "Indicator": "Active Supply Zones",
            "Value": str(sum(
                zone["type"] == "SUPPLY"
                and zone["status"] == "ACTIVE"
                for zone in zones
            )),
            "Interpretation": "Candidate resistance areas"
        }
    ]

    st.dataframe(
        ict_summary,
        hide_index=True,
        use_container_width=True
    )

    with st.expander("Recent Market Structure Events"):

        st.dataframe(
            structure_events[-10:],
            hide_index=True,
            use_container_width=True
        )

    with st.expander("Active Fair Value Gaps"):

        st.dataframe(
            [
                gap for gap in gaps
                if gap["status"] != "FAR_EDGE_REACHED"
            ],
            hide_index=True,
            use_container_width=True
        )


    st.divider()

    st.subheader("AI Technical Intelligence")

    # Invalidate a stored analysis when the underlying
    # chart data changes.
    chart_snapshot = df.to_json(
        orient="records"
    )

    if (
        st.session_state.get("technical_ai_snapshot")
        != chart_snapshot
    ):

        st.session_state.pop(
            "technical_ai_result", None
        )

        st.session_state[
            "technical_ai_snapshot"
        ] = chart_snapshot

    if st.button(
        "Analyze Technical Chart with AI",
        type="primary"
    ):

        st.session_state.pop(
            "technical_ai_result", None
        )

        try:

            with st.spinner(
                "Retrieving ICT knowledge and analyzing..."
            ):

                result = analyze_chart_with_ai(
                    metrics,
                    structure_events,
                    gaps,
                    zones
                )

                st.session_state[
                    "technical_ai_result"
                ] = result

        except Exception as error:

            st.error(
                f"Technical AI analysis failed: {error}"
            )

    result = st.session_state.get(
        "technical_ai_result"
    )

    if result is not None:

        if result.direction == "BULLISH":

            st.success("BULLISH")

        elif result.direction == "BEARISH":

            st.error("BEARISH")

        else:

            st.warning("INDETERMINATE")

        st.dataframe(
            result.indicators,
            hide_index=True,
            use_container_width=True
        )

        st.markdown("**AI Summary**")

        st.write(result.summary)

        st.markdown("**Risk Flags**")

        for risk in result.risks:

            st.write(f"- {risk}")

        with st.expander("ICT Knowledge Sources"):

            for reference in result.references:

                st.write(reference)
