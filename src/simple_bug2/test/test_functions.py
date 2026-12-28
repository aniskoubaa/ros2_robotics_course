"""Test the functions without ROS and without a robot."""
import pytest
from simple_bug2.behaviors import switch
from simple_bug2.line import can_leave, from_line
from simple_bug2.memory import Hit


def test_from_line():
    assert from_line((0, 0), (3, 0), (1, 2)) == pytest.approx(2.0)
    assert from_line((0, 0), (3, 0), (1, -2)) == pytest.approx(2.0)
    assert from_line((1, 1), (4, 5), (4, 5)) == pytest.approx(0.0)
    assert from_line((0, 0), (3, 4), (3, 0)) == pytest.approx(2.4)


def test_can_leave_needs_all_conditions():
    hit = Hit((0, 0), 3.0)
    assert not can_leave(0.0, 1.0, hit)      # still at the hit point
    hit.update((2, 0))
    assert can_leave(0.0, 1.0, hit)
    assert not can_leave(0.5, 1.0, hit)      # closer, but not on the line
    assert not can_leave(0.0, 4.0, hit)      # on the line, but not closer
    assert not can_leave(0.0, 2.95, hit)     # only noise closer


def test_back_only_after_away():
    hit = Hit((0, 0), 3.0)
    hit.update((0, 0.1))
    assert not hit.back()
    hit.update((0, 1))
    assert not hit.back()
    hit.update((0, 0.1))
    assert hit.back()


def test_switch():
    hit = Hit((0, 0), 3.0)
    assert switch('GO', 3.0, 1.0, 0.0, None) == 'GO'
    assert switch('GO', 3.0, 0.4, 0.0, None) == 'FOLLOW'
    assert switch('FOLLOW', 3.0, 0.4, 0.0, hit) == 'FOLLOW'
    hit.update((2, 2))
    assert switch('FOLLOW', 2.2, 0.4, 2.0, hit) == 'FOLLOW'
    assert switch('FOLLOW', 4.0, 0.4, 0.0, hit) == 'FOLLOW'
    assert switch('FOLLOW', 1.0, 0.4, 0.0, hit) == 'GO'
    hit.update((0, 0.1))
    assert switch('FOLLOW', 3.0, 0.4, 0.1, hit) == 'NO WAY'
    assert switch('NO WAY', 3.0, 0.4, 0.1, hit) == 'NO WAY'
    assert switch('GO', 0.1, 3.0, 0.0, hit) == 'DONE'
