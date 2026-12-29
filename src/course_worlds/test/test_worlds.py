# ros2_robotics_course — course_worlds/test/test_worlds.py
# The worlds parse, and the bug arena has the geometry the lessons describe.
# Copyright (c) 2026 Anis Koubaa. Licensed CC BY-NC-SA 4.0.

"""The worlds parse, and the bug arena has the geometry the lessons describe."""

import pathlib
import xml.etree.ElementTree as ET

HERE = pathlib.Path(__file__).resolve().parents[1]


def boxes(world):
    """Return {name: (cx, cy, sx, sy)} for every static box of a world."""
    root = ET.parse(HERE / 'worlds' / f'{world}.sdf').getroot()
    out = {}
    for m in root.iter('model'):
        size = m.find('.//collision/geometry/box/size')
        if size is None:
            continue
        cx, cy = map(float, m.find('pose').text.split()[:2])
        sx, sy = map(float, size.text.split()[:2])
        out[m.get('name')] = (cx, cy, sx, sy)
    return out


def test_all_worlds_parse():
    for w in ('bug_arena', 'avoid_arena', 'box_arena', 'spiral_arena', 'comb_arena'):
        assert boxes(w), w


def test_cup_is_open_toward_the_start():
    b = boxes('bug_arena')
    cx, cy, sx, sy = b['cup_back']
    assert cx - sx / 2 == 3.0 and sy == 3.0          # inner face of the back wall at x = 3
    for arm in ('cup_arm_left', 'cup_arm_right'):
        cx, cy, sx, sy = b[arm]
        assert cx - sx / 2 == 1.0                       # the opening at x = 1, toward S
    assert all(not (x - sx / 2 < 0.2 < x + sx / 2 and y - sy / 2 < 0 < y + sy / 2)
               for x, y, sx, sy in b.values())          # nothing on the start


def test_room_is_closed():
    b = boxes('bug_arena')
    walls = [b[f'room_{s}'] for s in ('south', 'north', 'west', 'east')]
    xs = [x for x, y, sx, sy in walls]
    ys = [y for x, y, sx, sy in walls]
    assert min(xs) < 0.0 < max(xs) and min(ys) < 3.2 < max(ys)


def crossings(world, goal_x):
    """Return the walls that the line from (0, 0) to (goal_x, 0) goes through."""
    return [n for n, (x, y, sx, sy) in boxes(world).items()
            if y - sy / 2 < 0 < y + sy / 2 and 0 < x < goal_x]


def test_line_to_the_goal_crosses_the_walls_of_the_lesson():
    assert len(crossings('spiral_arena', 4.7)) == 2     # two parts of the spiral
    assert len(crossings('comb_arena', 7.0)) == 3       # the three teeth
