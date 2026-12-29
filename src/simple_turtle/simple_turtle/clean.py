"""Clean the floor in lanes."""
import rclpy
from simple_turtle.mover import Mover
from turtlesim.srv import SetPen


def to_corner(turtle):
    """Drive to the corner (1, 1), and look to the right."""
    pose = turtle.new_pose()
    turtle.rotate(90, -0.5)
    turtle.move(pose.y - 1.0)
    turtle.rotate(90, -0.5)
    turtle.move(pose.x - 1.0)
    turtle.rotate(180)


def next_lane(turtle, width, speed):
    """Turn, drive to the next lane, and turn again."""
    turtle.rotate(90, speed)
    turtle.move(width)
    turtle.rotate(90, speed)


def brush(turtle, width):
    """Paint white, with this width in meters."""
    client = turtle.create_client(SetPen, 'turtle1/set_pen')
    client.wait_for_service()
    pen = SetPen.Request(r=255, g=255, b=255, width=round(45 * width))
    rclpy.spin_until_future_complete(turtle, client.call_async(pen))


def clean(turtle, lanes, width):
    """Drive the lanes: left turns and right turns, one after the other."""
    speed = 0.5
    for _ in range(lanes - 1):
        turtle.move(9.0)
        next_lane(turtle, width, speed)
        speed = -speed
    turtle.move(9.0)


def main():
    rclpy.init()
    turtle = Mover()
    to_corner(turtle)
    brush(turtle, 1.0)
    clean(turtle, 12, 0.9)
