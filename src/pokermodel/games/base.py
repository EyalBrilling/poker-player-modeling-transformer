"""A minimal interface for two-player, zero-sum games with chance.

The solvers in `pokermodel.solver` only talk to this interface, so any game that implements it
(Kuhn now, Leduc later) gets exact EV, CFR+, best response and exploitability for free.

Vocabulary:
- Seat 0 is "player 1" (acts first), seat 1 is "player 2".
- An information set ("infoset") is everything a player knows when acting: their own cards plus
  the public action history. Each infoset has a row index in [0, game.num_infosets).
- A *player* is a table of shape [num_infosets, num_actions]: for every infoset of *both* seats,
  the probability of each action. The same player can therefore sit in either seat.
"""

from __future__ import annotations

from abc import ABC, abstractmethod
from collections.abc import Sequence

import numpy as np

CHANCE = -1


class State(ABC):
    """One node of the game tree."""

    @abstractmethod
    def is_terminal(self) -> bool: ...

    @abstractmethod
    def current_player(self) -> int:
        """0 or 1 for a decision node, CHANCE for a chance node."""

    @abstractmethod
    def chance_outcomes(self) -> Sequence[tuple[int, float]]:
        """(outcome, probability) pairs. Only valid at chance nodes."""

    @abstractmethod
    def legal_actions(self) -> Sequence[int]:
        """Only valid at decision nodes."""

    @abstractmethod
    def child(self, action: int) -> State:
        """The state after taking `action` (or chance outcome)."""

    @abstractmethod
    def payoff(self) -> float:
        """Chips won by seat 0 (seat 1 wins the negative). Only valid at terminal nodes."""

    @abstractmethod
    def infoset(self) -> int:
        """Row index of the acting player's information set. Only valid at decision nodes."""


class Game(ABC):
    """A two-player zero-sum game, described by its infosets and its root state."""

    num_actions: int
    infoset_labels: list[str]
    infoset_seat: np.ndarray  # [num_infosets] seat (0 or 1) that acts at each infoset
    legal_mask: np.ndarray  # [num_infosets, num_actions] True where the action is legal

    @property
    def num_infosets(self) -> int:
        return len(self.infoset_labels)

    @abstractmethod
    def initial_state(self) -> State: ...

    @abstractmethod
    def action_name(self, infoset: int, action: int) -> str: ...

    def uniform_player(self) -> np.ndarray:
        """Every legal action equally likely at every infoset."""
        mask = self.legal_mask.astype(float)
        return mask / mask.sum(axis=1, keepdims=True)

    def validate_player(self, player: np.ndarray, atol: float = 1e-9) -> None:
        """Raise ValueError unless `player` is a valid probability table for this game."""
        expected = (self.num_infosets, self.num_actions)
        if player.shape != expected:
            raise ValueError(f"player has shape {player.shape}, expected {expected}")
        if (player < -atol).any():
            raise ValueError("player has negative probabilities")
        if (player[~self.legal_mask] > atol).any():
            raise ValueError("player puts probability on illegal actions")
        sums = player.sum(axis=1)
        if not np.allclose(sums, 1.0, atol=1e-6):
            bad = int(np.argmax(np.abs(sums - 1.0)))
            raise ValueError(f"row {self.infoset_labels[bad]!r} sums to {sums[bad]}, not 1")

    def format_player(self, player: np.ndarray, digits: int = 3) -> str:
        """A readable table: one line per infoset, with action probabilities."""
        width = max(len(label) for label in self.infoset_labels)
        lines = []
        for i, label in enumerate(self.infoset_labels):
            parts = [
                f"{self.action_name(i, a)} {player[i, a]:.{digits}f}"
                for a in range(self.num_actions)
                if self.legal_mask[i, a]
            ]
            lines.append(f"{label:<{width}}  " + "   ".join(parts))
        return "\n".join(lines)
