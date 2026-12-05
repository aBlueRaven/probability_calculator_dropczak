"""Streamlit interface for the Nasus scenario."""

from src.nasus import NasusCalculator


def render() -> None:
    import streamlit as st

    st.header("Nasus scenario")
    st.write(
        "Play a two-drop on turn 1, then ret + ret, fyc + ret, lfs + ret, "
        "or fyc + lfs on turn 2. Also measure Empyrean availability by turn 3."
    )
    parameters = {}
    for name, label, default, minimum in (
        ("deck_size", "Deck size", 39, 1),
        ("opening_hand_size", "Opening hand size", 4, 0),
        ("two_drops", "Total two-drops (including crab)", 9, 0),
        ("crab_copies", "Copies of crab", 3, 0),
        ("fyc_copies", "Copies of fyc", 3, 0),
        ("lfs_copies", "Copies of lfs", 3, 0),
        ("ret_copies", "Copies of ret", 3, 0),
        ("empyrean_copies", "Copies of Empyrean", 3, 0),
    ):
        parameters[name] = int(
            st.number_input(label, min_value=minimum, value=default, step=1)
        )
    parameters["cards_mulliganed"] = int(
        st.number_input("Cards mulliganed", min_value=0, max_value=2, value=2, step=1)
    )
    st.caption(
        "One normal draw per turn. Mulligans are extra available opening cards, "
        "not an explicit keep/replace policy. Prefer crab on turn 1 and fyc/lfs "
        "before ret. A ret draw can find a second ret, but cannot enable fyc/lfs. "
        "Only the first ret draws on crab; a second ret does not draw. "
        "All applicable ramp draws count toward finding Empyrean."
    )
    try:
        calculator = NasusCalculator(**parameters)
    except (TypeError, ValueError) as error:
        st.error(str(error))
        return

    @st.cache_data
    def calculate(calculator: NasusCalculator):
        return calculator.probabilities()

    result = calculate(calculator)
    st.metric("Turn-1 two-drop", f"{result.two_drop_probability:.2%}")
    st.metric("Two-drop + two legal turn-2 ramps", f"{result.ramp_probability:.2%}")
    st.metric(
        "Full curve with Empyrean by turn 3",
        f"{result.ramp_and_empyrean_probability:.2%}",
    )
    conditional = result.empyrean_given_ramp_probability
    st.metric(
        "Empyrean by turn 3, conditional on ramp success",
        "N/A" if conditional is None else f"{conditional:.2%}",
    )
