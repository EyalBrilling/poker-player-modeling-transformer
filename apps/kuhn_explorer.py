"""Kuhn Explorer: play many hands against a chosen opponent and read the results.

Run:  python -m uv run streamlit run apps/kuhn_explorer.py
The sidebar also has an "Advanced" page (all 12 decisions, CFR+, game tree).
A guide: docs/concepts/kuhn-explorer.md
"""

from __future__ import annotations

import altair as alt
import numpy as np
import pandas as pd
import streamlit as st

from pokermodel.games.kuhn import BET, Kuhn, example_players, infoset_index, kuhn_gto
from pokermodel.games.kuhn_stats import (
    OUTCOMES,
    STATS,
    bluffs_caught,
    chips_by_outcome,
    expected,
    observed,
)
from pokermodel.sim import hero_result, play_session_records
from pokermodel.solver import best_response, seat_averaged_value
from pokermodel.viz.kuhn_view import kuhn_table_view
from pokermodel.viz.table import render

GAME = Kuhn()
J, Q, K = 0, 1, 2
GTO = kuhn_gto(1 / 6)  # the reference GTO (one member of the equilibrium family)
PRESETS = {"GTO": GTO, **example_players(GTO)}

# The few numbers that define each opponent style: (label, decisions it controls).
KNOBS = {
    "GTO": [],
    "Calls too much (station)": [
        ("Calls a bet with Q", [("pb", Q), ("b", Q)]),
        ("Calls a bet with J", [("pb", J), ("b", J)]),
    ],
    "Bluffs too much (maniac)": [
        ("Bluffs with J, acting first", [("", J)]),
        ("Bluffs with J after a check", [("p", J)]),
    ],
    "Traps with K (slowplayer)": [
        ("Bets K, acting first", [("", K)]),
        ("Bets K after a check", [("p", K)]),
    ],
    "Folds too much (nit)": [
        ("Calls a bet with Q", [("pb", Q), ("b", Q)]),
        ("Calls a bet with K", [("pb", K), ("b", K)]),
    ],
}

st.set_page_config(page_title="Kuhn Explorer", layout="wide")

# --- sidebar: the opponent ----------------------------------------------------------------------

with st.sidebar:
    st.header("Opponent")
    style = st.selectbox("Style", list(PRESETS))
    opponent = PRESETS[style].copy()
    for label, decisions in KNOBS[style]:
        gto_vals = sorted({round(GTO[infoset_index(h, c), BET] * 100) for h, c in decisions})
        gto_text = " / ".join(f"{v}%" for v in gto_vals)
        default = round(PRESETS[style][infoset_index(*decisions[-1]), BET] * 100)
        pct = st.slider(f"{label} (GTO: {gto_text})", 0, 100, default, 5, key=f"{style}:{label}")
        for h, c in decisions:
            opponent[infoset_index(h, c)] = [1 - pct / 100, pct / 100]
    if not KNOBS[style]:
        st.caption("GTO has no tendencies to tune: it cannot be beaten, and it doesn't exploit.")
    st.caption("Kuhn: cards J < Q < K, ante 1, one bet of 1. Seats alternate every hand.")

ADAPT = best_response(GAME, opponent)
HEROES = {"GTO": GTO, "Adapting": ADAPT}  # adapting = the best response to his exact strategy

st.title("Play against him, then read the results")
st.caption(
    "You play two ways on the same deals: as GTO, and adapting to him (the best response, "
    "which knows his exact strategy). Pick how many hands."
)

cols = st.columns(4)
for col, n in zip(cols[:3], (100, 1000, 10000), strict=True):
    if col.button(f"Play {n:,} hands", use_container_width=True):
        seed = int(np.random.default_rng().integers(1 << 31))
        st.session_state["batch"] = {
            name: play_session_records(GAME, hero, opponent, n, np.random.default_rng(seed))
            for name, hero in HEROES.items()
        }
        st.session_state["batch_key"] = (style, opponent.tobytes())
        st.session_state["hand_no"] = 1

batch = st.session_state.get("batch")
if batch and st.session_state.get("batch_key") != (style, opponent.tobytes()):
    st.info("The opponent changed. Press a Play button to play him again.")
    batch = None
if not batch:
    st.stop()

n = len(next(iter(batch.values())))

# --- 1. result ------------------------------------------------------------------------------------

st.subheader(f"1. Result after {n:,} hands")
m = st.columns(len(HEROES))
frames = []
for col, (name, hero) in zip(m, HEROES.items(), strict=True):
    results = np.array([hero_result(r, s) for r, s in batch[name]])
    exact = seat_averaged_value(GAME, hero, opponent)
    exact = round(exact, 3) + 0.0  # avoid printing -0.000
    col.metric(
        f"You, playing {name}",
        f"{results.sum():+,.0f} chips",
        f"{results.mean():+.3f} per hand (long-run exact: {exact:+.3f})",
        delta_color="off",
    )
    hands = np.arange(1, n + 1)
    frames.append(pd.DataFrame({"hand": hands, "chips": np.cumsum(results), "line": name}))
    frames.append(
        pd.DataFrame({"hand": hands, "chips": exact * hands, "line": f"{name}: long-run"})
    )
long_run = [f"{name}: long-run" for name in HEROES]
st.altair_chart(
    alt.Chart(pd.concat(frames))
    .mark_line()
    .encode(
        x=alt.X("hand:Q", title="hand"),
        y=alt.Y("chips:Q", title="your chips"),
        color=alt.Color("line:N", title=None),
        strokeDash=alt.condition(
            alt.FieldOneOfPredicate("line", long_run), alt.value([5, 4]), alt.value([1, 0])
        ),
    )
    .properties(height=300),
    use_container_width=True,
)
st.caption("Solid: what happened. Dashed: the long-run average. The difference is luck.")

# --- 2. his stats -----------------------------------------------------------------------------

st.subheader("2. His stats")
show = st.radio("Counted in the hands where you played", list(HEROES), horizontal=True)
rows = []
for stat in STATS:
    ev, opp = observed(stat, batch[show])
    true = expected(stat, HEROES[show], opponent)
    gto = expected(stat, HEROES[show], GTO)
    rows.append(
        {
            "stat": stat.name,
            "seen in these hands": f"{ev / opp:.0%}  ({ev}/{opp})" if opp else "n/a",
            "his true tendency": "n/a" if true is None else f"{true:.0%}",
            "GTO": "n/a" if gto is None else f"{gto:.0%}",
        }
    )
st.table(pd.DataFrame(rows).set_index("stat"))
st.caption(
    "'Seen' is counted in these hands; 'true' is what it would be over endless hands. With "
    "100 hands they can be far apart: that gap is what a model has to see through. Here we "
    "see his card every hand; at a real table only at showdown."
)

# --- 3. where the chips came from ---------------------------------------------------------------

st.subheader("3. Where your chips came from")
rows = []
for name in HEROES:
    for outcome, chips in chips_by_outcome(batch[name]).items():
        rows.append({"player": name, "outcome": outcome, "chips": float(chips)})
st.altair_chart(
    alt.Chart(pd.DataFrame(rows))
    .mark_bar()
    .encode(
        y=alt.Y("outcome:N", sort=list(OUTCOMES), title=None),
        x=alt.X("chips:Q", title="chips won (+) or lost (-), total"),
        color=alt.Color("player:N", title="you played"),
        yOffset=alt.YOffset("player:N"),
        tooltip=["player", "outcome", alt.Tooltip("chips:Q", format="+.0f")],
    )
    .properties(height=280),
    use_container_width=True,
)
caught = {name: bluffs_caught(batch[name]) for name in HEROES}
st.caption(
    "Bluffs caught (he bet with J, you called): "
    + ", ".join(f"{name}: {c}" for name, c in caught.items())
    + "."
)

# --- 4. hand browser ----------------------------------------------------------------------------

st.subheader("4. Look at any hand")
c1, c2, c3 = st.columns([1, 1, 4])
who = c3.radio("You played", list(HEROES), horizontal=True, key="browse_as")
if c1.button("◀ Prev", use_container_width=True):
    st.session_state["hand_no"] = max(1, st.session_state["hand_no"] - 1)
if c2.button("Next ▶", use_container_width=True):
    st.session_state["hand_no"] = min(n, st.session_state["hand_no"] + 1)
hand_no = st.slider("Hand", 1, n, key="hand_no")
record, hero_seat = batch[who][hand_no - 1]
st.html(render(kuhn_table_view(record, hero_seat, opponent_note=style)))
