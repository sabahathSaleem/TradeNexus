
# AOC scenario lookup based on support and resistance states.
# Each key is a tuple, and each value contains the scenario
# number, scenario name and standardized market direction.

AOC_SCENARIOS = {
    ("Strong", "Strong"):
        (1, "Strong Neutral", "RANGE BOUND"),

    ("Strong", "Weak to Top"):
        (2, "Bullish", "BULLISH"),

    ("Strong", "Weak to Bottom"):
        (3, "Neutral Bearish", "SLIGHTLY BEARISH"),

    ("Weak to Top", "Strong"):
        (4, "Neutral Bullish", "SLIGHTLY BULLISH"),

    ("Weak to Bottom", "Strong"):
        (5, "Bearish", "BEARISH"),

    ("Weak to Top", "Weak to Top"):
        (6, "Bull Run", "BULLISH"),

    ("Weak to Bottom", "Weak to Bottom"):
        (7, "Bloodbath", "BEARISH"),

    ("Weak to Top", "Weak to Bottom"):
        (8, "Consolidation", "RANGE BOUND"),

    ("Weak to Bottom", "Weak to Top"):
        (9, "Scenario 9", "INDETERMINATE")
}


def detect_scenario(support_state, resistance_state):
    """
    Identify an AOC scenario using the supplied strength
    or weakness classifications.

    If either classification is unknown, return an
    indeterminate result rather than guessing.
    """

    scenario = AOC_SCENARIOS.get(
        (support_state, resistance_state)
    )

    if scenario is None:

        return {
            "scenario_number": None,
            "scenario_name": "Not determined",
            "direction": "INDETERMINATE"
        }

    number, name, direction = scenario

    return {
        "scenario_number": number,
        "scenario_name": name,
        "direction": direction
    }


if __name__ == "__main__":

    result = detect_scenario(
        "Weak to Top",
        "Weak to Top"
    )

    print(result)

