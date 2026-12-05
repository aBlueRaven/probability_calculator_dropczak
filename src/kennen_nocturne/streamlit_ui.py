"""Streamlit interface for the Kennen and Nocturne scenario."""

from src.kennen_nocturne import KennenNocturneScenario


def render() -> None:
    import streamlit as st

    st.header("kennen_nocturne")
    st.write(
        "Find the chance that chained Stacked Decks and Lightning Rushes let "
        "Kennen cast Nocturne."
    )

    cards_in_deck = int(
        st.number_input(
            "Cards in deck at start of example", min_value=3, value=30, step=1
        )
    )
    search_cards_in_hand = int(
        st.number_input(
            "Stacked Deck/Lightning Rush in hand",
            min_value=0,
            max_value=6,
            value=1,
            step=1,
        )
    )
    search_cards_left_in_deck = int(
        st.number_input(
            "Stacked Deck/Lightning Rush left in deck",
            min_value=0,
            max_value=6,
            value=5,
            step=1,
        )
    )
    runes_available = int(
        st.number_input("Runes available", min_value=0, value=2, step=1)
    )

    try:
        scenario = KennenNocturneScenario(
            cards_in_deck=cards_in_deck,
            search_cards_in_hand=search_cards_in_hand,
            search_cards_left_in_deck=search_cards_left_in_deck,
            runes_available=runes_available,
        )
    except (TypeError, ValueError) as error:
        st.error(str(error))
        return

    columns = st.columns(3)
    columns[0].metric("At least one Nocturne", f"{scenario.at_least(1):.2%}")
    columns[1].metric("Exactly two Nocturnes", f"{scenario.exactly(2):.2%}")
    columns[2].metric("All three Nocturnes", f"{scenario.exactly(3):.2%}")

    st.table(
        [
            {
                "Nocturnes cast": count,
                "Probability": f"{probability:.2%}",
            }
            for count, probability in scenario.distribution().items()
        ]
    )
    st.caption(
        "Each cast costs one rune. Every revealed Nocturne is cast, one revealed "
        "search card can continue the chain, and all other revealed cards become "
        "inaccessible."
    )
