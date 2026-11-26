# ros2_robotics_course — path_planning_py/test/test_grid_search.py
# The numbers of lesson 7b, checked: cost 9 for all; 26 / 26 / 13 expansions; 25 with FIFO ties.
# Copyright (c) 2026 Anis Koubaa. Licensed CC BY-NC-SA 4.0.
from path_planning_py.grid_search import astar, bfs, dijkstra, Grid, lesson_grid, manhattan

START, GOAL = (0, 2), (5, 2)


def test_all_three_find_cost_9():
    grid = lesson_grid()
    for search in (bfs, dijkstra, astar):
        path, cost, _ = search(grid, START, GOAL)
        assert cost == 9
        assert path[0] == START and path[-1] == GOAL and len(path) == 10


def test_expansion_counts_of_the_lesson():
    grid = lesson_grid()
    assert len(dijkstra(grid, START, GOAL)[2]) == 26
    assert len(astar(grid, START, GOAL)[2]) == 13
    assert len(astar(grid, START, GOAL, tie='fifo')[2]) == 25


def test_astar_expansion_order_of_the_lesson():
    order = [(0, 2), (1, 2), (1, 3), (2, 3), (3, 3), (3, 2), (1, 1), (0, 3), (0, 1),
             (3, 1), (4, 1), (5, 1), (5, 2)]
    assert astar(lesson_grid(), START, GOAL)[2] == order


def test_path_never_enters_a_wall():
    grid = lesson_grid()
    path, _, _ = astar(grid, START, GOAL)
    assert not set(path) & grid.walls
    for a, b in zip(path, path[1:]):
        assert manhattan(a, b) == 1


def test_no_path():
    grid = Grid(3, 1, walls=[(1, 0)])
    path, cost, _ = astar(grid, (0, 0), (2, 0))
    assert path == [] and cost is None
