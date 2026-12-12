"""Ground-truth tests for Kuhn poker and the solver toolkit (issue #3).

Each test checks against something known independently of the code: a hand calculation, a
published result, or an invariant every correct implementation must satisfy.
"""

import numpy as np
import pytest

from pokermodel.games.kuhn import (
    BET,
    GAME_VALUE,
    PASS,
    Kuhn,
    infoset_index,
    kuhn_gto,
    kuhn_ranges,
)
from pokermodel.solver import (
    best_response,
    cfr_plus,
    expected_value,
    exploitability,
    seat_averaged_value,
)

GAME = Kuhn()
J, Q, K = 0, 1, 2


def always(action: int) -> np.ndarray:
    player = np.zeros((12, 2))
    player[:, action] = 1.0
    return player


def random_player(rng: np.random.Generator) -> np.ndarray:
    p = rng.random((12, 1))
    return np.hstack([1 - p, p])


@pytest.fixture(scope="module")
def cfr_result():
    return cfr_plus(GAME, iterations=3000)


# --- the game and exact EV -------------------------------------------------------------------


def test_twelve_infosets_with_readable_labels():
    assert GAME.num_infosets == 12
    assert GAME.infoset_labels[0] == "P1 | J | start"
    assert GAME.infoset_labels[11] == "P2 | K | after check"


def test_always_check_is_zero():
    # Every hand is check-check-showdown for 1 chip; P1 wins half the deals and loses half.
    assert expected_value(GAME, always(PASS), always(PASS)) == pytest.approx(0.0)


def test_always_bet_and_call():
    # Every hand is bet-call-showdown for 2 chips: again symmetric, EV 0.
    assert expected_value(GAME, always(BET), always(BET)) == pytest.approx(0.0)


def test_bet_into_a_folder_wins_one():
    # P1 always bets, P2 always folds: P1 wins the ante every hand.
    assert expected_value(GAME, always(BET), always(PASS)) == pytest.approx(1.0)


def test_hand_calculation_from_chat_is_minus_one_eighteenth():
    # The alpha=0 equilibrium worked out by hand in chat (P1 never bets, P2 bluffs J 1/3).
    gto = kuhn_gto(0.0)
    assert expected_value(GAME, gto, gto) == pytest.approx(-1 / 18, abs=1e-12)


@pytest.mark.parametrize("alpha", [0.0, 1 / 6, 1 / 3])
def test_whole_equilibrium_family_has_value_minus_one_eighteenth(alpha):
    gto = kuhn_gto(alpha)
    assert expected_value(GAME, gto, gto) == pytest.approx(GAME_VALUE, abs=1e-12)


def test_zero_sum_over_random_players():
    # Swapping seats and negating must agree: no chips appear or disappear.
    rng = np.random.default_rng(0)
    for _ in range(20):
        a, b = random_player(rng), random_player(rng)
        assert seat_averaged_value(GAME, a, b) == pytest.approx(-seat_averaged_value(GAME, b, a))


def test_validate_player_rejects_bad_tables():
    GAME.validate_player(kuhn_gto(0.1))
    with pytest.raises(ValueError):
        GAME.validate_player(np.full((12, 2), 0.7))
    with pytest.raises(ValueError):
        GAME.validate_player(np.full((11, 2), 0.5))


# --- best response and exploitability ---------------------------------------------------------


@pytest.mark.parametrize("alpha", [0.0, 1 / 6, 1 / 3])
def test_known_equilibria_are_unexploitable(alpha):
    assert exploitability(GAME, kuhn_gto(alpha)) == pytest.approx(0.0, abs=1e-12)


def test_best_response_to_a_k_only_bettor_folds_j_and_q():
    # P1 bets only with K, so a P2 facing a bet knows it is beaten with J or Q.
    opponent = kuhn_gto(0.0)
    opponent[infoset_index("", K)] = [0.0, 1.0]
    br = best_response(GAME, opponent)
    assert br[infoset_index("b", J), PASS] == 1.0
    assert br[infoset_index("b", Q), PASS] == 1.0
    # "P2 holds K, facing a bet" never happens here: only K bets, and P2 holds the only K.
    # An unreachable decision has no best action, so it is not checked.


def test_best_response_beats_random_strategies():
    rng = np.random.default_rng(1)
    opponent = random_player(rng)
    br_value = seat_averaged_value(GAME, best_response(GAME, opponent), opponent)
    for _ in range(1000):
        assert seat_averaged_value(GAME, random_player(rng), opponent) <= br_value + 1e-12


def test_bad_players_are_exploitable():
    assert exploitability(GAME, always(BET)) > 0.1
    assert exploitability(GAME, always(PASS)) > 0.1
    assert exploitability(GAME, GAME.uniform_player()) > 0.05


# --- CFR+ ------------------------------------------------------------------------------------


def test_cfr_reaches_near_zero_exploitability(cfr_result):
    GAME.validate_player(cfr_result.player)
    assert exploitability(GAME, cfr_result.player) < 0.001


def test_cfr_game_value_is_minus_one_eighteenth(cfr_result):
    p = cfr_result.player
    assert expected_value(GAME, p, p) == pytest.approx(GAME_VALUE, abs=0.001)


def test_cfr_lands_in_the_known_equilibrium_family(cfr_result):
    p = cfr_result.player
    alpha = p[infoset_index("", J), BET]
    assert -0.01 <= alpha <= 1 / 3 + 0.01
    assert p[infoset_index("", K), BET] == pytest.approx(3 * alpha, abs=0.03)
    assert p[infoset_index("", Q), BET] == pytest.approx(0.0, abs=0.02)
    # Player 2's equilibrium strategy is unique.
    assert p[infoset_index("p", J), BET] == pytest.approx(1 / 3, abs=0.02)
    assert p[infoset_index("p", K), BET] == pytest.approx(1.0, abs=0.02)
    assert p[infoset_index("b", Q), BET] == pytest.approx(1 / 3, abs=0.02)
    assert p[infoset_index("b", J), BET] == pytest.approx(0.0, abs=0.02)


def test_cfr_logs_falling_exploitability():
    result = cfr_plus(GAME, iterations=200, log_every=50)
    values = [v for _, v in result.history]
    assert [t for t, _ in result.history] == [50, 100, 150, 200]
    assert values[-1] < values[0]


# --- ranges ----------------------------------------------------------------------------------


def test_ranges_after_p2_bets_match_chat_example():
    # Chat example: P2 bets after a check with K always and J 1/3 -> range K 75%, J 25%.
    rows = {(s, a): r for s, a, r in kuhn_ranges(kuhn_gto(0.0))}
    rng = rows[("P2 | after check", "bet")]
    assert rng["K"] == pytest.approx(0.75)
    assert rng["J"] == pytest.approx(0.25)
    assert rng["Q"] == pytest.approx(0.0)
