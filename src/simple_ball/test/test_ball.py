import cv2
import numpy as np
import pytest
from simple_ball.find_ball import draw, largest_blob, red_mask
from simple_ball.follow_ball import error_from_center, turn_speed


def picture(balls):
    frame = np.full((480, 640, 3), 200, np.uint8)
    for x, y, radius, color in balls:
        cv2.circle(frame, (x, y), radius, color, -1)
    return frame


@pytest.mark.parametrize('red', [(0, 0, 230), (0, 15, 230), (15, 0, 230)])
def test_red_at_both_ends_of_the_hue(red):
    assert red_mask(picture([(200, 100, 40, red)]))[100, 200] == 255


def test_green_and_grey_are_black():
    assert red_mask(picture([(200, 100, 40, (0, 200, 0))])).max() == 0


def test_the_large_ball_wins():
    mask = red_mask(picture([(500, 300, 8, (0, 0, 230)), (200, 100, 40, (0, 0, 230))]))
    assert largest_blob(mask) == pytest.approx((200, 100, 40), abs=1)


def test_no_ball():
    assert largest_blob(red_mask(picture([]))) is None


def test_draw_changes_the_picture():
    frame = picture([])
    draw(frame, (200, 100, 40))
    assert tuple(frame[100, 200]) == (0, 255, 255)


def test_error_and_speed():
    assert [error_from_center(x, 640) for x in (0, 320, 640)] == [1, 0, -1]
    assert turn_speed(0.5) > 0 > turn_speed(-0.5)
    assert turn_speed(0.02) == 0
