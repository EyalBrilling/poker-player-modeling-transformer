"""Kuhn poker.

Rules: three cards J < Q < K; each player antes 1 and gets one card; the third card is unseen.
Player 1 (seat 0) checks or bets 1. After a check, player 2 checks (showdown for 1) or bets 1,
and then player 1 folds or calls. After a bet, player 2 folds or calls (showdown for 2).

Actions are encoded as 0 = "pass" (check or fold) and 1 = "bet" (bet or call). The public history
is a string of 'p' and 'b'.

The 12 information sets, in row order:
    rows 0-2   P1 | J/Q/K | start         check or bet
    rows 3-5   P1 | J/Q/K | check, bet    fold or call
    rows 6-8   P2 | J/Q/K | facing bet    fold or call
    rows 9-11  P2 | J/Q/K | after check   check or bet
"""

from __future__ import annotations

from collections.abc import Sequence
from dataclasses import dataclass
from itertools import permutations

import numpy as np

from pokermodel.games.base import CHANCE, Game, State

CARDS = ("J", "Q", "K")
PASS, BET = 0, 1

# (seat, history, description) for each situation; each has one infoset per card.
SITUATIONS = (
    (0, "", "start"),
    (0, "pb", "check, bet"),
    (1, "b", "facing bet"),
    (1, "p", "after check"),
)
_FACING_BET = {"pb", "b"}
_TERMINAL = {"pp", "bp", "bb", "pbp", "pbb"}
DEALS = tuple(permutations(range(3), 2))  # 6 ordered (P1 card, P2 card) pairs
_INFOSET_INDEX = {
    (history, card): s * 3 + card
    for s, (_, history, _) in enumerate(SITUATIONS)
    for card in range(3)
}


def infoset_index(history: str, card: int) -> int:
    """Row of the infoset where the player to act holds `card` after `history`."""
    return _INFOSET_INDEX[(history, card)]


@dataclass(frozen=True)
class KuhnState(State):
    cards: tuple[int, int] | None = None  # (P1 card, P2 card); None before the deal
    history: str = ""

    def is_terminal(self) -> bool:
        return self.history in _TERMINAL

    def current_player(self) -> int:
        if self.cards is None:
            return CHANCE
        return len(self.history) % 2

    def chance_outcomes(self) -> Sequence[tuple[int, float]]:
        return [(i, 1 / len(DEALS)) for i in range(len(DEALS))]

    def legal_actions(self) -> Sequence[int]:
        return (PASS, BET)

    def child(self, action: int) -> KuhnState:
        if self.cards is None:
            return KuhnState(DEALS[action], "")
        return KuhnState(self.cards, self.history + ("p" if action == PASS else "b"))

    def payoff(self) -> float:
        h = self.history
        if h == "bp":  # P2 folded to a bet
            return 1.0
        if h == "pbp":  # P1 folded to a bet
            return -1.0
        stake = 1.0 if h == "pp" else 2.0
        return stake if self.cards[0] > self.cards[1] else -stake

    def infoset(self) -> int:
        seat = self.current_player()
        return infoset_index(self.history, self.cards[seat])


class Kuhn(Game):
    num_actions = 2

    def __init__(self) -> None:
        self.infoset_labels = [
            f"P{seat + 1} | {CARDS[card]} | {desc}"
            for seat, _, desc in SITUATIONS
            for card in range(3)
        ]
        self.infoset_seat = np.array([seat for seat, _, _ in SITUATIONS for _ in range(3)])
        self.legal_mask = np.ones((12, 2), dtype=bool)

    def initial_state(self) -> KuhnState:
        return KuhnState()

    def action_name(self, infoset: int, action: int) -> str:
        history = SITUATIONS[infoset // 3][1]
        if history in _FACING_BET:
            return ("fold", "call")[action]
        return ("check", "bet")[action]


def kuhn_gto(alpha: float = 0.0) -> np.ndarray:
    """The known family of Kuhn equilibria, parameterized by alpha in [0, 1/3].

    Player 1 bets J with probability alpha and K with 3*alpha, and calls a bet with Q with
    probability alpha + 1/3. Player 2's equilibrium strategy is unique: call a bet with Q 1/3 of
    the time, and after a check bet K always and bluff J 1/3 of the time.
    Every member gives player 1 the game value of -1/18 per hand.
    """
    if not 0.0 <= alpha <= 1 / 3:
        raise ValueError("alpha must be in [0, 1/3]")
    bet = np.zeros(12)  # probability of action 1 (bet / call) per infoset
    j, q, k = 0, 1, 2
    bet[infoset_index("", j)] = alpha
    bet[infoset_index("", q)] = 0.0
    bet[infoset_index("", k)] = 3 * alpha
    bet[infoset_index("pb", j)] = 0.0
    bet[infoset_index("pb", q)] = alpha + 1 / 3
    bet[infoset_index("pb", k)] = 1.0
    bet[infoset_index("b", j)] = 0.0
    bet[infoset_index("b", q)] = 1 / 3
    bet[infoset_index("b", k)] = 1.0
    bet[infoset_index("p", j)] = 1 / 3
    bet[infoset_index("p", q)] = 0.0
    bet[infoset_index("p", k)] = 1.0
    return np.stack([1.0 - bet, bet], axis=1)


GAME_VALUE = -1 / 18  # player 1's expected result per hand when both play an equilibrium


def kuhn_ranges(player: np.ndarray) -> list[tuple[str, str, dict[str, float]]]:
    """The player read by action instead of by card: for each situation and action, which cards
    take that action, as probabilities.

    Seen by a neutral observer: each card starts equally likely (the observer's own card is not
    removed), and each card is weighted by how likely this player was to reach the situation
    with it, times how likely they are to take the action. That is Bayes' rule.

    Returns (situation label, action name, {card: probability}) rows. Actions that this player
    never takes in a situation are left out.
    """
    game = Kuhn()
    rows = []
    for seat, history, desc in SITUATIONS:
        # Probability that this player's own earlier actions lead to `history`, per card.
        reach = np.ones(3)
        if history == "pb":  # P1 must have checked at the start
            reach = np.array([player[infoset_index("", c), PASS] for c in range(3)])
        for action in (PASS, BET):
            weights = np.array(
                [reach[c] * player[infoset_index(history, c), action] for c in range(3)]
            )
            if weights.sum() <= 1e-12:
                continue
            probs = weights / weights.sum()
            name = game.action_name(infoset_index(history, 0), action)
            rows.append(
                (f"P{seat + 1} | {desc}", name, {CARDS[c]: float(probs[c]) for c in range(3)})
            )
    return rows


def format_ranges(player: np.ndarray) -> str:
    """kuhn_ranges as text, e.g. 'P1 | start   bet   K 75%  J 25%'."""
    lines = []
    for situation, action, probs in kuhn_ranges(player):
        cards = "  ".join(
            f"{card} {p:4.0%}"
            for card, p in sorted(probs.items(), key=lambda kv: -kv[1])
            if p > 0.005
        )
        lines.append(f"{situation:<17} {action:<6} {cards}")
    return "\n".join(lines)


def with_bet_prob(player: np.ndarray, history: str, card: int, prob: float) -> np.ndarray:
    """A copy of `player` with the bet/call probability at one infoset set to `prob`."""
    p = player.copy()
    p[infoset_index(history, card)] = [1.0 - prob, prob]
    return p


def example_players(gto: np.ndarray) -> dict[str, np.ndarray]:
    """Hand-made illustration players: GTO with one tendency pushed too far. Not the synthetic
    population used for training (that is issue #4)."""
    j, q, k = 0, 1, 2
    station = with_bet_prob(with_bet_prob(gto, "pb", q, 1.0), "b", q, 1.0)
    station = with_bet_prob(station, "b", j, 0.5)
    maniac = with_bet_prob(with_bet_prob(gto, "", j, 0.8), "p", j, 0.8)
    slowplayer = with_bet_prob(with_bet_prob(gto, "", k, 0.0), "p", k, 0.3)
    nit = with_bet_prob(with_bet_prob(gto, "pb", q, 0.0), "b", q, 0.0)
    return {
        "Calls too much (station)": station,
        "Bluffs too much (maniac)": maniac,
        "Traps with K (slowplayer)": slowplayer,
        "Folds too much (nit)": nit,
    }
