"""Turn the robot, so that the red ball stays in the middle."""
from geometry_msgs.msg import TwistStamped
import rclpy
from simple_ball.find_ball import draw, FindBall, largest_blob, red_mask


def error_from_center(x, width):
    """Return 1 at the left border, 0 in the middle, -1 at the right."""
    return 1 - 2 * x / width


def turn_speed(error):
    """Return the turn speed: a large error, a fast turn."""
    if abs(error) < 0.05:
        return 0.0
    return 2.0 * error


class FollowBall(FindBall):

    def __init__(self):
        super().__init__()
        self.wheels = self.create_publisher(TwistStamped, 'cmd_vel', 10)

    def on_image(self, msg):
        frame = self.bridge.imgmsg_to_cv2(msg, 'bgr8')
        ball = largest_blob(red_mask(frame))
        speed = 0.0
        if ball:
            draw(frame, ball)
            error = error_from_center(ball[0], msg.width)
            print(f'error {error:.2f}')
            speed = turn_speed(error)
        self.turn(speed)
        self.show(frame, 'bgr8')

    def turn(self, speed):
        msg = TwistStamped()
        msg.header.stamp = self.get_clock().now().to_msg()
        msg.twist.angular.z = speed
        self.wheels.publish(msg)


def main():
    rclpy.init()
    rclpy.spin(FollowBall())
