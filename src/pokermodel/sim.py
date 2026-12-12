"""Playing actual hands: sample cards and actions from two players' strategies.

Exact EV (`solver.ev`) averages over everything that *could* happen. This module plays out what
*does* happen in one hand, step by step, so results can be watched and later fed to models.
"""

from __future__ import annotations

from dataclasses import dataclass, field

import numpy as np

from pokermodel.games.base import CHANCE, Game, State


@dataclass
class Step:
    """One decision in a hand."""

    seat: int
    infoset: int
    probs: np.ndarray  # the acting player's probabilities at this decision
    action: int


@dataclass
class HandRecord:
    chance: list[int] = field(default_factory=list)  # chance outcomes, in order (Kuhn: the deal)
    steps: list[Step] = field(default_factory=list)
    payoff: float = 0.0  # chips won by seat 0
    terminal: State | None = None


def play_hand(game: Game, p1: np.ndarray, p2: np.ndarray, rng: np.random.Generator) -> HandRecord:
    """Play one hand: `p1` in seat 0, `p2` in seat 1."""
    record = HandRecord()
    state = game.initial_state()
    while not state.is_terminal():
        player = state.current_player()
        if player == CHANCE:
            outcomes, probs = zip(*state.chance_outcomes(), strict=True)
            outcome = outcomes[rng.choice(len(outcomes), p=np.array(probs))]
            record.chance.append(outcome)
            state = state.child(outcome)
            continue
        i = state.infoset()
        row = (p1 if player == 0 else p2)[i]
        action = int(rng.choice(game.num_actions, p=row))
        record.steps.append(Step(seat=player, infoset=i, probs=row.copy(), action=action))
        state = state.child(action)
    record.payoff = state.payoff()
    record.terminal = state
    return record


def play_session_records(
    game: Game, hero: np.ndarray, opponent: np.ndarray, hands: int, rng: np.random.Generator
) -> list[tuple[HandRecord, int]]:
    """Like play_session, but keeps every hand: (record, hero's seat). Seats alternate; the hero
    is in seat 0 on even hands."""
    out = []
    for h in range(hands):
        if h % 2 == 0:
            out.append((play_hand(game, hero, opponent, rng), 0))
        else:
            out.append((play_hand(game, opponent, hero, rng), 1))
    return out


def hero_result(record: HandRecord, hero_seat: int) -> float:
    """Chips the hero won in this hand."""
    return record.payoff if hero_seat == 0 else -record.payoff


def play_session(
    game: Game, a: np.ndarray, b: np.ndarray, hands: int, rng: np.random.Generator
) -> np.ndarray:
    """Play `hands` hands of player `a` against player `b`, swapping seats every hand
    (a is in seat 0 on even hands). Returns a's result for each hand."""
    results = np.empty(hands)
    for h in range(hands):
        if h % 2 == 0:
            results[h] = play_hand(game, a, b, rng).payoff
        else:
            results[h] = -play_hand(game, b, a, rng).payoff
    return results
