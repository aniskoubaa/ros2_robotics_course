# path_planning_py — BFS, Dijkstra and A* on a grid

Course 3, module 7 (lessons 7a–7c).

| Executable / launch | What it does |
|---|---|
| `plan_grid` (`--tie fifo`) | the 6 × 5 grid of lesson 7b: draws each search (path `*`, expanded `o`), prints the A* expansion order and a table |
| `launch/map_only.launch.py` | `map_server` + lifecycle manager + RViz (`rviz/planners.rviz`): the saved map, no robot |
| `grid_planner` (`-p algorithm:=bfs|dijkstra|astar`, `goal_x`, `goal_y`, `inflation`) | the same search on `/map`: walls = occupied + unknown + inflation; publishes `/plan_<algorithm>` (Path) and `/expanded_<algorithm>` (OccupancyGrid, costmap colours) |

`grid_search.py` follows the pseudocode of lesson 7b line by line; 4 neighbours in the order
right, left, up, down; step cost 1; h = Manhattan; A* tie rule "equal f → smaller h first".

## Measured (2026-11-03)

Lesson grid (walls (2,1) (2,2) (4,2) (4,3), start (0,2), goal (5,2)) — the numbers of the slides:

| algorithm | cost | expanded |
|---|---|---|
| BFS | 9 | 26 |
| Dijkstra | 9 | 26 |
| A* (smaller h) | 9 | 13, order (0,2) (1,2) (1,3) (2,3) (3,3) (3,2) (1,1) (0,3) (0,1) (3,1) (4,1) (5,1) (5,2) |
| A* (FIFO ties) | 9 | 25 |

TurtleBot3 world map (124 × 115 cells, inflation 0.15 m → 4762 free cells), start (0, 0),
goal (3.7, 0.5): Dijkstra and A* both 84 cells = 4.20 m; Dijkstra expands 4468 cells, A* 85.
