"""Kuhn demo (issue #3): solve Kuhn with CFR+, show the GTO player, and measure how much a
perfect opponent could win from a few deviating players.

Run:  python -m uv run python scripts/kuhn_demo.py
Writes the convergence plot to outputs/kuhn/cfr_convergence.png.
For an interactive version, see apps/kuhn_explorer.py.
"""

from __future__ import annotations

from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402

from pokermodel.games.kuhn import (  # noqa: E402
    BET,
    GAME_VALUE,
    Kuhn,
    example_players,
    format_ranges,
    infoset_index,
)
from pokermodel.solver import (  # noqa: E402
    cfr_plus,
    expected_value,
    exploitability,
    seat_averaged_value,
)

OUT = Path("outputs/kuhn")
J = 0


def main() -> None:
    game = Kuhn()
    OUT.mkdir(parents=True, exist_ok=True)

    print("Solving Kuhn with CFR+ ...")
    result = cfr_plus(game, iterations=3000, log_every=10)
    gto = result.player
    final = result.history[-1][1]
    print(f"done: {result.iterations} iterations, exploitability {final:.6f} chips/hand\n")

    print("== The GTO player, by card ==")
    print(game.format_player(gto))
    alpha = gto[infoset_index("", J), BET]
    print(
        f"\n(this member of the equilibrium family has alpha = {alpha:.3f}: P1 bluffs J that often)"
    )

    print("\n== The same player, by action (ranges seen by a neutral observer) ==")
    print(format_ranges(gto))

    value = expected_value(game, gto, gto)
    print("\n== Game value ==")
    print(
        f"P1 wins {value:+.4f} chips/hand (theory: {GAME_VALUE:+.4f} = -1/18); P2 wins the opposite"
    )

    print("\n== Exploiting deviating players (chips/hand, seats alternating) ==")
    header = f"{'player':<28}{'GTO wins':>10}{'best response wins':>20}{'gap':>9}"
    print(header)
    print("-" * len(header))
    for name, player in example_players(gto).items():
        # CFR+'s GTO is accurate to ~0.00004, so a true 0 can come out as -0.00002;
        # round to the printed precision so it shows as 0.0000, not -0.0000
        gto_gain = round(seat_averaged_value(game, gto, player), 4) + 0.0
        br_gain = exploitability(game, player)
        print(f"{name:<28}{gto_gain:>10.4f}{br_gain:>20.4f}{br_gain - gto_gain:>9.4f}")
    print(
        "\n'best response wins' is the player's exploitability: the most anyone can win from them."
        "\n'gap' is what knowing the player is worth on top of playing GTO."
    )

    iters, values = zip(*result.history, strict=True)
    fig, ax = plt.subplots(figsize=(7, 4.5))
    ax.loglog(iters, values, color="#2a6fdb", linewidth=2)
    ax.set_xlabel("CFR+ iteration")
    ax.set_ylabel("exploitability (chips/hand)")
    ax.set_title("CFR+ on Kuhn poker: the average strategy approaches GTO")
    ax.axhline(0.001, color="#888", linestyle="--", linewidth=1)
    ax.text(iters[0], 0.00115, "test threshold 0.001", color="#666", fontsize=9)
    ax.grid(True, which="both", alpha=0.3)
    fig.tight_layout()
    path = OUT / "cfr_convergence.png"
    fig.savefig(path, dpi=150)
    print(f"\nConvergence plot saved to {path}")


if __name__ == "__main__":
    main()
