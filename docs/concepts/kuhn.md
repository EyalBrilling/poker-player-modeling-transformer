# Kuhn poker in this project

General rules and history: [Kuhn poker on Wikipedia](https://en.wikipedia.org/wiki/Kuhn_poker).
This page covers how *we* represent it.

## Why Kuhn

It is the smallest game that still has hidden cards, bluffing and mixed strategies, and every
quantity in it can be computed exactly. We use it to prove the pipeline (solver → synthetic
players → model → counter-strategy) before anything bigger. See the
[roadmap](../../specs/product/roadmap.md), D1.

## How a player is stored

A **player** is a NumPy array of shape `[12, 2]`: 12 decision points (information sets), 2 actions.
Action 0 is "pass" (check or fold), action 1 is "bet" (bet or call). Each row sums to 1.

| Rows | Situation | Actions |
|---|---|---|
| 0–2 | P1 holds J / Q / K, at the start | check / bet |
| 3–5 | P1 holds J / Q / K, checked and then faced a bet | fold / call |
| 6–8 | P2 holds J / Q / K, facing a bet | fold / call |
| 9–11 | P2 holds J / Q / K, after a check | check / bet |

One table covers **both seats**, so the same player can sit as P1 or P2. Sessions will alternate
seats, as in real play. Code: [`src/pokermodel/games/kuhn.py`](../../src/pokermodel/games/kuhn.py).
To find a row by meaning, use `infoset_index(history, card)`, for example `infoset_index("pb", Q)`
is "P1 holds Q, checked, faced a bet".

The engine itself only knows a small game interface
([`games/base.py`](../../src/pokermodel/games/base.py)), so Leduc can plug into the same solver later.

## Two ways to read a player

**By card** (`game.format_player(player)`): what this player does with each card.

```
P2 | J | after check  check 0.667   bet 0.333
```
"With J after a check, P2 bluffs a third of the time."

**By action, as ranges** (`format_ranges(player)`): which cards are behind each action.

```
P2 | after check  bet    K  75%  J  25%
```
"When P2 bets after a check, it is K three times out of four." This is Bayes' rule: each card's
weight is how likely the player was to reach this spot with it, times how likely they are to take
the action. Both views hold the same information; the range view is how poker players think, and
how the model will reason ([model spec](../../specs/tech/model.md), D2).

Ranges here are from a *neutral observer's* view: all three cards start equally likely. A player
at the table also removes their own card (if you hold the K, P2's betting range is all J).

## Known facts we test against

- Player 1 loses exactly **1/18 chip per hand** when both play an equilibrium; player 2 wins it.
  Worked by hand in [`tests/test_kuhn.py`](../../tests/test_kuhn.py)
  (`test_hand_calculation_from_chat_is_minus_one_eighteenth`).
- The equilibria form a **family** with one parameter α in [0, 1/3]: how often P1 bluffs with J.
  `kuhn_gto(alpha)` builds any member. Player 2's equilibrium strategy is unique.
