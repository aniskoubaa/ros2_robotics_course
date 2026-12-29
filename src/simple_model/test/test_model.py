import math

import pytest
from simple_model.model import acceleration, DT, FORCE, FRICTION, run, step


def test_acceleration():
    assert acceleration(0.0, 20) == pytest.approx(0.5)
    assert acceleration(0.5, 20) == pytest.approx(0.25)
    assert acceleration(1.0, 20) == pytest.approx(0.0)


def test_one_step():
    assert step(0.0, 0.0, 20) == pytest.approx((0.05, 0.005))


@pytest.mark.parametrize('mass', [20, 40])
def test_near_the_exact_formula(mass):
    times, speeds = run(mass, 10)
    assert len(times) == len(speeds) == round(10 / DT) + 1
    for t, v in zip(times, speeds):
        exact = FORCE / FRICTION * (1 - math.exp(-FRICTION / mass * t))
        assert v == pytest.approx(exact, abs=0.011)
