# ros2_robotics_course — path_planning_py/test/test_flake8.py
# Copyright (c) 2026 Anis Koubaa. Licensed CC BY-NC-SA 4.0.
from ament_flake8.main import main_with_errors
import pytest


@pytest.mark.flake8
@pytest.mark.linter
def test_flake8():
    rc, errors = main_with_errors(argv=[])
    assert rc == 0, f'Found {len(errors)} code style errors / warnings:\n' + '\n'.join(errors)
