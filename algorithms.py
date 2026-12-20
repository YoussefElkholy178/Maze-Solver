from collections import deque
import heapq
import itertools
import sys

sys.setrecursionlimit(5000)  # IDA* is recursive


def neighbors(position, rows, cols, walls):
    r, c = position
    for nr, nc in ((r - 1, c), (r + 1, c), (r, c - 1), (r, c + 1)):
        nxt = (nr, nc)
        if 0 <= nr < rows and 0 <= nc < cols and nxt not in walls:
            yield nxt


def manhattan(a, b):
    return abs(a[0] - b[0]) + abs(a[1] - b[1])


def reconstruct_path(parent, goal):
    path = [goal]
    while path[-1] in parent:
        path.append(parent[path[-1]])
    path.reverse()
    return path


def bfs(rows, cols, walls, start, goal):
    queue = deque([start])
    parent = {}
    visited = {start}
    explored = []

    while queue:
        current = queue.popleft()
        explored.append(current)

        if current == goal:
            return {"path": reconstruct_path(parent, goal), "explored": explored,
                    "expanded_nodes": len(explored)}

        for nxt in neighbors(current, rows, cols, walls):
            if nxt not in visited:
                visited.add(nxt)
                parent[nxt] = current
                queue.append(nxt)

    return {"path": None, "explored": explored, "expanded_nodes": len(explored),
            "message": "BFS could not reach the goal."}


def astar(rows, cols, walls, start, goal):
    counter = itertools.count()
    frontier = [(manhattan(start, goal), 0, next(counter), start)]
    parent = {}
    g_score = {start: 0}
    closed = set()
    explored = []

    while frontier:
        _, current_g, _, current = heapq.heappop(frontier)
        if current in closed:
            continue
        closed.add(current)
        explored.append(current)

        if current == goal:
            return {"path": reconstruct_path(parent, goal), "explored": explored,
                    "expanded_nodes": len(explored)}

        for nxt in neighbors(current, rows, cols, walls):
            tentative_g = current_g + 1
            if tentative_g < g_score.get(nxt, float("inf")):
                g_score[nxt] = tentative_g
                parent[nxt] = current
                f_score = tentative_g + manhattan(nxt, goal)
                heapq.heappush(frontier, (f_score, tentative_g, next(counter), nxt))

    return {"path": None, "explored": explored, "expanded_nodes": len(explored),
            "message": "A* could not reach the goal."}


def ida_star(rows, cols, walls, start, goal):
    threshold = manhattan(start, goal)
    explored = []

    while True:
        next_threshold = float("inf")
        best_g = {}          # cheapest g seen for each cell in this iteration
        path = [start]
        found = None

        def search(g):
            nonlocal next_threshold, found
            current = path[-1]
            f = g + manhattan(current, goal)

            if f > threshold:
                next_threshold = min(next_threshold, f)
                return False
            # Skip cells already reached by an equal or cheaper route.
            # This also prevents cycles, so the search always terminates.
            if g >= best_g.get(current, float("inf")):
                return False
            best_g[current] = g
            explored.append(current)

            if current == goal:
                found = list(path)
                return True

            for nxt in sorted(neighbors(current, rows, cols, walls),
                              key=lambda p: manhattan(p, goal)):
                path.append(nxt)
                if search(g + 1):
                    return True
                path.pop()
            return False

        if search(0):
            return {"path": found, "explored": explored,
                    "expanded_nodes": len(explored)}

        if next_threshold == float("inf"):
            return {"path": None, "explored": explored,
                    "expanded_nodes": len(explored),
                    "message": "IDA* could not reach the goal."}

        threshold = next_threshold


def hill_climbing(rows, cols, walls, start, goal):
    """Greedy local search: always move to the neighbor closest to the goal,
    and stop if no neighbor is closer than the current cell."""
    current = start
    path = [start]
    explored = [start]

    while current != goal:
        candidates = list(neighbors(current, rows, cols, walls))
        if not candidates:
            return {"path": None, "explored": explored,
                    "expanded_nodes": len(explored),
                    "message": "Hill Climbing got stuck (dead end)."}

        best = min(candidates, key=lambda p: manhattan(p, goal))
        if manhattan(best, goal) >= manhattan(current, goal):
            return {"path": None, "explored": explored,
                    "expanded_nodes": len(explored),
                    "message": "Hill Climbing got stuck in a local minimum "
                               "(no neighbor is closer to the goal)."}

        current = best
        path.append(current)
        explored.append(current)

    return {"path": path, "explored": explored,
            "expanded_nodes": len(explored)}


def solve(algorithm, rows, cols, walls, start, goal):
    if start in walls or goal in walls:
        return {"path": None, "explored": [], "expanded_nodes": 0,
                "message": "Start or Goal is blocked by a wall."}

    algorithms = {
        "BFS": bfs,
        "A*": astar,
        "IDA*": ida_star,
        "Hill Climbing": hill_climbing,
    }
    return algorithms[algorithm](rows, cols, walls, start, goal)
