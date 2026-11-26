"""Module 7 lab: write BFS, Dijkstra and A* on the grid of lesson 7b.

Run:  python3 grid_search.py
Fill in the TODOs. The expected output (lesson 7b, tie rule "equal f ->
smaller h first") is:
    bfs        cost 9  expanded 26
    dijkstra   cost 9  expanded 26
    astar      cost 9  expanded 13
Compare with:  ros2 run c3_grid_planners plan_demo
"""

from collections import deque
import heapq

# Top row first; '#' = wall. Cell (col, row) counts from the BOTTOM left.
ROWS = ['......', '....#.', '..#.#.', '..#...', '......']
W, H = 6, 5
START, GOAL = (0, 2), (5, 2)
MOVES = ((1, 0), (-1, 0), (0, 1), (0, -1))   # right, left, up, down (lesson 7b)


def free(c, r):
    return 0 <= c < W and 0 <= r < H and ROWS[H - 1 - r][c] != '#'


def neighbours(cell):
    for dx, dy in MOVES:
        if free(cell[0] + dx, cell[1] + dy):
            yield (cell[0] + dx, cell[1] + dy)


def manhattan(a, b):
    # TODO 1: |dx| + |dy|
    raise NotImplementedError('TODO 1')


def bfs(start, goal):
    """Return (cost, expanded) with a first-in, first-out queue."""
    seen, queue, steps, expanded = {start}, deque([start]), {start: 0}, 0
    while queue:
        n = queue.popleft()
        expanded += 1
        if n == goal:
            return steps[n], expanded
        for m in neighbours(n):
            if m not in seen:
                # TODO 2: mark m seen, steps[m] = steps[n] + 1, append m to the queue
                pass
    return None, expanded


def best_first(start, goal, use_h):
    """Dijkstra (use_h False) or A* (use_h True). Return (cost, expanded)."""
    h = (lambda c: manhattan(c, goal)) if use_h else (lambda c: 0)
    g, closed, counter, expanded = {start: 0}, set(), 0, 0
    heap = [(h(start), h(start), counter, start)]   # (f, h, insertion order, cell)
    while heap:
        _, _, _, n = heapq.heappop(heap)
        if n in closed:
            continue
        closed.add(n)
        expanded += 1
        if n == goal:
            return g[n], expanded
        for m in neighbours(n):
            new_g = g[n] + 1
            if m not in closed and new_g < g.get(m, float('inf')):
                g[m] = new_g
                counter += 1
                # TODO 3: push (f, h, counter, m) with f = new_g + h(m).
                #         The tuple order IS the tie rule: equal f -> smaller h first.
    return None, expanded


if __name__ == '__main__':
    for name, run in (('bfs', lambda: bfs(START, GOAL)),
                      ('dijkstra', lambda: best_first(START, GOAL, False)),
                      ('astar', lambda: best_first(START, GOAL, True))):
        cost, expanded = run()
        print(f'{name:<10} cost {cost}  expanded {expanded}')
