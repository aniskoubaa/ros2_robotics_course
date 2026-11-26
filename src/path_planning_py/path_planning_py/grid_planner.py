# ros2_robotics_course — path_planning_py/grid_planner.py
# Plan on the real map (/map) with BFS, Dijkstra or A*, and show the result in RViz.
# Copyright (c) 2026 Anis Koubaa. Licensed CC BY-NC-SA 4.0.
#
#   ros2 run path_planning_py grid_planner --ros-args -p algorithm:=astar
#   ros2 run path_planning_py grid_planner --ros-args -p algorithm:=dijkstra -p goal_x:=3.7
#
# The same search as plan_grid, on thousands of cells instead of 30 (lessons 7a and 7b):
#   1. /map arrives (an OccupancyGrid from map_server or SLAM)
#   2. occupied cells, unknown cells, and free cells closer than `inflation` m to them
#      become walls: the inflation of the costmap, in its simplest form
#   3. the search runs from (start_x, start_y) to (goal_x, goal_y), in metres, map frame
#   4. it publishes the path on /plan_<algorithm>  (nav_msgs/Path: add it in RViz)
#      and the expanded cells on /expanded_<algorithm> (add it as a Map, colour scheme costmap)
import math
import time

from geometry_msgs.msg import PoseStamped
from nav_msgs.msg import OccupancyGrid, Path
from path_planning_py.grid_search import Grid, plan
import rclpy
from rclpy.executors import ExternalShutdownException
from rclpy.node import Node
from rclpy.qos import DurabilityPolicy, QoSProfile


def walls_from_map(msg, inflation_m):
    """Return the wall cells of a map: occupied (>= 50) or unknown (-1), then inflated."""
    width = msg.info.width
    blocked = [(i % width, i // width) for i, v in enumerate(msg.data) if v >= 50 or v < 0]
    radius = int(math.ceil(inflation_m / msg.info.resolution))
    walls = set(blocked)
    for c, r in blocked:
        for dc in range(-radius, radius + 1):
            for dr in range(-radius, radius + 1):
                if dc * dc + dr * dr <= radius * radius:
                    walls.add((c + dc, r + dr))
    return walls


class GridPlanner(Node):

    def __init__(self):
        super().__init__('grid_planner')
        self.algorithm = self.declare_parameter('algorithm', 'astar').value
        self.start_xy = (self.declare_parameter('start_x', 0.0).value,
                         self.declare_parameter('start_y', 0.0).value)
        self.goal_xy = (self.declare_parameter('goal_x', 3.7).value,
                        self.declare_parameter('goal_y', 0.5).value)
        self.inflation = self.declare_parameter('inflation', 0.15).value

        # Latched topics: RViz gets the last path even if it subscribes later.
        latched = QoSProfile(depth=1, durability=DurabilityPolicy.TRANSIENT_LOCAL)
        self.path_pub = self.create_publisher(Path, f'/plan_{self.algorithm}', latched)
        self.cells_pub = self.create_publisher(OccupancyGrid, f'/expanded_{self.algorithm}',
                                               latched)
        self.create_subscription(OccupancyGrid, '/map', self.on_map, latched)
        self.done = False
        self.get_logger().info(f'{self.algorithm}: waiting for /map ...')

    def to_cell(self, info, x, y):
        return (int((x - info.origin.position.x) / info.resolution),
                int((y - info.origin.position.y) / info.resolution))

    def to_metres(self, info, cell):
        return (info.origin.position.x + (cell[0] + 0.5) * info.resolution,
                info.origin.position.y + (cell[1] + 0.5) * info.resolution)

    def on_map(self, msg):
        info = msg.info
        grid = Grid(info.width, info.height, walls_from_map(msg, self.inflation))
        start = self.to_cell(info, *self.start_xy)
        goal = self.to_cell(info, *self.goal_xy)
        free = info.width * info.height - len(grid.walls)
        self.get_logger().info(
            f'map {info.width} x {info.height} cells of {info.resolution:.2f} m, '
            f'{free} free after inflation; start {start}, goal {goal}')
        if not grid.is_free(start) or not grid.is_free(goal):
            self.get_logger().error('start or goal is inside a wall (or its inflation)')
            self.done = True
            return

        t0 = time.perf_counter()
        path, cost, expanded = plan(grid, start, goal, self.algorithm)
        ms = 1000 * (time.perf_counter() - t0)
        if not path:
            self.get_logger().error(f'{self.algorithm}: no path ({len(expanded)} expanded)')
            self.done = True
            return
        self.get_logger().info(
            f'{self.algorithm}: path of {cost} cells = {cost * info.resolution:.2f} m, '
            f'{len(expanded)} cells expanded, {ms:.0f} ms')
        self.publish(msg, path, expanded)
        self.done = True

    def publish(self, msg, path, expanded):
        out = Path()
        out.header.frame_id = msg.header.frame_id or 'map'
        out.header.stamp = self.get_clock().now().to_msg()
        for cell in path:
            pose = PoseStamped()
            pose.header = out.header
            pose.pose.position.x, pose.pose.position.y = self.to_metres(msg.info, cell)
            pose.pose.orientation.w = 1.0
            out.poses.append(pose)
        self.path_pub.publish(out)

        # Expanded cells as a map for RViz's 'costmap' colours: 0 is drawn transparent,
        # so only the expanded cells show (each algorithm in its own colour).
        cells = OccupancyGrid()
        cells.header = out.header
        cells.info = msg.info
        colour = {'bfs': 30, 'dijkstra': 60, 'astar': 99}[self.algorithm]
        data = [0] * (msg.info.width * msg.info.height)
        for c, r in expanded:
            data[r * msg.info.width + c] = colour
        cells.data = data
        self.cells_pub.publish(cells)


def main(args=None):
    rclpy.init(args=args)
    node = GridPlanner()
    try:
        # Plan once, then keep the latched topics alive for RViz until Ctrl-C.
        rclpy.spin(node)
    except (KeyboardInterrupt, ExternalShutdownException):
        pass
    node.destroy_node()
    rclpy.try_shutdown()


if __name__ == '__main__':
    main()
