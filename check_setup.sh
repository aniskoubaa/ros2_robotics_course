#!/usr/bin/env bash
# ros2_robotics_course -- check that everything is installed AND works.
#
#   ./check_setup.sh           all checks, including a short test drive in Gazebo
#   ./check_setup.sh --quick   skip the simulator test
#
# Every line says PASS or FAIL. A FAIL line says how to fix it.

COURSE_DIR="$(cd "$(dirname "$(readlink -f "${BASH_SOURCE[0]}")")" && pwd)"
QUICK=0
[[ "${1:-}" == "--quick" ]] && QUICK=1
FAILS=0

pass() { printf '  \033[32mPASS\033[0m  %s\n' "$1"; }
fail() { printf '  \033[31mFAIL\033[0m  %s\n        fix: %s\n' "$1" "$2"; FAILS=$((FAILS + 1)); }
info() { printf '  \033[34m....\033[0m  %s\n' "$1"; }

echo
echo "  ros2_robotics_course -- setup check   ($(date '+%Y-%m-%d %H:%M'))"
echo

# ---- the computer --------------------------------------------------------------
# shellcheck disable=SC1091
source /etc/os-release
if [[ "$VERSION_ID" == 24.04 ]]; then pass "Ubuntu 24.04"
else fail "Ubuntu 24.04 (you have ${PRETTY_NAME})" "this course needs Ubuntu 24.04"; fi
if grep -qi microsoft /proc/version 2>/dev/null; then info "running inside WSL2 (Windows): fine, Gazebo uses WSLg"; fi
mem=$(awk '/MemTotal/ {printf "%d", $2/1024/1024}' /proc/meminfo)
if (( mem >= 7 )); then pass "memory: ${mem} GB"
else info "memory: ${mem} GB -- tight. Use 'nogui' and close the browser."; fi
if [[ "$(locale charmap 2>/dev/null)" == UTF-8 ]]; then pass "UTF-8 locale"
else fail "UTF-8 locale" "sudo locale-gen en_US.UTF-8 && sudo update-locale LANG=en_US.UTF-8, then log out and in"; fi

# ---- ROS 2 and packages ----------------------------------------------------------
if [ -f /opt/ros/jazzy/setup.bash ]; then pass "ROS 2 Jazzy installed"
else fail "ROS 2 Jazzy installed" "run ./install.sh"; echo; exit 1; fi

for v in $(env | cut -d= -f1 | grep -E '^(AMENT_|COLCON_|CMAKE_PREFIX_PATH|PYTHONPATH|LD_LIBRARY_PATH|CONDA|ROS_DISTRO|ROS_VERSION|ROS_PYTHON_VERSION)'); do unset "$v"; done
export PATH="$(echo "$PATH" | tr ':' '\n' | grep -v -E 'conda|anaconda|miniforge|/snap/' | paste -sd: -)"
# shellcheck disable=SC1091
source "$COURSE_DIR/scripts/course_env.sh"

missing=""
for p in turtlesim turtlebot3_gazebo turtlebot3_teleop ros_gz_sim ros_gz_bridge nav2_bringup \
         slam_toolbox robot_state_publisher xacro tf2_ros tf2_tools rviz2 cv_bridge; do
  ros2 pkg prefix "$p" >/dev/null 2>&1 || missing="$missing $p"
done
if [ -z "$missing" ]; then pass "ROS packages: turtlesim, TurtleBot3, Gazebo bridge, Nav2, SLAM, TF2, RViz"
else fail "ROS packages missing:$missing" "run ./install.sh"; fi

if gz sim --versions >/dev/null 2>&1; then pass "Gazebo $(gz sim --versions 2>/dev/null | head -1)"
else fail "Gazebo (gz sim)" "run ./install.sh (package ros-jazzy-ros-gz)"; fi

if [[ "$(python3 -c 'import sys; print(sys.executable)')" == /usr/bin/python3* ]]; then
  pass "python3 is the system Python (not conda)"
else
  fail "python3 is $(command -v python3)" "conda is active: run 'conda deactivate'"
fi
if python3 -c "import rclpy, cv2, pytest" 2>/dev/null; then pass "Python modules: rclpy, OpenCV, pytest"
else fail "Python modules" "run ./install.sh"; fi

# ---- the course workspace ------------------------------------------------------------
built=0
for p in course_interfaces ros2_basics_py ros2_basics_cpp turtle_motion_py reactive_nav_py \
         bug_algorithms_py course_worlds riotu_description nav2_goals_py course_labs; do
  ros2 pkg prefix "$p" >/dev/null 2>&1 && built=$((built + 1))
done
if (( built == 10 )); then pass "course packages built in $COURSE_WS"
else fail "course packages built ($built of 10 found)" "run ./course build  (or ./install.sh)"; fi

if grep -q '# ros2_robotics_course' "$HOME/.bashrc" 2>/dev/null; then pass "new terminals are set up (~/.bashrc)"
else info "~/.bashrc has no course line: in each new terminal run  source $COURSE_DIR/scripts/course_env.sh"; fi

# ---- two nodes talking ------------------------------------------------------------
if (( FAILS == 0 )); then
  export ROS_DOMAIN_ID=$(( (RANDOM % 50) + 150 ))
  # setsid: its own process group, so we stop exactly what we started. A script's
  # background jobs ignore Ctrl-C (SIGINT), so they are stopped with SIGTERM.
  setsid ros2 run ros2_basics_py talker >/dev/null 2>&1 &
  tpid=$!
  if timeout 15 ros2 topic echo --once /topic std_msgs/msg/String >/dev/null 2>&1; then
    pass "a Python talker publishes on /topic"
  else
    fail "talker -> /topic" "run ./course build, then: ros2 run ros2_basics_py talker"
  fi
  kill -TERM -- -$tpid 2>/dev/null; wait $tpid 2>/dev/null
fi

# ---- a real test drive ------------------------------------------------------------------
if (( QUICK )); then
  info "simulator test skipped (--quick)"
elif (( FAILS > 0 )); then
  info "simulator test skipped: fix the FAIL lines first"
else
  info "simulator test: the bug arena without a window (up to 90 s) ..."
  export GZ_PARTITION="check_$$"
  setsid ros2 launch course_worlds bug_world.launch.py gui:=false >/tmp/course_check_sim.log 2>&1 &
  spid=$!
  ok=0
  for _ in $(seq 1 60); do
    timeout 3 ros2 topic echo --once /scan sensor_msgs/msg/LaserScan --qos-reliability best_effort >/dev/null 2>&1 && { ok=1; break; }
    sleep 1
  done
  if (( ok )); then pass "Gazebo runs, the TurtleBot3 laser publishes /scan"
  else fail "Gazebo test drive (no /scan)" "read /tmp/course_check_sim.log; see docs/troubleshooting.md"; fi
  if (( ok )); then
    x0=$(timeout 5 ros2 topic echo --once --field pose.pose.position.x /odom 2>/dev/null | head -1)
    timeout 4 ros2 topic pub -r 10 /cmd_vel geometry_msgs/msg/TwistStamped "{twist: {linear: {x: 0.15}}}" >/dev/null 2>&1
    ros2 topic pub --once /cmd_vel geometry_msgs/msg/TwistStamped "{}" >/dev/null 2>&1
    x1=$(timeout 5 ros2 topic echo --once --field pose.pose.position.x /odom 2>/dev/null | head -1)
    if python3 -c "import sys; sys.exit(0 if float('$x1') - float('$x0') > 0.2 else 1)" 2>/dev/null; then
      pass "the robot drives: /odom x moved from $(printf %.2f "$x0") m to $(printf %.2f "$x1") m"
    else
      fail "the robot did not move (odom $x0 -> $x1)" "see docs/troubleshooting.md"
    fi
  fi
  # Stop only what this check started (its own process group).
  kill -TERM -- -$spid 2>/dev/null; sleep 5
  kill -KILL -- -$spid 2>/dev/null; wait $spid 2>/dev/null
fi

echo
if (( FAILS == 0 )); then printf '  \033[1;32mALL GOOD\033[0m\n\n'; exit 0
else printf '  \033[1;31m%d problem(s)\033[0m: fix the FAIL lines above, then run ./course doctor again.\n\n' "$FAILS"; exit 1; fi
