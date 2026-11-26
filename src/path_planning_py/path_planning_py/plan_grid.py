# ros2_robotics_course — path_planning_py/plan_grid.py
# Run BFS, Dijkstra and A* on the 6 x 5 grid of lesson 7b and print what each one did.
# Copyright (c) 2026 Anis Koubaa. Licensed CC BY-NC-SA 4.0.
#
#   ros2 run path_planning_py plan_grid                  # the lesson's tie rule: smaller h
#   ros2 run path_planning_py plan_grid --tie fifo       # A* with first-in-first-out ties
#
# Legend: S start, G goal, # wall, * path, o expanded but not on the path.
import argparse

from path_planning_py.grid_search import draw, lesson_grid, plan


def main(args=None):
    parser = argparse.ArgumentParser(description='BFS, Dijkstra and A* on the lesson grid')
    parser.add_argument('--tie', default='smaller_h', choices=['smaller_h', 'fifo'],
                        help='how A* chooses between cells with equal f')
    options = parser.parse_args(args)

    grid = lesson_grid()
    start, goal = (0, 2), (5, 2)
    print(f'Grid {grid.width} x {grid.height}, start {start}, goal {goal}, '
          f'4 neighbours, step cost 1, h = Manhattan, A* tie rule: {options.tie}\n')

    table = []
    for algorithm in ['bfs', 'dijkstra', 'astar']:
        path, cost, expanded = plan(grid, start, goal, algorithm, options.tie)
        print(f'== {algorithm}')
        print(draw(grid, start, goal, path, expanded))
        if algorithm == 'astar':
            print('expansion order: ' + ' '.join(f'({c},{r})' for c, r in expanded))
        print()
        table.append((algorithm, cost, len(expanded)))

    print(f'{"algorithm":<10}{"cost":>6}{"expanded":>10}')
    for algorithm, cost, count in table:
        print(f'{algorithm:<10}{cost:>6}{count:>10}')


if __name__ == '__main__':
    main()
