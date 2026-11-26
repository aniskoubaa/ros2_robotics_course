# ros2_robotics_course — ros2_basics_py/test/test_flake8.py
# Style check of every Python file in the package (ament_flake8).
# Copyright (c) 2026 Anis Koubaa. Licensed CC BY-NC-SA 4.0.
#
# The ament copyright and pep257 checks are not used: the course licence
# (CC BY-NC-SA 4.0) is not one ament_copyright knows, and pep257 would ask
# for a docstring on every method, which the lecture style does not use.
from ament_flake8.main import main_with_errors
import pytest


@pytest.mark.flake8
@pytest.mark.linter
def test_flake8():
    rc, errors = main_with_errors(argv=[])
    assert rc == 0, \
        'Found %d code style errors / warnings:\n' % len(errors) + \
        '\n'.join(errors)
