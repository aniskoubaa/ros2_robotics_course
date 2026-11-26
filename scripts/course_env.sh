# ros2_robotics_course -- the environment every terminal needs.
#
# install.sh adds one line to ~/.bashrc that sources this file, so every new
# terminal is ready. You can also source it by hand:
#     source ~/ros2_ws/src/ros2_robotics_course/scripts/course_env.sh

COURSE_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
export COURSE_DIR
# The repository lives in <workspace>/src/ros2_robotics_course.
if [ -z "${COURSE_WS:-}" ]; then
  case "$COURSE_DIR" in
    */src/ros2_robotics_course) COURSE_WS="${COURSE_DIR%/src/ros2_robotics_course}" ;;
    *) COURSE_WS="$HOME/ros2_ws" ;;
  esac
fi
export COURSE_WS

# ROS 2, then our workspace on top of it.
if [ -z "${ROS_DISTRO:-}" ]; then
  for d in jazzy; do
    [ -f "/opt/ros/$d/setup.bash" ] && { source "/opt/ros/$d/setup.bash"; break; }
  done
fi
if [ -f "$COURSE_WS/install/setup.bash" ]; then
  source "$COURSE_WS/install/setup.bash"
fi

# The robot of courses 2 and 3. TurtleBot3's own programs stop without it.
export TURTLEBOT3_MODEL="${TURTLEBOT3_MODEL:-burger}"

# Keep ROS 2 and Gazebo traffic inside this computer. In a lab room with many
# PCs on one network, your teleop could otherwise drive your neighbour's robot.
export ROS_AUTOMATIC_DISCOVERY_RANGE=LOCALHOST
export GZ_IP=127.0.0.1

# The `course` helper, from any folder.
alias course="$COURSE_DIR/course"
