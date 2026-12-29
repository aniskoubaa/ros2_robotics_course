"""Test the two functions of the filter, without ROS."""
import random

import pytest
from simple_kalman import filter as module
from simple_kalman.filter import predict, update


def drive(ice, seed=5):
    """Drive the road of road.py, and return the errors and the doubts."""
    rand = random.Random(seed)
    x, P, true = 0.0, 0.1, 0.0
    errors, doubts = [], []
    for step in range(60):
        true += 0.0 if ice and 40 <= step < 44 else 0.5
        x, P = predict(x, P, 0.515)
        gps = true + rand.gauss(0.0, 0.3 ** 0.5)
        if not 20 <= step < 30:
            x, P = update(x, P, gps)
        errors.append(x - true)
        doubts.append(P)
    return errors, doubts


def test_the_numbers_of_the_lecture():
    assert update(10.0, 0.1, 10.6) == pytest.approx((10.15, 0.075))
    assert predict(10.15, 0.075, 0.5) == pytest.approx((10.65, 0.095))


def test_the_doubt_grows_in_the_tunnel_and_shrinks_after_it():
    _, doubts = drive(ice=False)
    assert doubts[19] == pytest.approx(0.068, abs=0.001)
    assert doubts[29] == pytest.approx(0.268, abs=0.001)
    assert doubts[30] == pytest.approx(0.147, abs=0.001)


def test_a_filter_without_doubt_stays_wrong_after_the_ice(monkeypatch):
    good, _ = drive(ice=True)
    monkeypatch.setattr(module, 'Q', 0.0)
    bad, doubts = drive(ice=True)
    assert doubts[-1] < 0.01
    assert abs(good[-1]) < 0.4
    assert bad[-1] > 1.0
