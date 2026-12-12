"""CFR+: finds an equilibrium (GTO) player by self-play.

Each iteration, at every decision point, the solver asks: "how much better would each action
have done than what I actually played?" That difference is the regret. It then plays each action
in proportion to its positive accumulated regret (regret matching). The "+" variant floors
accumulated regrets at zero after each iteration, alternates which seat is updated, and weights
later iterations more when averaging. The *average* strategy over all iterations converges to
an equilibrium; the current one does not have to.
"""

from __future__ import annotations

from dataclasses import dataclass, field

import numpy as np

from pokermodel.games.base import CHANCE, Game, State
from pokermodel.solver.best_response import exploitability


@dataclass
class CFRResult:
    player: np.ndarray  # the average strategy: the solver's answer
    iterations: int
    history: list[tuple[int, float]] = field(default_factory=list)  # (iteration, exploitability)
    # (iteration, average strategy at that iteration), recorded with `log_every` to watch learning
    snapshots: list[tuple[int, np.ndarray]] = field(default_factory=list)


def _regret_matching(regrets: np.ndarray, legal: np.ndarray) -> np.ndarray:
    positive = np.where(legal, np.maximum(regrets, 0.0), 0.0)
    total = positive.sum()
    if total > 0:
        return positive / total
    return legal / legal.sum()


class _Pass:
    """One tree walk that updates one seat (the traverser) against the current strategy."""

    def __init__(
        self,
        game: Game,
        traverser: int,
        sigma: np.ndarray,
        strategy_sum: np.ndarray,
        weight: float,
    ) -> None:
        self.game = game
        self.traverser = traverser
        self.sigma = sigma
        self.strategy_sum = strategy_sum
        self.weight = weight  # CFR+ linear averaging: iteration t counts t times
        self.delta = np.zeros_like(sigma)  # this pass's regret changes

    def traverse(self, state: State, own: float, other: float) -> float:
        """Value for the traverser. `own` = traverser's reach probability, `other` = everyone
        else's (opponent and chance)."""
        if state.is_terminal():
            return state.payoff() if self.traverser == 0 else -state.payoff()
        player = state.current_player()
        if player == CHANCE:
            return sum(
                p * self.traverse(state.child(o), own, other * p)
                for o, p in state.chance_outcomes()
            )
        i = state.infoset()
        row = self.sigma[i]
        actions = state.legal_actions()
        if player == self.traverser:
            values = np.zeros(self.game.num_actions)
            for a in actions:
                values[a] = self.traverse(state.child(a), own * row[a], other)
            node = float(row @ values)
            for a in actions:
                self.delta[i, a] += other * (values[a] - node)
            self.strategy_sum[i] += self.weight * own * row
            return node
        return sum(
            row[a] * self.traverse(state.child(a), own, other * row[a])
            for a in actions
            if row[a] > 0
        )


def cfr_plus(game: Game, iterations: int, log_every: int | None = None) -> CFRResult:
    """Run CFR+ for `iterations` iterations. With `log_every`, record the average strategy and
    its exploitability every `log_every` iterations (and at the last one)."""
    regrets = np.zeros((game.num_infosets, game.num_actions))
    strategy_sum = np.zeros_like(regrets)
    legal = game.legal_mask.astype(float)
    result_history: list[tuple[int, float]] = []
    snapshots: list[tuple[int, np.ndarray]] = []

    def current_strategy() -> np.ndarray:
        return np.stack([_regret_matching(regrets[i], legal[i]) for i in range(game.num_infosets)])

    def average() -> np.ndarray:
        totals = strategy_sum.sum(axis=1, keepdims=True)
        uniform = legal / legal.sum(axis=1, keepdims=True)
        return np.where(totals > 0, strategy_sum / np.where(totals > 0, totals, 1.0), uniform)

    for t in range(1, iterations + 1):
        for traverser in (0, 1):
            pass_ = _Pass(game, traverser, current_strategy(), strategy_sum, weight=t)
            pass_.traverse(game.initial_state(), 1.0, 1.0)
            regrets[:] = np.maximum(regrets + pass_.delta, 0.0)  # the "+": floor at zero

        if log_every and (t % log_every == 0 or t == iterations):
            avg = average()
            result_history.append((t, exploitability(game, avg)))
            snapshots.append((t, avg))

    return CFRResult(
        player=average(), iterations=iterations, history=result_history, snapshots=snapshots
    )
