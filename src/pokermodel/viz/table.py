"""A poker table drawn as HTML, independent of the game.

A game adapter turns one hand into a `TableView` (seats, board, action log, result); `render`
draws it. Kuhn has no board; Leduc and hold'em fill `board` the same way.
"""

from __future__ import annotations

from dataclasses import dataclass, field
from html import escape


@dataclass
class Seat:
    name: str  # e.g. "Him (P1)"
    cards: list[str]  # e.g. ["J"]; use "?" for a hidden card
    note: str = ""  # e.g. "the maniac"


@dataclass
class TableView:
    top: Seat  # the opponent
    bottom: Seat  # the hero
    actions: list[tuple[str, str]] = field(default_factory=list)  # (who, what), in order
    pot: float = 0.0
    board: list[str] = field(default_factory=list)
    result: str = ""
    result_good: bool | None = None  # True = good for the hero (green), False = red


_CARD = (
    "display:inline-flex;align-items:center;justify-content:center;width:42px;height:60px;"
    "margin:0 3px;border-radius:7px;border:1px solid rgba(128,128,128,.6);"
    "background:rgba(255,255,255,.92);color:#111;font:600 22px sans-serif"
)
_FELT = (
    "margin:10px auto;max-width:360px;padding:14px;border-radius:60px;text-align:center;"
    "background:rgba(34,120,80,.35);border:1px solid rgba(34,120,80,.8)"
)


def _cards(cards: list[str]) -> str:
    return "".join(f'<span style="{_CARD}">{escape(c)}</span>' for c in cards)


def _seat(seat: Seat) -> str:
    note = f' <span style="opacity:.7">· {escape(seat.note)}</span>' if seat.note else ""
    return (
        f'<div style="text-align:center;margin:6px 0">'
        f'<div style="font-size:14px;margin-bottom:4px">{escape(seat.name)}{note}</div>'
        f"{_cards(seat.cards)}</div>"
    )


def render(view: TableView) -> str:
    board = f"<div>{_cards(view.board)}</div>" if view.board else ""
    actions = "".join(
        f"<li>{escape(who)}: <b>{escape(what)}</b></li>" for who, what in view.actions
    )
    color = {True: "#2e9e5b", False: "#d0473f", None: "inherit"}[view.result_good]
    result = (
        f'<div style="text-align:center;font-size:15px;color:{color};margin-top:6px">'
        f"{escape(view.result)}</div>"
        if view.result
        else ""
    )
    return (
        '<div style="font-family:sans-serif">'
        f"{_seat(view.top)}"
        f'<div style="{_FELT}">{board}<div style="font-size:13px;opacity:.8">pot</div>'
        f'<div style="font-size:22px;font-weight:600">{view.pot:g}</div></div>'
        f"{_seat(view.bottom)}"
        f'<ol style="max-width:360px;margin:10px auto;font-size:14px">{actions}</ol>'
        f"{result}</div>"
    )
