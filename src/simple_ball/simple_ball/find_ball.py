"""Find the red ball in the camera image."""
import cv2
from cv_bridge import CvBridge
import rclpy
from rclpy.node import Node
from rclpy.qos import qos_profile_sensor_data
from sensor_msgs.msg import Image


def red_mask(frame):
    """Return an image: red pixels are white, the others black."""
    hsv = cv2.cvtColor(frame, cv2.COLOR_BGR2HSV)
    low = cv2.inRange(hsv, (0, 120, 70), (10, 255, 255))
    high = cv2.inRange(hsv, (170, 120, 70), (179, 255, 255))
    return low | high


def largest_blob(mask):
    """Return x, y and the radius of the largest white region."""
    regions, _ = cv2.findContours(
        mask, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)
    if not regions:
        return None
    (x, y), radius = cv2.minEnclosingCircle(
        max(regions, key=cv2.contourArea))
    return int(x), int(y), int(radius)


def draw(frame, ball):
    """Draw a yellow circle around the ball."""
    x, y, radius = ball
    cv2.circle(frame, (x, y), radius, (0, 255, 255), 5)
    cv2.circle(frame, (x, y), 6, (0, 255, 255), -1)


class FindBall(Node):

    def __init__(self):
        super().__init__('find_ball')
        self.bridge = CvBridge()
        self.publisher = self.create_publisher(Image, 'result', 10)
        self.create_subscription(
            Image, 'camera/image_raw', self.on_image,
            qos_profile_sensor_data)

    def on_image(self, msg):
        frame = self.bridge.imgmsg_to_cv2(msg, 'bgr8')
        ball = largest_blob(red_mask(frame))
        if ball:
            draw(frame, ball)
        self.show(frame, 'bgr8')

    def show(self, image, encoding):
        self.publisher.publish(
            self.bridge.cv2_to_imgmsg(image, encoding))


def main():
    rclpy.init()
    rclpy.spin(FindBall())
