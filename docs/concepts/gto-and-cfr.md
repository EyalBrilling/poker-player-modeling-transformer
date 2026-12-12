# GTO and CFR+ in this project

General theory: [An Introduction to Counterfactual Regret Minimization](http://modelai.gettysburg.edu/2013/cfr/cfr.pdf)
(Neller and Lanctot, a tutorial that also uses Kuhn), and CFR+ in
[Tammelin, 2014](https://arxiv.org/abs/1407.5042). This page covers how *we* use them.

## What GTO means here

A GTO (equilibrium) player is one that no opponent can beat on average, when seats alternate.
Its [exploitability](best-response-and-exploitability.md) is 0. In this project GTO is the
**reference point**: deviations are measured from it, and the safe counter-strategy falls back to
it when evidence is weak.

GTO is not the most profitable strategy against a weak player. The demo shows GTO winning
*exactly zero* against two clearly bad players (see below).

## What our solver does

`cfr_plus(game, iterations)` in [`solver/cfr.py`](../../src/pokermodel/solver/cfr.py) plays the
game against itself. Each iteration, at every decision point, it measures how much better each
action would have done than the current mix (the *regret*), and shifts probability toward actions
with positive accumulated regret. The **average** strategy over all iterations converges to GTO;
`result.player` is that average.

What the "+" changes compared to plain CFR, and why we chose it (approved design note on #3):
- Accumulated regrets are floored at zero after each iteration, so an action that was bad early
  can recover quickly.
- The two seats are updated in turns, not at the same time.
- Later iterations count more in the average (iteration t has weight t).
Together these converge much faster. On Kuhn it takes about 130 iterations to get below 0.001
chips/hand, and the demo's 3,000 iterations reach about 0.00004 in a few seconds.

## How to read the convergence plot

`python -m uv run python scripts/kuhn_demo.py` saves `outputs/kuhn/cfr_convergence.png`:
- x axis: iterations; y axis: exploitability of the average strategy. Both are logarithmic.
- A straight downward line on a log-log plot means steady, predictable convergence.
- The jagged edge late in the run is normal: the solver is circling the equilibrium at a scale
  of 1/100,000 chip.
- The dashed line is the test threshold (0.001).

## Which GTO does it find?

Kuhn has a family of equilibria (see [kuhn.md](kuhn.md)). CFR+ lands on one member, and which one
depends on details of the run; the demo found α ≈ 0.22. That is why our tests check properties
that every equilibrium shares (value −1/18, exploitability ≈ 0, the α relations) and never one
exact strategy.

## Why GTO wins nothing against some bad players

In the demo, GTO wins **0** against the maniac (bluffs too much) and the nit (folds too much).
A GTO player mixes exactly where it is indifferent. For example, with Q facing a bet it calls just
often enough that calling and folding have the same value. If the opponent bluffs more, both
actions still get the same result *for GTO's mix*, so GTO gains nothing. Only a strategy that
**adapts**, calling more against the maniac, profits. That gap is what this project is about.
