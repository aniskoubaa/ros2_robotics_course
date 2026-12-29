import pytest
from simple_pid import pid
from simple_pid.drone import fly


class Bench:
    """The controller without ROS: only the two functions with a memory."""

    change, add = pid.Pid.change, pid.Pid.add

    def __init__(self):
        self.old_error, self.total = None, 0.0


def flight(kp, ki, kd, seconds=30):
    bench, z, speed, curve = Bench(), 0.0, 0.0, []
    for _ in range(int(seconds / pid.DT)):
        error = pid.GOAL - z
        thrust = pid.limit(kp * error + ki * bench.add(error) + kd * bench.change(error))
        for _ in range(2):
            z, speed = fly(z, speed, thrust)
            curve.append(z)
    return curve


def test_limit():
    assert [pid.limit(u) for u in (-5, 12, 40)] == [0, 12, 30]


def test_change_and_add():
    bench = Bench()
    assert bench.change(4.0) == 0
    assert bench.change(2.0) == pytest.approx(-2.0 / pid.DT)
    assert bench.add(4.0) + bench.add(2.0) == pytest.approx((4 + 6) * pid.DT)


def test_p_swings_and_stays_too_low():
    curve = flight(4, 0, 0)
    assert curve[-1] == pytest.approx(10 - 9.81 / 4, abs=0.01)
    assert max(curve) > 9


def test_d_stops_the_swings():
    curve = flight(4, 0, 3)
    assert curve[-1] == pytest.approx(10 - 9.81 / 4, abs=0.01)
    assert max(curve) < 7.8


def test_i_brings_the_drone_to_the_goal():
    curve = flight(pid.KP, pid.KI, pid.KD)
    assert curve[-1] == pytest.approx(10, abs=0.02)
    assert max(curve) < 10.5
