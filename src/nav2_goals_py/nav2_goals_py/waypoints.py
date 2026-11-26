# ros2_robotics_course — nav2_goals_py/waypoints.py
# A mission of several goals with the Nav2 Simple Commander (lesson 6d).
# Copyright (c) 2026 Anis Koubaa. Licensed CC BY-NC-SA 4.0.
#
#   ros2 run nav2_goals_py waypoints
#
# Run it with the robot at its start pose: it sets the initial pose to (0, 0, 0) itself.
#
# BasicNavigator hides the action client of go_to_goal.py behind simple calls:
#   setInitialPose() -> waitUntilNav2Active() -> followWaypoints() -> isTaskComplete()
# The waypoint follower of Nav2 drives to each pose in turn and reports which ones it missed.
from nav2_goals_py.poses import make_pose
from nav2_simple_commander.robot_navigator import BasicNavigator, TaskResult
import rclpy

# The mission: three poses in the map frame (x, y in metres, yaw in radians). The map was made
# by SLAM, so (0, 0) is where the robot started. The pillars stand 1.1 m apart; the
# waypoints are in the gaps between them.
MISSION = [
    (1.45, -0.05, 0.0),
    (2.55, 1.05, 1.57),
    (3.70, 0.50, 0.0),
]
START = (0.0, 0.0, 0.0)         # where the robot started when the map was made


def main(args=None):
    rclpy.init(args=args)
    nav = BasicNavigator()

    # 1. Where the robot starts (the "2D Pose Estimate" of RViz).
    nav.setInitialPose(make_pose(*START, nav.get_clock().now().to_msg()))
    # 2. Wait until AMCL and every Nav2 server are active.
    nav.waitUntilNav2Active()

    # 3. The waypoints, then the mission.
    poses = [make_pose(x, y, yaw, nav.get_clock().now().to_msg()) for x, y, yaw in MISSION]
    nav.info(f'Following {len(poses)} waypoints')
    nav.followWaypoints(poses)

    # 4. Feedback while the robot drives: which waypoint is it going to?
    current = -1
    while not nav.isTaskComplete():
        feedback = nav.getFeedback()
        if feedback and feedback.current_waypoint != current:
            current = feedback.current_waypoint
            x, y, _ = MISSION[current]
            nav.info(f'Going to waypoint {current + 1} of {len(poses)}: x={x:.2f} y={y:.2f}')

    # 5. The result: SUCCEEDED, CANCELED or FAILED, and the waypoints that were missed.
    result = nav.getResult()
    nav.info(f'Mission result: {result.name}')
    if result != TaskResult.SUCCEEDED:
        nav.info('Check the costmaps in RViz: is a waypoint inside an obstacle?')
    nav.destroy_node()
    rclpy.try_shutdown()


if __name__ == '__main__':
    main()
