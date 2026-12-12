"""Best response and exploitability.

A best response is the strategy that wins the most against one fixed, known opponent. At each of
its decision points it does not know the opponent's cards, so it weighs every possible situation
in that information set by how likely it is: chance probability times the opponent's probability
of having acted the way they did. That weight is the opponent's *range* at that point.
"""

from __future__ import annotations

from collections import defaultdict

import numpy as np

from pokermodel.games.base import CHANCE, Game, State
from pokermodel.solver.ev import seat_averaged_value


def _best_response_seat(game: Game, opponent: np.ndarray, seat: int) -> dict[int, int]:
    """Best action at every infoset of `seat`, against `opponent` playing the other seat."""
    # 1. Collect, for every responder infoset, its states and their weights
    #    (chance probability x opponent reach), and how deep the infoset is.
    members: dict[int, list[tuple[State, float]]] = defaultdict(list)
    depth: dict[int, int] = {}

    def collect(state: State, weight: float, d: int) -> None:
        if state.is_terminal():
            return
        player = state.current_player()
        if player == CHANCE:
            for o, p in state.chance_outcomes():
                collect(state.child(o), weight * p, d)
            return
        if player == seat:
            i = state.infoset()
            members[i].append((state, weight))
            depth[i] = d
            for a in state.legal_actions():
                collect(state.child(a), weight, d + 1)
        else:
            row = opponent[state.infoset()]
            for a in state.legal_actions():
                collect(state.child(a), weight * row[a], d + 1)

    collect(game.initial_state(), 1.0, 0)

    # 2. Decide the deepest infosets first, so that when a shallower infoset looks ahead,
    #    every later decision of the responder is already fixed.
    choice: dict[int, int] = {}

    def value(state: State) -> float:
        if state.is_terminal():
            return state.payoff() if seat == 0 else -state.payoff()
        player = state.current_player()
        if player == CHANCE:
            return sum(p * value(state.child(o)) for o, p in state.chance_outcomes())
        if player == seat:
            return value(state.child(choice[state.infoset()]))
        row = opponent[state.infoset()]
        return sum(row[a] * value(state.child(a)) for a in state.legal_actions() if row[a] > 0)

    for i in sorted(members, key=lambda k: -depth[k]):
        legal = [a for a in range(game.num_actions) if game.legal_mask[i, a]]
        totals = {a: sum(w * value(s.child(a)) for s, w in members[i] if w > 0) for a in legal}
        choice[i] = max(legal, key=lambda a: (totals[a], -a))  # ties go to the lower action
    return choice


def best_response(game: Game, opponent: np.ndarray) -> np.ndarray:
    """The player (both seats) that wins the most against `opponent`. Pure: one action per
    infoset."""
    player = game.uniform_player()
    for seat in (0, 1):
        for i, a in _best_response_seat(game, opponent, seat).items():
            player[i] = 0.0
            player[i, a] = 1.0
    return player


def exploitability(game: Game, player: np.ndarray) -> float:
    """Chips per hand a perfect opponent wins from `player`, seats alternating every hand.

    Equals 0 for an equilibrium (GTO) player and is positive for everything else. Note that
    papers differ: some report the sum over both seats (twice this number).
    """
    return seat_averaged_value(game, best_response(game, player), player)
