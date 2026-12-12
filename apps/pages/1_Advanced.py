"""Kuhn Explorer, Advanced page: edit all 12 decisions, watch CFR+ learn, see the game tree.

Part of the Kuhn Explorer app (main page: apps/kuhn_explorer.py).
Run:  python -m uv run streamlit run apps/kuhn_explorer.py   then pick "Advanced" in the sidebar.
A guide: docs/concepts/kuhn-explorer.md
"""

from __future__ import annotations

import altair as alt
import numpy as np
import pandas as pd
import streamlit as st

from pokermodel.games.kuhn import (
    BET,
    CARDS,
    DEALS,
    GAME_VALUE,
    SITUATIONS,
    Kuhn,
    KuhnState,
    example_players,
    infoset_index,
    kuhn_gto,
    kuhn_ranges,
)
from pokermodel.sim import play_hand, play_session
from pokermodel.solver import (
    best_response,
    cfr_plus,
    expected_value,
    exploitability,
    seat_averaged_value,
)

GAME = Kuhn()
COLORS = {"J": "#d95f02", "Q": "#7570b3", "K": "#1b9e77"}

st.set_page_config(page_title="Kuhn Explorer: advanced", layout="wide")


# --- shared state ------------------------------------------------------------------------------


def slider_key(i: int) -> str:
    return f"bet_prob_{i}"


def load_player(player: np.ndarray) -> None:
    st.session_state["base_player"] = player.copy()
    for i in range(GAME.num_infosets):
        st.session_state[slider_key(i)] = round(float(player[i, BET]), 2)


def edited_player() -> np.ndarray:
    """The sliders, except that a slider still at the loaded preset's (rounded) value uses the
    preset's exact value. Otherwise rounding 1/3 to 0.33 would make GTO slightly exploitable."""
    base = st.session_state["base_player"][:, BET]
    bet = np.array([st.session_state[slider_key(i)] for i in range(GAME.num_infosets)])
    untouched = np.isclose(bet, np.round(base, 2))
    bet = np.where(untouched, base, bet)
    return np.stack([1.0 - bet, bet], axis=1)


def action_label(i: int) -> str:
    return GAME.action_name(i, BET)  # "bet" or "call"


with st.sidebar:
    st.title("Kuhn Explorer")
    st.markdown(
        "Three cards, J < Q < K. Each player antes 1 and gets one card. "
        "P1 checks or bets 1; P2 answers; a bet is called or folded.\n\n"
        "**The edited player** is the player you build in the *Player editor* tab. "
        "Every other tab uses it."
    )

    def presets() -> dict[str, np.ndarray]:
        gto = kuhn_gto(st.session_state.get("alpha", 0.17))
        return {"GTO": gto, **example_players(gto)}

    def on_preset() -> None:
        load_player(presets()[st.session_state["preset"]])

    alpha = st.slider(
        "GTO reference: α (how often P1 bluffs with J)",
        0.0,
        0.33,
        0.17,
        0.01,
        key="alpha",
        on_change=on_preset,
        help="Kuhn has a family of GTO strategies. Every member wins the same (P1: -1/18). "
        "Changing α reloads the selected preset.",
    )
    GTO = kuhn_gto(alpha)
    if slider_key(0) not in st.session_state:
        load_player(GTO)
    st.selectbox("Load a preset player", list(presets()), key="preset", on_change=on_preset)

PLAYER = edited_player()
BR = best_response(GAME, PLAYER)

tab_editor, tab_play, tab_cfr, tab_tree = st.tabs(
    ["Player editor", "Play hands", "CFR+ learning", "Game tree"]
)


# --- tab 1: player editor ------------------------------------------------------------------------


def ranges_frame(player: np.ndarray) -> pd.DataFrame:
    rows = []
    for situation, action, probs in kuhn_ranges(player):
        for card, p in probs.items():
            rows.append({"spot": f"{situation} → {action}", "card": card, "share": p})
    return pd.DataFrame(rows)


def ranges_chart(player: np.ndarray, title: str) -> alt.Chart:
    return (
        alt.Chart(ranges_frame(player), title=title)
        .mark_bar()
        .encode(
            y=alt.Y("spot:N", sort=None, title=None, axis=alt.Axis(labelLimit=260)),
            x=alt.X("share:Q", stack="normalize", axis=alt.Axis(format="%"), title="range"),
            color=alt.Color(
                "card:N",
                scale=alt.Scale(domain=list(COLORS), range=list(COLORS.values())),
                sort=["K", "Q", "J"],
            ),
            order=alt.Order("card:N", sort="descending"),
            tooltip=["spot", "card", alt.Tooltip("share:Q", format=".0%")],
        )
        .properties(height=420)
    )


with tab_editor:
    st.subheader("Build a player, and see what it is worth to know them")
    st.caption(
        "Each slider is one of the 12 decisions: how often this player bets (or calls) there. "
        "Everything below updates live. Try the presets in the sidebar first."
    )
    cols = st.columns(4)
    for col, (s, (seat, history, desc)) in zip(cols, enumerate(SITUATIONS), strict=True):
        with col:
            verb = "call" if history in ("pb", "b") else "bet"
            st.markdown(f"**P{seat + 1}, {desc}**  \n_{verb} probability_")
            for card in range(3):
                i = s * 3 + card
                st.slider(f"{CARDS[card]}", 0.0, 1.0, step=0.01, key=slider_key(i))

    expl = exploitability(GAME, PLAYER)
    gto_gain = round(seat_averaged_value(GAME, GTO, PLAYER), 4) + 0.0
    m = st.columns(4)
    m[0].metric("Exploitability", f"{expl:.4f}", help="What a perfect opponent wins per hand.")
    m[1].metric("GTO wins vs. this player", f"{gto_gain:.4f}")
    m[2].metric("Best response wins", f"{expl:.4f}")
    m[3].metric(
        "Gap: value of knowing them",
        f"{expl - gto_gain:.4f}",
        help="What modeling this player is worth on top of playing GTO (chips per hand).",
    )

    left, right = st.columns(2)
    left.altair_chart(ranges_chart(PLAYER, "This player's ranges"), use_container_width=True)
    right.altair_chart(ranges_chart(GTO, "GTO ranges (reference)"), use_container_width=True)
    st.caption(
        "Read a bar as: 'when this player takes this action here, these are the cards behind "
        "it'. Ranges are seen by a neutral observer (all cards start equally likely)."
    )

    st.markdown("#### How the best response exploits this player")
    rows = []
    for i in range(GAME.num_infosets):
        verb = action_label(i)
        changed = abs(BR[i, BET] - GTO[i, BET]) > 0.05
        rows.append(
            {
                "decision": GAME.infoset_labels[i],
                "action": verb,
                "this player": f"{PLAYER[i, BET]:.0%}",
                "GTO": f"{GTO[i, BET]:.0%}",
                "best response vs. this player": "always" if BR[i, BET] > 0.5 else "never",
                "differs from GTO": "◆" if changed else "",
            }
        )
    st.dataframe(pd.DataFrame(rows), hide_index=True, use_container_width=True, height=458)
    st.caption(
        "The best response is the strategy that wins the most against this exact player. "
        "Rows marked ◆ are where it deviates from GTO to punish them. A decision the player never "
        "lets happen has no real best action; ignore those rows."
    )


# --- tab 2: play hands ---------------------------------------------------------------------------


def describe_terminal(state: KuhnState) -> str:
    h = state.history
    if h == "bp":
        return "P2 folds. P1 wins 1."
    if h == "pbp":
        return "P1 folds. P2 wins 1."
    stake = 1 if h == "pp" else 2
    winner = "P1" if state.cards[0] > state.cards[1] else "P2"
    return f"Showdown: {CARDS[state.cards[0]]} vs {CARDS[state.cards[1]]}. {winner} wins {stake}."


with tab_play:
    st.subheader("Watch hands being played")
    matchup = st.radio(
        "Opponent of the edited player",
        ["GTO", "Best response (knows the edited player)"],
        horizontal=True,
    )
    opponent = GTO if matchup == "GTO" else BR
    seat = st.radio("The edited player sits as", ["P1", "P2"], horizontal=True)
    p1, p2 = (PLAYER, opponent) if seat == "P1" else (opponent, PLAYER)

    st.markdown("#### One hand, step by step")
    c1, c2 = st.columns([1, 3])
    # Deal again when asked, or when the players changed since the last deal (stale hand).
    signature = (p1.tobytes(), p2.tobytes())
    if c1.button("Deal a new hand") or st.session_state.get("hand_signature") != signature:
        st.session_state["hand_signature"] = signature
        rng = np.random.default_rng()
        st.session_state["hand"] = play_hand(GAME, p1, p2, rng)
        st.session_state["hand_step"] = 0
    hand = st.session_state["hand"]
    if c1.button("Next action") and st.session_state["hand_step"] < len(hand.steps):
        st.session_state["hand_step"] += 1
    shown = st.session_state["hand_step"]
    cards = DEALS[hand.chance[0]]
    with c2:
        st.markdown(
            f"**P1 holds {CARDS[cards[0]]}** · **P2 holds {CARDS[cards[1]]}** "
            f"(you see both; the players see only their own)"
        )
        for step in hand.steps[:shown]:
            verb_pass = GAME.action_name(step.infoset, 0)
            verb_bet = GAME.action_name(step.infoset, 1)
            chosen = GAME.action_name(step.infoset, step.action)
            st.markdown(
                f"- P{step.seat + 1} with {CARDS[cards[step.seat]]}: "
                f"{verb_pass} {step.probs[0]:.0%} / {verb_bet} {step.probs[1]:.0%} "
                f"→ **{chosen}**"
            )
        if shown >= len(hand.steps):
            st.success(describe_terminal(hand.terminal))
        else:
            st.info("Press *Next action*.")

    st.markdown("#### Many hands: does the average match the exact EV?")
    n = st.select_slider("Hands", [100, 500, 1000, 5000, 20000], value=1000)
    if st.button(f"Play {n} hands (seats alternate)"):
        rng = np.random.default_rng()
        frames = []
        for name, opp in [("GTO", GTO), ("Best response", BR)]:
            results = -play_session(GAME, PLAYER, opp, n, rng)  # opponent's winnings
            exact = seat_averaged_value(GAME, opp, PLAYER)
            frames.append(
                pd.DataFrame(
                    {
                        "hand": np.arange(1, n + 1),
                        "chips": np.cumsum(results),
                        "line": f"{name}: actual",
                    }
                )
            )
            frames.append(
                pd.DataFrame(
                    {
                        "hand": np.arange(1, n + 1),
                        "chips": exact * np.arange(1, n + 1),
                        "line": f"{name}: exact EV",
                    }
                )
            )
            st.write(
                f"**{name}** won {results.mean():+.4f} chips/hand on average (exact: {exact:+.4f})."
            )
        chart = (
            alt.Chart(pd.concat(frames))
            .mark_line()
            .encode(
                x="hand:Q",
                y=alt.Y("chips:Q", title="chips won from the edited player"),
                color="line:N",
                strokeDash=alt.condition(
                    alt.FieldOneOfPredicate("line", ["GTO: exact EV", "Best response: exact EV"]),
                    alt.value([5, 4]),
                    alt.value([1, 0]),
                ),
            )
            .properties(height=320)
        )
        st.altair_chart(chart, use_container_width=True)
        st.caption(
            "Solid lines are what actually happened; dashed lines are the exact expectation. "
            "Luck makes the solid lines wander, and they settle toward the dashed ones as hands "
            "add up. That noise is why a model needs many hands to be sure about a player."
        )


# --- tab 3: CFR+ learning ------------------------------------------------------------------------


@st.cache_data
def run_cfr(iterations: int) -> tuple[list[tuple[int, float]], list[tuple[int, np.ndarray]]]:
    # Every iteration up to 1,000, so the chaotic start is visible; sparser for longer runs.
    result = cfr_plus(GAME, iterations, log_every=1 if iterations <= 1000 else 10)
    return result.history, result.snapshots


with tab_cfr:
    st.subheader("Watch CFR+ learn GTO by playing itself")
    iterations = st.select_slider("Iterations", [50, 200, 1000, 3000], value=1000)
    history, snapshots = run_cfr(iterations)
    expl_df = pd.DataFrame(history, columns=["iteration", "exploitability"])
    st.altair_chart(
        alt.Chart(expl_df, title="Exploitability of the average strategy (log scales)")
        .mark_line()
        .encode(
            x=alt.X("iteration:Q", scale=alt.Scale(type="log")),
            y=alt.Y("exploitability:Q", scale=alt.Scale(type="log")),
        )
        .properties(height=260),
        use_container_width=True,
    )
    picks = st.multiselect(
        "Decisions to follow",
        GAME.infoset_labels,
        default=["P1 | J | start", "P1 | K | start", "P2 | J | after check", "P2 | Q | facing bet"],
    )
    rows = []
    for t, strat in snapshots:
        for label in picks:
            i = GAME.infoset_labels.index(label)
            rows.append({"iteration": t, "decision": label, "bet/call prob": strat[i, BET]})
    st.altair_chart(
        alt.Chart(pd.DataFrame(rows), title="How the strategy settles")
        .mark_line()
        .encode(
            x=alt.X("iteration:Q", scale=alt.Scale(type="log")),
            y=alt.Y("bet/call prob:Q", scale=alt.Scale(domain=[0, 1])),
            color="decision:N",
        )
        .properties(height=300),
        use_container_width=True,
    )
    final = snapshots[-1][1]
    st.caption(
        f"P2's GTO is unique: it bluffs J 1/3 and calls with Q 1/3, so those lines settle at "
        f"0.33. P1's lines settle on one member of the family: here α ≈ "
        f"{final[infoset_index('', 0), BET]:.2f} (J bluff) and K bets ≈ 3α."
    )


# --- tab 4: game tree ----------------------------------------------------------------------------


def tree_dot(p1: np.ndarray, p2: np.ndarray, deal: int) -> tuple[str, float]:
    lines = [
        "digraph G {",
        'rankdir=LR; node [fontname="Helvetica", fontsize=11]; edge [fontname="Helvetica", '
        "fontsize=10];",
    ]
    cards = DEALS[deal]
    counter = [0]

    def node_id() -> str:
        counter[0] += 1
        return f"n{counter[0]}"

    def walk(state: KuhnState, reach: float) -> tuple[str, float]:
        nid = node_id()
        if state.is_terminal():
            pay = state.payoff()
            color = "#d6f5e3" if pay > 0 else "#fbe0dc"
            lines.append(
                f'{nid} [shape=box, style=filled, fillcolor="{color}", '
                f'label="P1 {pay:+.0f}\\nreach {reach:.0%}"];'
            )
            return nid, pay
        seat = state.current_player()
        row = (p1 if seat == 0 else p2)[state.infoset()]
        value = 0.0
        children = []
        for a in (0, 1):
            cid, v = walk(state.child(a), reach * row[a])
            value += row[a] * v
            children.append((a, cid, row[a]))
        lines.append(
            f'{nid} [shape=ellipse, label="P{seat + 1} ({CARDS[cards[seat]]})\\nEV {value:+.2f}"];'
        )
        for a, cid, p in children:
            name = GAME.action_name(state.infoset(), a)
            width = 0.5 + 4 * p
            style = "solid" if p > 0 else "dotted"
            lines.append(
                f'{nid} -> {cid} [label="{name} {p:.0%}", penwidth={width:.2f}, style={style}];'
            )
        return nid, value

    _, value = walk(KuhnState(cards, ""), 1.0)
    lines.append("}")
    return "\n".join(lines), value


with tab_tree:
    st.subheader("The game tree for one deal")
    deal_labels = [f"P1 {CARDS[a]} vs P2 {CARDS[b]}" for a, b in DEALS]
    deal = st.selectbox("Deal", range(len(DEALS)), format_func=lambda d: deal_labels[d])
    who = st.radio(
        "Players",
        ["Edited player as P1, GTO as P2", "GTO as P1, edited player as P2", "GTO vs GTO"],
        horizontal=True,
    )
    if who.startswith("Edited"):
        t1, t2 = PLAYER, GTO
    elif who.startswith("GTO as P1"):
        t1, t2 = GTO, PLAYER
    else:
        t1, t2 = GTO, GTO
    dot, value = tree_dot(t1, t2, deal)
    st.graphviz_chart(dot, use_container_width=True)
    total = expected_value(GAME, t1, t2)
    st.caption(
        f"Thicker arrows are likelier actions; each node shows P1's expected result from there. "
        f"This deal is worth {value:+.3f} to P1. Averaged over all 6 deals: {total:+.4f} "
        f"(GTO vs GTO is always {GAME_VALUE:+.4f} = -1/18)."
    )
