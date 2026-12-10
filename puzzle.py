"""Puzzle constants and rules for the 8-Puzzle Solver (no search algorithms and no Streamlit here)."""

import random

# ---------------------------------------------------------------- constants
GOAL = (1, 2, 3, 4, 5, 6, 7, 8, 0)
DEFAULT_PUZZLE = (1, 2, 3, 4, 0, 6, 7, 5, 8)
ALGORITHMS = ["BFS", "DFS", "DLS", "UCS", "A* (Manhattan)", "A* (Misplaced Tiles)"]
DEPTH_LIMIT, MAX_NODES, MAX_SECONDS, RECORD_LIMIT = 20, 200_000, 30.0, 50_000
TABS = ["Play", "Solve", "Live search", "Compare", "Race", "Heuristics"]
OPPOSITE = {"Up": "Down", "Down": "Up", "Left": "Right", "Right": "Left"}
PACE_MS = {"Easy": 1600, "Medium": 1000, "Hard": 550}
INFO = {
    "BFS": "Explores the puzzle level by level. Always finds a shortest solution, but uses a lot of memory.",
    "DFS": "Goes as deep as possible down one path before backtracking. Uses little memory, but solutions are often very long.",
    "DLS": "Depth-first search with a maximum depth. Fast, but it fails if the depth limit is too small.",
    "UCS": "Always expands the cheapest path first. Every move costs 1 here, so it finds shortest solutions like BFS.",
    "A* (Manhattan)": "Uses each tile's distance from its goal position as a guide. Finds a shortest solution while expanding far fewer states.",
    "A* (Misplaced Tiles)": "Uses the number of tiles out of place as a guide. Finds a shortest solution, usually expanding more states than Manhattan.",
}
OUTCOME = {"solved": "Solved", "limit": "Limit reached", "depth_limit": "Depth limit reached",
           "no_solution": "No solution", "unsolvable": "Unsolvable"}
OUTCOME_HELP = {
    "limit": "The search stopped at the state or time limit in the sidebar before it finished. Raise the limits to let it finish.",
    "depth_limit": "DLS found no solution within the depth limit. Raise the depth limit in the sidebar.",
    "no_solution": "The search finished without reaching the goal.",
    "unsolvable": "This arrangement cannot be solved.",
}



# ---------------------------------------------------------------- puzzle rules
def check(values, goal=None):
    """An error message, or None if the board has 9 values, one 0 and 8 different numbered tiles."""
    tiles = [v for v in values if v]
    if len(values) != 9:
        return "A puzzle needs exactly 9 values."
    if list(values).count(0) != 1:
        return "Use 0 exactly once for the empty tile."
    if any(t < 0 for t in tiles) or len(set(tiles)) != 8:
        return "The 8 numbered tiles must be different positive numbers."
    if goal is not None and sorted(values) != sorted(goal):
        return "The puzzle and the goal state must use the same 8 numbered tiles."
    return None


def inversions(s, goal=GOAL):
    rank = {t: i for i, t in enumerate(v for v in goal if v)}
    seq = [rank[t] for t in s if t]
    return sum(seq[i] > seq[j] for i in range(len(seq)) for j in range(i + 1, len(seq)))


def solvable(s, goal=GOAL):
    return inversions(s, goal) % 2 == 0


def random_solvable(goal=GOAL):
    while True:
        values = list(goal)
        random.shuffle(values)
        board = tuple(values)
        if solvable(board, goal) and board != goal:
            return board
