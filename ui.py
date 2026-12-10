"""Screens for the 8-Puzzle Solver: the Streamlit layout, tabs, charts and replay players.

The search algorithms live in app.py and are handed to main(). The look (CSS, HTML, pixel art)
lives in design.py.
"""

import math

import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
import plotly.io as pio
import streamlit as st
import streamlit.components.v1 as components

import design as d
from design import COLORS, CSS, board_html, legend_html, section, step_header
from puzzle import (ALGORITHMS, DEFAULT_PUZZLE, DEPTH_LIMIT, GOAL, INFO, MAX_NODES, MAX_SECONDS, OPPOSITE,
                    OUTCOME, OUTCOME_HELP, PACE_MS, TABS, check, inversions, random_solvable, solvable)

pio.templates["arcade"] = go.layout.Template(layout=dict(
    paper_bgcolor="rgba(0,0,0,0)", plot_bgcolor="rgba(0,0,0,0)",
    font=dict(color="#e8ecff", family="Space Grotesk, Segoe UI, sans-serif", size=13),
    xaxis=dict(gridcolor="rgba(255,255,255,0.12)", zerolinecolor="rgba(255,255,255,0.2)"),
    yaxis=dict(gridcolor="rgba(255,255,255,0.12)", zerolinecolor="rgba(255,255,255,0.2)"),
    colorway=[COLORS["cyan"], COLORS["magenta"], COLORS["lime"], COLORS["amber"], COLORS["violet"]]))
pio.templates.default = "arcade"


# ---------------------------------------------------------------- replay players
def sample(length):
    """Evenly spaced frames (about 400 at most), always including the first and the last."""
    if length <= 1:
        return [0]
    step = max(1, math.ceil(length / 400))
    points = list(range(0, length, step))
    if points[-1] != length - 1:
        points.append(length - 1)
    return points


def play(data, frame_count, render_js, speed, height):
    components.html(d.player_html(data, frame_count, render_js, speed), height=height, scrolling=True)


def solve_player(result):
    points = sample(len(result.path))
    states, highlights, texts = [], [], []
    for p in points:
        states.append(list(result.path[p]))
        if p == 0:
            highlights.append(None)
            texts.append(f"Start. The solution takes {len(result.moves)} moves.")
        else:
            before, after = result.path[p - 1], result.path[p]
            moved = after[before.index(0)]
            direction = result.moves[p - 1]
            highlights.append(moved)
            texts.append(f"Move {p} of {len(result.moves)}. Tile {moved} (gold) slid "
                         f"{OPPOSITE[direction].lower()}, because the empty tile moved {direction.lower()}.")
    data = {"states": states, "hl": highlights, "text": texts, "goal": list(result.goal)}
    play(data, len(points), d.SOLVE_RENDER, speed=1.2, height=640)


def live_player(result):
    order = result.order
    points = sample(len(order))
    states, history, texts = [], [], []
    for p in points:
        states.append(list(order[p]))
        history.append([list(order[q]) for q in reversed(range(max(0, p - 8), p))])
        texts.append(f"Expansion {p + 1:,} of {len(order):,}")
    play({"states": states, "history": history, "text": texts, "goal": list(result.goal)},
                   len(points), d.LIVE_RENDER, speed=0.4, height=760)


def race_player(results, labels):
    names = list(results)
    longest = max(len(r.order) for r in results.values())
    points = sample(longest)
    data = {"names": names, "total": [], "found": [], "result": [], "states": [], "shown": [], "done": []}
    for name in names:
        r = results[name]
        recorded = len(r.order)
        data["total"].append(recorded)
        data["found"].append(bool(r.found))
        data["result"].append(labels.get(r.outcome, r.outcome))
        data["states"].append([list(r.order[min(p, recorded - 1)]) for p in points] if recorded else [list(r.start)] * len(points))
        data["shown"].append([min(p + 1, recorded) for p in points])
        data["done"].append([p >= recorded - 1 for p in points])
    play(data, len(points), d.RACE_RENDER, speed=0.6, height=980)


def play_game(round_):
    data = {"start": round_["start"], "goal": round_["goal"], "path": round_["path"], "pace": PACE_MS}
    components.html(d.game_html(data), height=860, scrolling=True)


# ---------------------------------------------------------------- session state
def set_cells(values, prefix="cell"):
    for i, v in enumerate(values):
        st.session_state[f"{prefix}_{i}"] = v


def read_cells(prefix="cell"):
    return tuple(int(st.session_state[f"{prefix}_{i}"]) for i in range(9))


def on_random():
    goal = read_cells("goal")
    start = random_solvable(goal if check(goal) is None else GOAL)
    set_cells(start)
    st.session_state.initial = start


def on_reset():
    set_cells(st.session_state.initial)


def on_save():
    s, g = read_cells(), read_cells("goal")
    if check(g) is None and check(s, g) is None and solvable(s, g):
        st.session_state.initial = s


def on_default_goal():
    set_cells(GOAL, "goal")


# ---------------------------------------------------------------- the page
def main(splash, solve, run, manhattan, misplaced):
    """Draw the whole page. The algorithms come from app.py so this file holds no search code."""
    if "initial" not in st.session_state:
        st.session_state.initial = DEFAULT_PUZZLE
        set_cells(DEFAULT_PUZZLE)
    if "goal_0" not in st.session_state:
        set_cells(GOAL, "goal")

    def make_round(goal):
        """A random solvable start plus the AI's optimal route (A* with Manhattan distance)."""
        while True:
            start = random_solvable(goal)
            route = run(start, "A* (Manhattan)", goal, DEPTH_LIMIT, MAX_NODES, MAX_SECONDS, record=False)
            if route.found:
                return {"start": list(start), "goal": list(goal), "path": [list(b) for b in route.path]}

    # ---------------------------------------------------------------- sidebar
    with st.sidebar:
        st.header("Search limits")
        st.caption("Applied to every search, so slow puzzles stop instead of running forever.")
        settings = {
            "depth_limit": st.slider("Depth limit (DLS)", 1, 60, DEPTH_LIMIT,
                                     help="How many moves deep Depth-Limited Search may go before it gives up on a path."),
            "max_nodes": st.number_input("Maximum states per search", min_value=1_000, max_value=1_000_000,
                                         value=MAX_NODES, step=10_000,
                                         help="Stops a search after this many states are expanded."),
            "max_seconds": st.slider("Time limit per search (seconds)", 5, 120, int(MAX_SECONDS),
                                     help="Stops a search after this much time."),
        }
        st.divider()
        st.header("Algorithm guide")
        for name, text in INFO.items():
            with st.expander(name):
                st.write(text)


    # ---------------------------------------------------------------- header
    splash.empty()
    st.session_state.booted = True
    st.markdown(CSS, unsafe_allow_html=True)
    st.markdown(d.topbar_html(), unsafe_allow_html=True)
    st.markdown(d.marquee_html(), unsafe_allow_html=True)
    st.markdown(d.hero_html(), unsafe_allow_html=True)
    for col, card in zip(st.columns(3), d.step_cards_html()):
        col.markdown(card, unsafe_allow_html=True)


    # ---------------------------------------------------------------- step 1
    st.markdown(step_header(1, "Set up your puzzle",
                            "Use 8 different numbers of your choice plus 0 for the empty tile. The goal must use the same 8 numbers."),
                unsafe_allow_html=True)

    state, goal = read_cells(), read_cells("goal")
    goal_error = check(goal)
    error = check(state, goal if goal_error is None else None)
    is_solvable = error is None and goal_error is None and solvable(state, goal)
    game_goal = goal if goal_error is None else GOAL

    if error:
        st.error(f"**Not a valid puzzle.** {error}")
    elif goal_error:
        st.error(f"**Not a valid goal state.** {goal_error}")
    elif not is_solvable:
        st.error(f"**Unsolvable.** Compared with the goal's tile order, this arrangement has {inversions(state, goal)} "
                 "inversions, an odd number. Swapping any two numbered tiles in the puzzle makes it solvable.")
    else:
        st.success("**Valid and solvable.** Choose an action in step 2.")


    def number_grid(prefix, label):
        for row in range(3):
            cols = st.columns(3)
            for col in range(3):
                i = row * 3 + col
                cols[col].number_input(f"{label} {i + 1}", min_value=0, max_value=99, step=1, key=f"{prefix}_{i}")


    def show_board(board, kind="normal", caption=None, width=160, highlight=None):
        st.markdown(board_html(board, kind, width, highlight), unsafe_allow_html=True)
        if caption:
            st.caption(caption)


    left, right = st.columns([1, 1], gap="large")
    with left:
        number_grid("cell", "Tile")
        b1, b2, b3 = st.columns(3)
        b1.button("Random", on_click=on_random, key="btn_random", help="Generate a random solvable puzzle.")
        b2.button("Reset", on_click=on_reset, key="btn_reset", help="Return to the saved starting puzzle.")
        b3.button("Save as start", on_click=on_save, key="btn_initial", help="Remember the current puzzle so Reset returns to it.")
        st.markdown("**Goal state**")
        number_grid("goal", "Goal tile")
        st.button("Default goal", on_click=on_default_goal, key="btn_default_goal", help="Set the goal to 1 2 3 / 4 5 6 / 7 8 (empty).")
    with right:
        p1, p2 = st.columns(2)
        with p1:
            show_board(state, "normal", "Your puzzle", width=150)
        with p2:
            show_board(game_goal, "goal", "Goal state", width=150)

    # ---------------------------------------------------------------- step 2
    st.markdown(step_header(2, "Choose an action", "Each tab runs a different experiment on your puzzle."), unsafe_allow_html=True)
    view = st.radio("View", TABS, horizontal=True, key="view", label_visibility="collapsed")


    def same_puzzle(result):
        return result is not None and (result.start, result.goal) == (state, goal)


    def results_grid(r):
        st.markdown("#### Results")
        row = st.columns(3)
        row[0].metric("Result", OUTCOME.get(r.outcome, r.outcome), help="Solved, or the reason the search stopped without a solution.")
        row[1].metric("States expanded", f"{r.expanded:,}", help="How many states the algorithm examined. Fewer usually means a smarter search.")
        row[2].metric("States generated", f"{r.generated:,}", help="How many new states were created as candidates.")
        row = st.columns(3)
        row[0].metric("Time", f"{r.seconds * 1000:,.1f} ms", help="How long the search took.")
        row[1].metric("Peak memory", f"{r.peak_kb:,.1f} KB", help="The most memory the search needed at one time.")
        row[2].metric("Solution length", len(r.moves) if r.found else "—", help="Number of moves in the solution found.")


    def bar_chart(df, column, title):
        fig = px.bar(df, x="Algorithm", y=column, title=title, color="Algorithm")
        fig.update_layout(showlegend=False, height=340, margin=dict(t=50, b=10, l=10, r=10))
        return fig


    def tab_play():
        st.caption("Slide the tiles back into place. Race a friend on the same puzzle, or race the AI, which solves its puzzle with A* search.")
        if "game_round" not in st.session_state or st.session_state.get("game_goal") != game_goal:
            st.session_state.game_round = make_round(game_goal)
            st.session_state.game_goal = game_goal
        if st.button("New puzzle", key="game_new", help="Shuffle a new puzzle for the game."):
            st.session_state.game_round = make_round(game_goal)
        play_game(st.session_state.game_round)
        st.caption("The game uses its own puzzle. The goal comes from step 1.")


    def tab_solve():
        st.caption("Run one algorithm and replay its solution one move at a time.")
        c1, c2 = st.columns([3, 1], vertical_alignment="bottom")
        algo = c1.selectbox("Algorithm", ALGORITHMS, key="solve_algorithm")
        run_now = c2.button("Solve puzzle", type="primary", key="solve_button")
        st.caption(INFO[algo])
        if run_now:
            with st.spinner(f"Running {algo}..."):
                st.session_state.solve_result = solve(state, algo, goal, **settings)
        result = st.session_state.get("solve_result")
        if not same_puzzle(result):
            st.info("Press **Solve puzzle** to run the algorithm on your current puzzle.")
            return
        results_grid(result)
        if not result.found:
            st.warning(OUTCOME_HELP.get(result.outcome, result.status))
            return
        st.markdown("#### Step-by-step solution")
        solve_player(result)


    def tab_live():
        st.caption("Watch an algorithm explore the puzzle one state at a time.")
        c1, c2 = st.columns([3, 1], vertical_alignment="bottom")
        algo = c1.selectbox("Algorithm", ALGORITHMS, key="live_algorithm")
        run_now = c2.button("Start search", type="primary", key="live_button")
        if run_now:
            with st.spinner(f"Running {algo}..."):
                st.session_state.live_result = solve(state, algo, goal, **settings)
        result = st.session_state.get("live_result")
        if not same_puzzle(result):
            st.info("Press **Start search** to watch the algorithm explore your puzzle.")
            return
        st.markdown(legend_html(), unsafe_allow_html=True)
        st.write(f"**{result.algorithm}** expanded **{result.expanded:,}** states. Result: {OUTCOME.get(result.outcome, result.outcome)}.")
        if result.expanded > len(result.order):
            st.caption(f"Only the first {len(result.order):,} expansions were recorded.")
        if not result.order:
            st.warning(OUTCOME_HELP.get(result.outcome, result.status))
            return
        live_player(result)


    def tab_compare():
        st.caption("Run all six algorithms on your puzzle and see which one wins on each measure.")
        if st.button("Run all algorithms", type="primary", key="compare_button"):
            results = []
            bar = st.progress(0.0, text="Starting...")
            for k, name in enumerate(ALGORITHMS):
                results.append(solve(state, name, goal, **settings))
                bar.progress((k + 1) / len(ALGORITHMS), text=f"Finished {name}")
            bar.empty()
            st.session_state.compare_results = results
        results = st.session_state.get("compare_results")
        if not results or (results[0].start, results[0].goal) != (state, goal):
            st.info("Press **Run all algorithms** to build the comparison.")
            return
        df = pd.DataFrame([{
            "Algorithm": r.algorithm, "Solved": "Yes" if r.found else "No", "States expanded": r.expanded,
            "States generated": r.generated, "Time (ms)": round(r.seconds * 1000, 2), "Peak memory (KB)": round(r.peak_kb, 1),
            "Solution length": len(r.moves) if r.found else None, "Result": OUTCOME.get(r.outcome, r.outcome),
        } for r in results])
        solved = [r for r in results if r.found]
        if solved:
            st.markdown("#### Winners")
            fastest = min(solved, key=lambda r: r.seconds)
            fewest = min(solved, key=lambda r: r.expanded)
            shortest = min(solved, key=lambda r: len(r.moves))
            c1, c2, c3 = st.columns(3)
            c1.metric("Fastest", fastest.algorithm, f"{fastest.seconds * 1000:,.1f} ms", delta_color="off")
            c2.metric("Fewest states expanded", fewest.algorithm, f"{fewest.expanded:,}", delta_color="off")
            c3.metric("Shortest solution", shortest.algorithm, f"{len(shortest.moves)} moves", delta_color="off")
        st.markdown("#### Comparison table")
        st.dataframe(df, hide_index=True)
        st.markdown("#### Charts")
        c1, c2 = st.columns(2)
        with c1:
            st.plotly_chart(bar_chart(df, "Time (ms)", "Execution time (ms)"))
            st.plotly_chart(bar_chart(df, "Peak memory (KB)", "Peak memory (KB)"))
        with c2:
            st.plotly_chart(bar_chart(df, "States expanded", "States expanded"))
            st.plotly_chart(bar_chart(df, "Solution length", "Solution length (moves)"))


    def tab_race():
        st.caption("Race algorithms on the same puzzle. Every card advances by the same number of states, so you can see which search closes in on the goal fastest.")
        c1, c2 = st.columns([3, 1], vertical_alignment="bottom")
        chosen = c1.multiselect("Algorithms to race", ALGORITHMS, default=ALGORITHMS, key="race_algorithms")
        run_now = c2.button("Start race", type="primary", key="race_button", disabled=not chosen)
        if run_now:
            results = {}
            bar = st.progress(0.0, text="Starting...")
            for k, name in enumerate(chosen):
                results[name] = solve(state, name, goal, **settings)
                bar.progress((k + 1) / len(chosen), text=f"Finished {name}")
            bar.empty()
            st.session_state.race_results = results
        results = st.session_state.get("race_results")
        first = next(iter(results.values()), None) if results else None
        if not first or (first.start, first.goal) != (state, goal):
            st.info("Choose at least one algorithm and press **Start race**.")
            return
        st.markdown(legend_html(), unsafe_allow_html=True)
        race_player(results, OUTCOME)
        st.markdown("#### Final results")
        st.dataframe(pd.DataFrame([{
            "Algorithm": name, "Result": OUTCOME.get(r.outcome, r.outcome), "States expanded": r.expanded,
            "Time (ms)": round(r.seconds * 1000, 2), "Solution length": len(r.moves) if r.found else None,
        } for name, r in results.items()]), hide_index=True)


    def tab_heuristics():
        st.caption("A* estimates the remaining distance with a heuristic. Compare the two heuristics on your puzzle.")
        st.markdown("#### Heuristic values at the start")
        c1, c2 = st.columns(2)
        c1.metric("Manhattan distance", manhattan(state, goal), help="Total distance every tile must travel to reach its goal position.")
        c2.metric("Misplaced tiles", misplaced(state, goal), help="How many numbered tiles are not in their goal position.")
        if st.button("Compare heuristics", type="primary", key="heur_button"):
            st.session_state.heur_results = {
                "Manhattan distance": solve(state, "A* (Manhattan)", goal, **settings),
                "Misplaced tiles": solve(state, "A* (Misplaced Tiles)", goal, **settings),
            }
        results = st.session_state.get("heur_results")
        if not results or (results["Manhattan distance"].start, goal) != (state, goal):
            st.info("Press **Compare heuristics** to run A* with each one.")
            return
        m, t = results["Manhattan distance"], results["Misplaced tiles"]
        if m.expanded < t.expanded:
            st.success(f"**Manhattan distance** explored fewer states here ({m.expanded:,} vs {t.expanded:,}).")
        elif t.expanded < m.expanded:
            st.success(f"**Misplaced tiles** explored fewer states here ({t.expanded:,} vs {m.expanded:,}).")
        else:
            st.info("Both heuristics explored the same number of states for this puzzle.")
        df = pd.DataFrame([{
            "Heuristic": name, "Solved": "Yes" if r.found else "No", "States expanded": r.expanded,
            "States generated": r.generated, "Time (ms)": round(r.seconds * 1000, 2),
            "Solution length": len(r.moves) if r.found else None,
        } for name, r in results.items()])
        st.dataframe(df, hide_index=True)
        fig = px.bar(df, x="Heuristic", y="States expanded", color="Heuristic", title="States expanded by heuristic")
        fig.update_layout(showlegend=False, height=320, margin=dict(t=50, b=10, l=10, r=10))
        st.plotly_chart(fig)
        st.caption("Both heuristics are admissible, so both find a shortest solution. The difference is how many states each expands on the way.")


    # ---------------------------------------------------------------- show the selected tab
    if view != "Play":
        st.markdown(section(view), unsafe_allow_html=True)

    if view == "Play":
        tab_play()
    elif not is_solvable:
        st.info("Fix the puzzle in step 1 to unlock the actions.")
    elif view == "Solve":
        tab_solve()
    elif view == "Live search":
        tab_live()
    elif view == "Compare":
        tab_compare()
    elif view == "Race":
        tab_race()
    else:
        tab_heuristics()
