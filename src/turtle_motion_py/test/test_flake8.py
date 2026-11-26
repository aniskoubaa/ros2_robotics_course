# ros2_robotics_course — test/test_flake8.py
# Style check (flake8) with the course settings in test/flake8.ini.
# Copyright (c) 2026 Anis Koubaa. Licensed CC BY-NC-SA 4.0.
import os

from ament_flake8.main import main_with_errors
import pytest


@pytest.mark.flake8
@pytest.mark.linter
def test_flake8():
    config = os.path.join(os.path.dirname(__file__), 'flake8.ini')
    rc, errors = main_with_errors(argv=['--config', config])
    assert rc == 0, 'Found %d code style errors / warnings:\n' % len(errors) + '\n'.join(errors)
