import math
from types import SimpleNamespace

import pytest
from simple_bag.smallest import Smallest


def scan(*ranges):
    return SimpleNamespace(ranges=ranges, range_min=0.12, range_max=3.5)


def test_the_smallest_distance_of_all_scans():
    node = SimpleNamespace(smallest=math.inf)
    for one in (scan(2.0, 0.9), scan(0.4, 1.0), scan(3.0, 0.0), scan(math.inf, math.nan)):
        Smallest.on_scan(node, one)
    assert node.smallest == pytest.approx(0.4)
