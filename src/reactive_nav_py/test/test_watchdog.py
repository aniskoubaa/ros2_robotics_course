# ros2_robotics_course — reactive_nav_py/test/test_watchdog.py
# No scan, no motion: the 0.5 s rule with a fake clock.
# Copyright (c) 2026 Anis Koubaa. Licensed CC BY-NC-SA 4.0.

"""No scan, no motion: the 0.5 s rule with a fake clock."""

from reactive_nav_py.watchdog import SCAN_TIMEOUT, Watchdog


class FakeClock:

    def __init__(self):
        self.t = 100.0

    def __call__(self):
        return self.t


def test_stale_before_the_first_scan():
    w = Watchdog(clock=FakeClock())
    assert w.stale()
    assert w.age() is None


def test_timeout_boundaries():
    clock = FakeClock()
    w = Watchdog(SCAN_TIMEOUT, clock)
    w.fed()
    for dt, stale in ((0.0, False), (0.49, False), (0.50, False), (0.51, True), (2.0, True)):
        clock.t = 100.0 + dt
        assert w.stale() is stale, dt


def test_a_new_scan_clears_staleness():
    clock = FakeClock()
    w = Watchdog(0.5, clock)
    w.fed()
    clock.t += 1.0
    assert w.stale()
    w.fed()
    assert not w.stale()
