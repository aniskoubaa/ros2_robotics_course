# ros2_robotics_course — tf2_examples_py/test/test_flake8.py
# Style check (flake8, line length 99). pep257 is not run: lecture code keeps
# short methods without docstrings on purpose.
# Copyright (c) 2026 Anis Koubaa. Licensed CC BY-NC-SA 4.0.
from ament_flake8.main import main_with_errors
import pytest


@pytest.mark.flake8
@pytest.mark.linter
def test_flake8():
    rc, errors = main_with_errors(argv=['--linelength', '99'])
    assert rc == 0, f'{len(errors)} flake8 error(s):\n' + '\n'.join(errors)
