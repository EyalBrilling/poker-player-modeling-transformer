"""Tests for hand simulation, CFR+ snapshots, and the Kuhn Explorer app (issue #3)."""

from pathlib import Path

import numpy as np
import pytest
from streamlit.testing.v1 import AppTest

from pokermodel.games.kuhn import Kuhn, example_players, kuhn_gto
from pokermodel.sim import play_hand, play_session
from pokermodel.solver import best_response, cfr_plus, seat_averaged_value

GAME = Kuhn()
APP = Path(__file__).resolve().parents[1] / "apps" / "kuhn_explorer.py"


def test_play_hand_is_reproducible_with_a_seed():
    gto = kuhn_gto(0.2)
    a = play_hand(GAME, gto, gto, np.random.default_rng(7))
    b = play_hand(GAME, gto, gto, np.random.default_rng(7))
    assert a.chance == b.chance
    assert [s.action for s in a.steps] == [s.action for s in b.steps]
    assert a.payoff == b.payoff


def test_session_average_approaches_exact_ev():
    # Luck averages out: 40,000 hands land within ~4 standard errors of the exact value.
    gto = kuhn_gto(0.2)
    maniac = example_players(gto)["Bluffs too much (maniac)"]
    br = best_response(GAME, maniac)
    results = play_session(GAME, br, maniac, 40_000, np.random.default_rng(3))
    exact = seat_averaged_value(GAME, br, maniac)
    stderr = results.std() / np.sqrt(len(results))
    assert abs(results.mean() - exact) < 4 * stderr


def test_cfr_records_snapshots_with_history():
    result = cfr_plus(GAME, iterations=60, log_every=20)
    assert [t for t, _ in result.snapshots] == [20, 40, 60]
    assert np.allclose(result.snapshots[-1][1], result.player)


@pytest.mark.parametrize("preset", ["GTO", "Bluffs too much (maniac)", "Calls too much (station)"])
def test_explorer_runs_every_tab_without_errors(preset):
    at = AppTest.from_file(str(APP), default_timeout=60)
    at.run()
    assert not at.exception
    at.sidebar.selectbox(key="preset").set_value(preset).run()
    assert not at.exception
    assert len(at.tabs) == 4
    # Play many hands and step through one hand.
    for button in at.button:
        if button.label.startswith("Play"):
            button.click().run()
            break
    assert not at.exception
    for button in at.button:
        if button.label == "Next action":
            button.click().run()
            break
    assert not at.exception
