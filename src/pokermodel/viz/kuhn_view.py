"""Kuhn adapter for the table view: turns a played hand into a TableView."""

from __future__ import annotations

from pokermodel.games.kuhn import BET, CARDS, DEALS, Kuhn
from pokermodel.sim import HandRecord, hero_result
from pokermodel.viz.table import Seat, TableView

_GAME = Kuhn()


def kuhn_table_view(record: HandRecord, hero_seat: int, opponent_note: str = "") -> TableView:
    cards = DEALS[record.chance[0]]
    opp = 1 - hero_seat
    names = {hero_seat: f"You (P{hero_seat + 1})", opp: f"Him (P{opp + 1})"}
    pot = 2.0
    actions = []
    for step in record.steps:
        verb = _GAME.action_name(step.infoset, step.action)
        actions.append((names[step.seat], verb))
        if step.action == BET:
            pot += 1
    won = hero_result(record, hero_seat)
    h = record.terminal.history
    if h in ("bp", "pbp"):
        folder = 1 if h == "bp" else 0
        how = "you folded" if folder == hero_seat else "he folded"
    else:
        how = "showdown"
    result = f"You {'win' if won > 0 else 'lose'} {abs(won):g} ({how})"
    return TableView(
        top=Seat(names[opp], [CARDS[cards[opp]]], opponent_note),
        bottom=Seat(names[hero_seat], [CARDS[cards[hero_seat]]]),
        actions=actions,
        pot=pot,
        result=result,
        result_good=won > 0,
    )
