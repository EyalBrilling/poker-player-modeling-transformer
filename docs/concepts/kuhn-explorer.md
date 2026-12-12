# The Kuhn Explorer: a guided tour

The Explorer is how to *see* the concepts in [kuhn.md](kuhn.md), [gto-and-cfr.md](gto-and-cfr.md)
and [best-response-and-exploitability.md](best-response-and-exploitability.md) at work.

**Start it** (PowerShell, from the repo folder):

```powershell
python -m uv run streamlit run apps/kuhn_explorer.py
```

It opens in your browser at http://localhost:8501. Stop it with Ctrl+C in the terminal.

## The one idea that ties the tabs together

In the sidebar you load or build **the edited player**. Every tab looks at that player: what it is
worth to know them, how hands against them go, and what the tree looks like with them in it.
The sidebar's **α** picks which GTO (from the equilibrium family) is used as the reference.

## A 10-minute tour

1. **Player editor, preset "GTO".** Exploitability is 0.0000: nobody can beat it. The two range
   charts are identical.
2. **Preset "Bluffs too much (maniac)".** Watch the metrics: *GTO wins* stays at **0.0000**, while
   *best response wins* jumps to about 0.18. In the range chart, "P2 | after check → bet" now has
   much more J (orange) in it: when this player bets, it is often a bluff.
3. **Scroll to "How the best response exploits this player".** The ◆ rows show the punishment:
   with Q facing a bet it **always calls** (GTO calls 33%), and with K it checks to let the maniac
   bluff. Those are the two lessons a model would have to learn about this player.
4. **Move one slider yourself.** For example, drag "P2, after check: J" from 0.80 back toward 0.33
   and watch the gap shrink to 0 as the player becomes GTO again.
5. **Play hands → "Play 1000 hands".** The red line (GTO) wanders around 0; the blue line (best
   response) climbs. The solid lines wobble around the dashed ones: that is luck. It is why a
   model needs many hands before it can be confident about a player.
6. **Play hands → one hand, step by step.** At each decision you see the probabilities and the
   action that was drawn. Switch the opponent to "Best response" and watch it call the bluffs.
7. **CFR+ learning.** The top chart is exploitability falling over iterations. In the bottom chart,
   P2's lines settle at 0.33 (its unique GTO) and P1's settle wherever this run's α lands.
8. **Game tree.** Pick a deal, for example "P1 J vs P2 Q". Arrow thickness is probability; each
   node shows P1's expected result from there; boxes show who wins how much and how often the
   hand ends there.

## Details worth knowing

- **Sliders are rounded to 0.01**, but while a slider sits at the loaded preset's value, the app
  uses the exact value behind it (so GTO's 1/3 really is 1/3, and GTO shows exploitability 0).
- **Ranges are a neutral observer's view**: all three cards start equally likely.
- **The best response is pure** (always or never). Rows for decisions the edited player never
  allows have no real best action; ignore them.
- **The four presets are illustrations.** The synthetic player population for training is
  issue #4.
- Code: [`apps/kuhn_explorer.py`](../../apps/kuhn_explorer.py). Hand simulation:
  [`src/pokermodel/sim.py`](../../src/pokermodel/sim.py).
