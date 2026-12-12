"""Opponent statistics for Kuhn, like a poker HUD.

Each stat counts how often something happened out of the times it could have happened (its
*opportunities*). It is computed two ways:
- `observed`: counted in hands that were actually played (noisy, depends on luck);
- `expected`: the exact long-run frequency, from a full tree walk (what `observed` converges to).
Comparing the two shows how far a few hands can be from the truth.

Note: these stats see the opponent's card in every hand (a god's-eye view). At a real table you
see it only at showdown; that limitation is what the models in M1 have to deal with.
"""

from __future__ import annotations

from collections.abc import Callable
from dataclasses import dataclass

import numpy as np

from pokermodel.games.kuhn import BET, DEALS, PASS, KuhnState
from pokermodel.sim import HandRecord, hero_result

J, Q, K = 0, 1, 2
_NOT_FACING_BET = ("", "p")
_FACING_BET = ("b", "pb")

# A predicate sees one opponent decision: (history before it, opponent's card, action taken).
Predicate = Callable[[str, int, int], bool]


@dataclass(frozen=True)
class Stat:
    name: str
    opportunity: Predicate
    event: Predicate


STATS = (
    Stat(
        "Bets when he can (first in, or after a check)",
        lambda h, c, a: h in _NOT_FACING_BET,
        lambda h, c, a: a == BET,
    ),
    Stat(
        "Of his bets, how many are bluffs (J)",
        lambda h, c, a: h in _NOT_FACING_BET and a == BET,
        lambda h, c, a: c == J,
    ),
    Stat(
        "Bets with K when he can",
        lambda h, c, a: h in _NOT_FACING_BET and c == K,
        lambda h, c, a: a == BET,
    ),
    Stat(
        "Calls when facing a bet",
        lambda h, c, a: h in _FACING_BET,
        lambda h, c, a: a == BET,
    ),
    Stat(
        "Calls a bet with Q",
        lambda h, c, a: h in _FACING_BET and c == Q,
        lambda h, c, a: a == BET,
    ),
)


def _opponent_decisions(record: HandRecord, opp_seat: int):
    """(history, card, action) for each decision the opponent made in this hand."""
    cards = DEALS[record.chance[0]]
    history = ""
    for step in record.steps:
        if step.seat == opp_seat:
            yield history, cards[opp_seat], step.action
        history += "p" if step.action == PASS else "b"


def observed(stat: Stat, records: list[tuple[HandRecord, int]]) -> tuple[int, int]:
    """(events, opportunities) counted in played hands. `records` hold (hand, hero seat)."""
    events = opportunities = 0
    for record, hero_seat in records:
        for h, c, a in _opponent_decisions(record, 1 - hero_seat):
            if stat.opportunity(h, c, a):
                opportunities += 1
                events += stat.event(h, c, a)
    return events, opportunities


def expected(stat: Stat, hero: np.ndarray, opponent: np.ndarray) -> float | None:
    """Exact long-run frequency of `stat` for `opponent` playing `hero`, seats alternating.
    None if the stat never has an opportunity."""
    totals = np.zeros(2)  # [event weight, opportunity weight]

    def walk(state: KuhnState, reach: float, opp_seat: int) -> None:
        if state.is_terminal() or reach == 0.0:
            return
        seat = state.current_player()
        row = (opponent if seat == opp_seat else hero)[state.infoset()]
        for a in (PASS, BET):
            w = reach * row[a]
            if seat == opp_seat and stat.opportunity(state.history, state.cards[seat], a):
                totals[1] += w
                totals[0] += w * stat.event(state.history, state.cards[seat], a)
            walk(state.child(a), w, opp_seat)

    for opp_seat in (0, 1):
        for deal in DEALS:
            walk(KuhnState(deal, ""), 0.5 / len(DEALS), opp_seat)
    return None if totals[1] == 0 else float(totals[0] / totals[1])


# --- where the chips came from -----------------------------------------------------------------

OUTCOMES = ("Won at showdown", "He folded", "Lost at showdown", "You folded")


def outcome(record: HandRecord, hero_seat: int) -> str:
    """How the hand ended, from the hero's side."""
    h = record.terminal.history
    if h in ("bp", "pbp"):  # someone folded: the player who acted last
        folder = 1 if h == "bp" else 0
        return "You folded" if folder == hero_seat else "He folded"
    return "Won at showdown" if hero_result(record, hero_seat) > 0 else "Lost at showdown"


def chips_by_outcome(records: list[tuple[HandRecord, int]]) -> dict[str, float]:
    """Total chips the hero won or lost, split by how hands ended."""
    totals = dict.fromkeys(OUTCOMES, 0.0)
    for record, hero_seat in records:
        totals[outcome(record, hero_seat)] += hero_result(record, hero_seat)
    return totals


def bluffs_caught(records: list[tuple[HandRecord, int]]) -> int:
    """Hands where the opponent bet with J and the hero called (and so won at showdown)."""
    count = 0
    for record, hero_seat in records:
        cards = DEALS[record.chance[0]]
        h = record.terminal.history
        opp = 1 - hero_seat
        opp_bet_hero_called = (h == "bb" and opp == 0) or (h == "pbb" and opp == 1)
        if opp_bet_hero_called and cards[opp] == J:
            count += 1
    return count
