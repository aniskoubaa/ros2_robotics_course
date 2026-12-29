"""Draw a triangle with the turtle."""
import rclpy
from simple_turtle.mover import Mover


def triangle(turtle, side):
    """Draw three sides, and turn 120 degrees after each side."""
    for _ in range(3):
        turtle.move(side)
        turtle.rotate(120)


def main():
    rclpy.init()
    turtle = Mover()
    triangle(turtle, 4.0)
