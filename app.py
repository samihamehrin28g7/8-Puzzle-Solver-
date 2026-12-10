"""AI-Based 8-Puzzle Solver with Search Algorithm Visualization and Performance Comparison.

This file holds the search algorithms (BFS, DFS, DLS, UCS, A*) and the heuristics.
puzzle.py has the constants and puzzle rules, ui.py the Streamlit screens, design.py the look.

Setup:  pip install -r requirements.txt   (streamlit, plotly, pandas)
Run:    streamlit run app.py
"""

import heapq
import time
import tracemalloc
from collections import deque
from itertools import count
from types import SimpleNamespace

import streamlit as st

from design import splash_html
from puzzle import DEPTH_LIMIT, GOAL, MAX_NODES, MAX_SECONDS, RECORD_LIMIT, solvable

st.set_page_config(page_title="8-Puzzle Solver", page_icon="🧩", layout="wide")

# The loading screen goes first so it shows while the heavy libraries (pandas, plotly) load in ui.py
splash = st.empty()
if not st.session_state.get("booted"):
    splash.markdown(splash_html(), unsafe_allow_html=True)


# ---------------------------------------------------------------- search algorithms
def neighbors(s):
    """Legal moves as (direction, board). The direction is the way the blank moves."""
    b = s.index(0)
    r, c = divmod(b, 3)
    out = []
    for name, dr, dc in (("Up", -1, 0), ("Down", 1, 0), ("Left", 0, -1), ("Right", 0, 1)):
        nr, nc = r + dr, c + dc
        if 0 <= nr < 3 and 0 <= nc < 3:
            t, board = nr * 3 + nc, list(s)
            board[b], board[t] = board[t], board[b]
            out.append((name, tuple(board)))
    return out


def manhattan(s, goal):
    where = {t: i for i, t in enumerate(goal)}
    return sum(abs(i // 3 - where[t] // 3) + abs(i % 3 - where[t] % 3) for i, t in enumerate(s) if t)


def misplaced(s, goal):
    return sum(1 for t, g in zip(s, goal) if t and t != g)


class Stop(Exception):
    def __init__(self, message, outcome="limit"):
        super().__init__(message)
        self.outcome = outcome


def run(start, algo, goal, depth_limit, max_nodes, max_seconds, record):
    parent = {start: None}  # board -> (previous board, move)
    stats = {"expanded": 0, "generated": 0}
    order = []
    began = time.perf_counter()

    def expand(s):
        stats["expanded"] += 1
        if record and len(order) < RECORD_LIMIT:
            order.append(s)
        if stats["expanded"] > max_nodes:
            raise Stop(f"Stopped: node limit of {max_nodes:,} reached")
        if time.perf_counter() - began > max_seconds:
            raise Stop(f"Stopped: time limit of {max_seconds:.0f} s reached")

    def visit(prev, move, nxt):
        parent[nxt] = (prev, move)
        stats["generated"] += 1

    def trace(s):
        path, moves = [s], []
        while parent[s] is not None:
            s, move = parent[s]
            path.append(s)
            moves.append(move)
        return path[::-1], moves[::-1]

    def queue_search():  # BFS: oldest first. DFS: newest first.
        frontier = deque([start])
        while frontier:
            s = frontier.popleft() if algo == "BFS" else frontier.pop()
            expand(s)
            if s == goal:
                return trace(s)
            for move, nxt in neighbors(s):
                if nxt not in parent:
                    visit(s, move, nxt)
                    frontier.append(nxt)
        raise Stop("Search space exhausted, no solution found", "no_solution")

    def depth_search():  # DLS
        best, stack, cut = {start: 0}, [(start, 0)], False
        while stack:
            s, depth = stack.pop()
            if depth > best[s]:
                continue
            if s == goal:
                return trace(s)
            if depth >= depth_limit:
                cut = True
                continue
            expand(s)
            for move, nxt in neighbors(s):
                if nxt not in best or depth + 1 < best[nxt]:
                    best[nxt] = depth + 1
                    visit(s, move, nxt)
                    stack.append((nxt, depth + 1))
        if cut:
            raise Stop(f"No solution within depth limit {depth_limit}", "depth_limit")
        raise Stop("Search space exhausted, no solution found", "no_solution")

    def best_first(h):  # A*. UCS is the same search with h = 0.
        tie = count()
        h0 = h(start)
        heap, cost, closed = [(h0, h0, next(tie), 0, start)], {start: 0}, set()
        while heap:
            _, _, _, g, s = heapq.heappop(heap)
            if s in closed:
                continue
            closed.add(s)
            expand(s)
            if s == goal:
                return trace(s)
            for move, nxt in neighbors(s):
                if nxt in closed or (nxt in cost and g + 1 >= cost[nxt]):
                    continue
                cost[nxt] = g + 1
                visit(s, move, nxt)
                hn = h(nxt)
                heapq.heappush(heap, (g + 1 + hn, hn, next(tie), g + 1, nxt))
        raise Stop("Search space exhausted, no solution found", "no_solution")

    heuristics = {"UCS": lambda s: 0, "A* (Manhattan)": lambda s: manhattan(s, goal),
                  "A* (Misplaced Tiles)": lambda s: misplaced(s, goal)}
    try:
        if algo == "DLS":
            path, moves = depth_search()
        elif algo in heuristics:
            path, moves = best_first(heuristics[algo])
        else:
            path, moves = queue_search()
        found, status, outcome = True, "Solved", "solved"
    except Stop as stop:
        path, moves, found, status, outcome = [], [], False, str(stop), stop.outcome
    return SimpleNamespace(algorithm=algo, start=start, goal=goal, found=found, status=status, outcome=outcome,
                           path=path, moves=moves, expanded=stats["expanded"], generated=stats["generated"],
                           seconds=time.perf_counter() - began, order=order)


def solve(start, algo, goal=GOAL, depth_limit=DEPTH_LIMIT, max_nodes=MAX_NODES, max_seconds=MAX_SECONDS):
    """One algorithm with every measurement. Peak memory comes from a second, traced run."""
    start, goal = tuple(start), tuple(goal)
    if not solvable(start, goal):
        return SimpleNamespace(algorithm=algo, start=start, goal=goal, found=False,
                               status="Unsolvable configuration: no solution exists", outcome="unsolvable",
                               path=[], moves=[], expanded=0, generated=0, seconds=0.0, peak_kb=0.0, order=[])
    args = (start, algo, goal, depth_limit, max_nodes, max_seconds)
    result = run(*args, record=True)
    was_tracing = tracemalloc.is_tracing()
    if not was_tracing:
        tracemalloc.start()
    try:
        tracemalloc.reset_peak()
        before, _ = tracemalloc.get_traced_memory()
        run(*args, record=False)
        _, peak = tracemalloc.get_traced_memory()
    finally:
        if not was_tracing:
            tracemalloc.stop()
    result.peak_kb = max(peak - before, 0) / 1024
    return result


# ---------------------------------------------------------------- draw the page
import ui  # noqa: E402

ui.main(splash, solve, run, manhattan, misplaced)
