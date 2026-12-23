
from datetime import date, timedelta


def generate_mock_option_chain():
    """
    Generate a sample NIFTY option chain for development.

    The response follows the relevant fields of the Upstox
    option chain API, so our analyzer can later process real
    market data without changing its basic logic.
    """

    spot_price = 24850
    strike_interval = 50

    # This is a sample expiry, not an actual listed contract expiry.
    expiry = (date.today() + timedelta(days=7)).isoformat()

    option_chain = []

    # Generate 10 strikes below ATM and 10 above ATM.
    # Including ATM, we will have 21 strike prices.
    for i in range(-10, 11):

        strike = spot_price + i * strike_interval

        # Simulate higher Call OI above spot
        # and higher Put OI below spot.
        call_oi = max(10000, 100000 - abs(i - 3) * 6000)
        put_oi = max(10000, 120000 - abs(i + 3) * 7000)

        # Sample previous OI values help us test changes in OI.
        call_prev_oi = call_oi - (i + 5) * 500
        put_prev_oi = put_oi + (i - 5) * 400

        # Simplified premiums for testing the dashboard.
        # These are NOT calculated using an option pricing model.
        time_value = max(5, 130 - abs(i) * 10)

        call_ltp = max(spot_price - strike, 0) + time_value
        put_ltp = max(strike - spot_price, 0) + time_value

        row = {
            "strike_price": strike,
            "underlying_spot_price": spot_price,
            "expiry": expiry,

            "call_options": {
                "market_data": {
                    "ltp": call_ltp,
                    "oi": call_oi,
                    "prev_oi": call_prev_oi,
                    "volume": 18000 + abs(i) * 1000
                }
            },

            "put_options": {
                "market_data": {
                    "ltp": put_ltp,
                    "oi": put_oi,
                    "prev_oi": put_prev_oi,
                    "volume": 20000 + abs(i) * 1200
                }
            }
        }

        option_chain.append(row)

    return option_chain


# Run this block only when testing this file directly.
if __name__ == "__main__":

    data = generate_mock_option_chain()

    print("Total strikes:", len(data))
    print("First strike:", data[0])
    print("ATM strike:", data[10])
