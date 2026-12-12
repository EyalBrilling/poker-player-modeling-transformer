"""Tests for hand simulation, opponent stats, the table view, and the Kuhn Explorer (issue #3)."""

from pathlib import Path

import numpy as np
import pytest
from streamlit.testing.v1 import AppTest

from pokermodel.games.kuhn import Kuhn, example_players, kuhn_gto
from pokermodel.games.kuhn_stats import (
    OUTCOMES,
    STATS,
    chips_by_outcome,
    expected,
    observed,
)
from pokermodel.sim import hero_result, play_hand, play_session, play_session_records
from pokermodel.solver import best_response, cfr_plus, seat_averaged_value
from pokermodel.viz.kuhn_view import kuhn_table_view
from pokermodel.viz.table import render

GAME = Kuhn()
APPS = Path(__file__).resolve().parents[1] / "apps"
GTO = kuhn_gto(1 / 6)
MANIAC = example_players(GTO)["Bluffs too much (maniac)"]


def test_play_hand_is_reproducible_with_a_seed():
    a = play_hand(GAME, GTO, GTO, np.random.default_rng(7))
    b = play_hand(GAME, GTO, GTO, np.random.default_rng(7))
    assert a.chance == b.chance
    assert [s.action for s in a.steps] == [s.action for s in b.steps]
    assert a.payoff == b.payoff


def test_session_average_approaches_exact_ev():
    # Luck averages out: 40,000 hands land within ~4 standard errors of the exact value.
    br = best_response(GAME, MANIAC)
    results = play_session(GAME, br, MANIAC, 40_000, np.random.default_rng(3))
    exact = seat_averaged_value(GAME, br, MANIAC)
    stderr = results.std() / np.sqrt(len(results))
    assert abs(results.mean() - exact) < 4 * stderr


def test_cfr_records_snapshots_with_history():
    result = cfr_plus(GAME, iterations=60, log_every=20)
    assert [t for t, _ in result.snapshots] == [20, 40, 60]
    assert np.allclose(result.snapshots[-1][1], result.player)


# --- opponent stats ----------------------------------------------------------------------------


@pytest.fixture(scope="module")
def maniac_records():
    return play_session_records(GAME, GTO, MANIAC, 30_000, np.random.default_rng(11))


@pytest.mark.parametrize("stat", STATS, ids=lambda s: s.name)
def test_observed_stats_converge_to_expected(stat, maniac_records):
    events, opportunities = observed(stat, maniac_records)
    exact = expected(stat, GTO, MANIAC)
    p = events / opportunities
    stderr = np.sqrt(exact * (1 - exact) / opportunities)
    assert abs(p - exact) < 4 * stderr + 1e-9


def test_expected_stats_match_known_strategy_values():
    # "Calls a bet with Q" against GTO: P2 calls 1/3, P1 calls alpha + 1/3 = 1/2.
    calls_q = next(s for s in STATS if s.name == "Calls a bet with Q")
    value = expected(calls_q, GTO, GTO)
    assert 1 / 3 - 1e-9 <= value <= 1 / 2 + 1e-9
    # The maniac bluffs more, so a larger share of his bets are J.
    bluffs = next(s for s in STATS if s.name.startswith("Of his bets"))
    assert expected(bluffs, GTO, MANIAC) > expected(bluffs, GTO, GTO)


def test_chips_by_outcome_add_up_to_the_total(maniac_records):
    split = chips_by_outcome(maniac_records)
    assert set(split) == set(OUTCOMES)
    total = sum(hero_result(r, s) for r, s in maniac_records)
    assert sum(split.values()) == pytest.approx(total)
    assert split["Won at showdown"] > 0 and split["You folded"] < 0


# --- table view --------------------------------------------------------------------------------


def test_table_view_shows_cards_actions_and_result():
    record = play_hand(GAME, GTO, MANIAC, np.random.default_rng(5))
    view = kuhn_table_view(record, hero_seat=0, opponent_note="maniac")
    html = render(view)
    assert view.top.name == "Him (P2)" and view.bottom.name == "You (P1)"
    assert view.pot >= 2
    assert len(view.actions) == len(record.steps)
    assert view.result in html and "maniac" in html


# --- the app -----------------------------------------------------------------------------------


@pytest.mark.parametrize("style", ["GTO", "Bluffs too much (maniac)", "Folds too much (nit)"])
@pytest.mark.parametrize("hands", ["Play 100 hands", "Play 1,000 hands"])
def test_main_page_plays_and_shows_results(style, hands):
    at = AppTest.from_file(str(APPS / "kuhn_explorer.py"), default_timeout=120)
    at.run()
    assert not at.exception
    at.sidebar.selectbox[0].set_value(style).run()
    next(b for b in at.button if b.label == hands).click().run()
    assert not at.exception
    assert len(at.metric) == 2
    next(b for b in at.button if b.label.startswith("Next")).click().run()
    assert not at.exception


@pytest.mark.parametrize("preset", ["GTO", "Bluffs too much (maniac)"])
def test_advanced_page_runs_without_errors(preset):
    at = AppTest.from_file(str(APPS / "pages" / "1_Advanced.py"), default_timeout=60)
    at.run()
    assert not at.exception
    at.sidebar.selectbox(key="preset").set_value(preset).run()
    assert not at.exception
    assert len(at.tabs) == 4
    next(b for b in at.button if b.label.startswith("Play")).click().run()
    assert not at.exception
