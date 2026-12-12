# The Kuhn Explorer

**Start it** (PowerShell, from the repo folder):

```powershell
python -m uv run streamlit run apps/kuhn_explorer.py
```

It opens in your browser at http://localhost:8501. Stop it with Ctrl+C in the terminal.

## The main page: play against him, then read the results

**On the left**, pick an opponent style. Each style has 2 sliders for its tendencies, in percent,
with the GTO value next to them (for example "Bluffs with J after a check (GTO: 33%)").

**Press Play 100 / 1,000 / 10,000 hands.** You play the same deals two ways: as **GTO**, and
**adapting**, the best response that knows his exact strategy. Then the page shows:

1. **Result:** your chips each way, per hand, next to the exact long-run value. The chart shows
   chips over the hands: solid lines are what happened, dashed lines are the long-run average,
   and the difference is luck.
2. **His stats**, like a HUD: what he did in these hands ("seen"), next to what he does in the
   long run ("true") and what GTO would do. With 100 hands, "seen" can be far from "true".
   Seeing through that gap is the model's job later in M1.
3. **Where your chips came from:** chips won or lost by how hands ended (showdown, he folded,
   you folded), GTO next to adapting, plus how many of his bluffs you caught. This is the "why"
   behind the result, in numbers.
4. **Look at any hand:** step through the hands on a table (◀ ▶ or the slider).

## Three things to take away

1. GTO can't be beaten, but it also doesn't take advantage of mistakes. Against the maniac or
   the nit, GTO's long-run result is 0.
2. Adapting to the player (the best response) wins much more. Against the maniac it catches his
   bluffs: compare "Won at showdown" and "Bluffs caught" between the two.
3. The gap between the two is what our model will try to capture, *without* being told his
   strategy, only from hands like these.

## Details worth knowing

- **The stats see his card every hand** (a god's-eye view). At a real table you see it only at
  showdown; that is part of what makes modeling real players hard (in the HandHQ sample, a
  regular's cards showed in about 4% of hands).
- **The four styles are illustrations.** The synthetic player population for training is issue #4.
- **The Advanced page** (sidebar) has the earlier tools: all 12 decisions as sliders, live
  ranges, CFR+ learning step by step, and the game tree. Optional.
- Code: [`apps/kuhn_explorer.py`](../../apps/kuhn_explorer.py); stats:
  [`games/kuhn_stats.py`](../../src/pokermodel/games/kuhn_stats.py); the table view, built to be
  reused for Leduc and hold'em: [`viz/table.py`](../../src/pokermodel/viz/table.py).
