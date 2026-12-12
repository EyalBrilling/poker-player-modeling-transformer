"""Exact expected value: a full walk of the game tree, no simulation."""

from __future__ import annotations

import numpy as np

from pokermodel.games.base import CHANCE, Game, State


def expected_value(game: Game, p1: np.ndarray, p2: np.ndarray) -> float:
    """Chips per hand won by `p1` sitting in seat 0 against `p2` in seat 1 (seat 1 wins the
    negative). Every deal and every action path is weighted by its exact probability."""

    def walk(state: State) -> float:
        if state.is_terminal():
            return state.payoff()
        player = state.current_player()
        if player == CHANCE:
            return sum(p * walk(state.child(o)) for o, p in state.chance_outcomes())
        row = (p1 if player == 0 else p2)[state.infoset()]
        return sum(row[a] * walk(state.child(a)) for a in state.legal_actions() if row[a] > 0)

    return walk(game.initial_state())


def seat_averaged_value(game: Game, a: np.ndarray, b: np.ndarray) -> float:
    """Chips per hand won by player `a` against player `b` when they swap seats every hand."""
    return 0.5 * (expected_value(game, a, b) - expected_value(game, b, a))
