# ros2_robotics_course — path_planning_py/grid_search.py
# BFS, Dijkstra and A* on a grid of cells (lesson 7b). Plain Python, no ROS.
# Copyright (c) 2026 Anis Koubaa. Licensed CC BY-NC-SA 4.0.
#
# The grid is a graph: every free cell is a node, joined to its 4 side neighbours
# by an edge of cost 1. The three searches differ only in WHICH waiting cell they
# expand next:
#   BFS       the oldest one                   (a queue: first in, first out)
#   Dijkstra  the smallest g = cost so far     (a priority queue)
#   A*        the smallest f = g + h           (h = Manhattan distance to the goal)
# Tie rule of A* (lesson 7b): equal f -> the cell with the smaller h first.
# A cell is "expanded" when it comes out of the queue and its neighbours are examined.
from collections import deque
import heapq

# The 4 neighbours, in the order of the lesson: right, left, up, down.
MOVES = [(1, 0), (-1, 0), (0, 1), (0, -1)]


class Grid:
    """A grid of cells. A cell is (column, row); row 0 is the bottom row."""

    def __init__(self, width, height, walls):
        self.width = width
        self.height = height
        self.walls = set(walls)

    def is_free(self, cell):
        c, r = cell
        return 0 <= c < self.width and 0 <= r < self.height and cell not in self.walls

    def neighbours(self, cell):
        for dc, dr in MOVES:
            nxt = (cell[0] + dc, cell[1] + dr)
            if self.is_free(nxt):
                yield nxt


def lesson_grid():
    """Return the 6 x 5 grid of lesson 7b: four wall cells, start (0, 2), goal (5, 2)."""
    return Grid(6, 5, walls=[(2, 1), (2, 2), (4, 2), (4, 3)])


def manhattan(a, b):
    """|dx| + |dy|: never more than the true cost with 4 neighbours of cost 1."""
    return abs(a[0] - b[0]) + abs(a[1] - b[1])


def follow_parents(parent, goal):
    """Walk back from the goal to the start: the path, start first."""
    path = [goal]
    while parent[path[-1]] is not None:
        path.append(parent[path[-1]])
    path.reverse()
    return path


def bfs(grid, start, goal):
    """Breadth-first search: the path with the fewest steps."""
    parent = {start: None}
    queue = deque([start])
    expanded = []
    while queue:
        n = queue.popleft()                    # the oldest waiting cell
        expanded.append(n)
        if n == goal:
            path = follow_parents(parent, goal)
            return path, len(path) - 1, expanded
        for m in grid.neighbours(n):
            if m not in parent:                # first visit = fewest steps
                parent[m] = n
                queue.append(m)
    return [], None, expanded


def best_first(grid, start, goal, use_h, tie='smaller_h'):
    """
    Dijkstra (use_h=False) or A* (use_h=True), as the pseudocode of lesson 7b.

    The queue holds (f, tie-breaker, cell). Python's heapq always pops the smallest.
      tie='smaller_h': equal f -> smaller h first, then the oldest
      tie='fifo':      equal f -> the oldest first
    """
    def h(cell):
        return manhattan(cell, goal) if use_h else 0

    g = {start: 0}
    parent = {start: None}
    done = set()
    order = 0                                  # counts insertions: older = smaller
    queue = [(h(start), h(start), order, start)]
    expanded = []
    while queue:
        f, hn, _, n = heapq.heappop(queue)     # line 3: smallest f (and the tie rule)
        if n in done:                          # an old entry of a cell already expanded
            continue
        done.add(n)
        expanded.append(n)
        if n == goal:                          # line 4: the goal came out: stop
            return follow_parents(parent, goal), g[goal], expanded
        for m in grid.neighbours(n):           # line 5
            new_g = g[n] + 1                   # every step costs 1
            if m not in done and new_g < g.get(m, float('inf')):    # line 6
                g[m] = new_g                   # line 7
                parent[m] = n                  # line 8
                order += 1
                key = h(m) if tie == 'smaller_h' else 0
                heapq.heappush(queue, (new_g + h(m), key, order, m))
    return [], None, expanded                  # line 9: no path


def dijkstra(grid, start, goal):
    """Plan with Dijkstra: expand the smallest cost so far g."""
    return best_first(grid, start, goal, use_h=False, tie='fifo')


def astar(grid, start, goal, tie='smaller_h'):
    """Plan with A*: expand the smallest f = g + h."""
    return best_first(grid, start, goal, use_h=True, tie=tie)


def plan(grid, start, goal, algorithm, tie='smaller_h'):
    """Run 'bfs', 'dijkstra' or 'astar' and return (path, cost, expanded cells)."""
    if algorithm == 'bfs':
        return bfs(grid, start, goal)
    if algorithm == 'dijkstra':
        return dijkstra(grid, start, goal)
    if algorithm == 'astar':
        return astar(grid, start, goal, tie)
    raise ValueError(f'unknown algorithm {algorithm!r}: use bfs, dijkstra or astar')


def draw(grid, start, goal, path=(), expanded=()):
    """Return the grid as text, top row first: # wall, S start, G goal, * path, o expanded."""
    path, expanded = set(path), set(expanded)
    lines = []
    for r in reversed(range(grid.height)):
        row = []
        for c in range(grid.width):
            cell = (c, r)
            if cell == start:
                row.append('S')
            elif cell == goal:
                row.append('G')
            elif cell in grid.walls:
                row.append('#')
            elif cell in path:
                row.append('*')
            elif cell in expanded:
                row.append('o')
            else:
                row.append('.')
        lines.append(f'{r} ' + ' '.join(row))
    lines.append('  ' + ' '.join(str(c % 10) for c in range(grid.width)))
    return '\n'.join(lines)
