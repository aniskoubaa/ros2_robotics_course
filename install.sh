#!/usr/bin/env bash
# ros2_robotics_course -- install everything, build the workspace, and check it.
#
#   ./install.sh              install + build + full check (10-40 min the first time)
#   ./install.sh --no-shell   do not add the course line to ~/.bashrc
#   ./install.sh --check      only run the check (installs nothing)
#
# Where to put this repository (the course does it this way):
#   mkdir -p ~/ros2_ws/src && cd ~/ros2_ws/src
#   git clone https://github.com/aniskoubaa/ros2_robotics_course.git
#   cd ros2_robotics_course && ./install.sh
#
# What it installs (apt, from the official ROS 2 repository): ROS 2 Jazzy
# desktop, Gazebo Harmonic + the ROS bridge, TurtleBot3, Nav2, SLAM Toolbox,
# Cartographer, TF2 tools, Xacro, colcon and rosdep. Then rosdep installs what
# our packages declare, colcon builds the workspace, and ./check_setup.sh runs.
#
# Supported: Ubuntu 24.04 (native, or WSL2 on Windows 11). Safe to run again:
# apt skips what is already installed.

set -euo pipefail
COURSE_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
case "$COURSE_DIR" in
  */src/ros2_robotics_course) WS="${COURSE_DIR%/src/ros2_robotics_course}" ;;
  *) WS="${COURSE_WS:-$HOME/ros2_ws}" ;;
esac
DISTRO=jazzy
DO_SHELL=1

for arg in "$@"; do
  case "$arg" in
    --no-shell) DO_SHELL=0 ;;
    --check) exec "$COURSE_DIR/check_setup.sh" ;;
    -h|--help) sed -n '2,20p' "$0" | sed 's/^# \{0,1\}//'; exit 0 ;;
    *) echo "Unknown option: $arg  (try --help)" >&2; exit 2 ;;
  esac
done

say()  { printf '\n\033[1;34m==> %s\033[0m\n' "$*"; }
fail() { printf '\n\033[1;31mX %s\033[0m\n' "$*" >&2; exit 1; }
trap 'printf "\n\033[1;31mX The installer stopped at line %s. Read the error above, fix it, and run ./install.sh again.\033[0m\n" "$LINENO" >&2' ERR

# ---- 0. the right computer --------------------------------------------------
[[ $EUID -ne 0 ]] || fail "Run as your normal user, WITHOUT sudo:  ./install.sh"
# shellcheck disable=SC1091
source /etc/os-release
[[ "${ID:-}" == ubuntu && "${VERSION_ID:-}" == 24.04 ]] || \
  fail "This course needs Ubuntu 24.04. You have: ${PRETTY_NAME:-unknown}."
command -v sudo >/dev/null || fail "sudo is missing."

say "1/6  Asking for your password once (needed for apt)"
sudo -v

# ---- 1. locale and the ROS 2 apt repository ---------------------------------
APT="sudo DEBIAN_FRONTEND=noninteractive apt-get"
say "2/6  Checking the UTF-8 locale and adding the ROS 2 package repository"
$APT update -q
$APT install -y -q software-properties-common curl ca-certificates locales git
sudo locale-gen en_US en_US.UTF-8 >/dev/null
sudo update-locale LC_ALL=en_US.UTF-8 LANG=en_US.UTF-8
sudo add-apt-repository -y universe >/dev/null
if ! dpkg -s ros2-apt-source >/dev/null 2>&1 && ! grep -rqs 'packages.ros.org/ros2' /etc/apt/sources.list.d/; then
  # The official way: a small package that owns the repository key and keeps it current.
  ver="$(curl -fsSL --retry 3 https://api.github.com/repos/ros-infrastructure/ros-apt-source/releases/latest \
        | grep -F '"tag_name"' | head -1 | cut -d'"' -f4 || true)"
  [ -n "$ver" ] || fail "Could not reach GitHub to find ros2-apt-source. Check the network and run again."
  deb="$(mktemp --suffix=.deb)"
  curl -fL --retry 3 -o "$deb" \
    "https://github.com/ros-infrastructure/ros-apt-source/releases/download/${ver}/ros2-apt-source_${ver}.${VERSION_CODENAME}_all.deb"
  sudo dpkg -i "$deb"
  rm -f "$deb"
fi

# ---- 2. the packages ---------------------------------------------------------
say "3/6  Installing ROS 2 ${DISTRO^}, Gazebo, TurtleBot3 and Nav2 (the long step: 3-4 GB)"
$APT update -q
$APT install -y -q --no-install-recommends \
  ros-$DISTRO-desktop \
  ros-$DISTRO-ros-gz \
  ros-$DISTRO-turtlebot3 \
  ros-$DISTRO-turtlebot3-simulations \
  ros-$DISTRO-navigation2 \
  ros-$DISTRO-nav2-bringup \
  ros-$DISTRO-slam-toolbox \
  ros-$DISTRO-turtlebot3-cartographer \
  ros-$DISTRO-tf2-tools \
  ros-$DISTRO-tf2-geometry-msgs \
  ros-$DISTRO-xacro \
  ros-$DISTRO-joint-state-publisher-gui \
  ros-$DISTRO-rqt-graph \
  python3-colcon-common-extensions \
  python3-rosdep \
  python3-pytest \
  python3-opencv \
  python3-matplotlib \
  zip

# ---- 3. rosdep: everything our package.xml files declare ----------------------
say "4/6  Installing what the course packages declare (rosdep)"
[ -f /etc/ros/rosdep/sources.list.d/20-default.list ] || sudo rosdep init
rosdep update --rosdistro "$DISTRO" >/dev/null
mkdir -p "$WS/src"
if [[ "$COURSE_DIR" != "$WS/src/ros2_robotics_course" ]]; then
  link="$WS/src/ros2_robotics_course"
  [ -e "$link" ] || ln -s "$COURSE_DIR" "$link"
fi
( source "/opt/ros/$DISTRO/setup.bash" && \
  rosdep install -i -y -q --from-paths "$COURSE_DIR/src" --rosdistro "$DISTRO" )

# ---- 4. build ------------------------------------------------------------------
say "5/6  Building the course packages in $WS"
# A clean environment: conda or another ROS workspace in this shell breaks the build.
( cd "$WS" && env -i HOME="$HOME" USER="${USER:-$(id -un)}" PATH=/usr/sbin:/usr/bin:/sbin:/bin \
    bash -c "source /opt/ros/$DISTRO/setup.bash && colcon build --symlink-install --base-paths src/ros2_robotics_course" )

# ---- 5. every new terminal ready ----------------------------------------------
if (( DO_SHELL )); then
  say "6/6  Making every new terminal ready (one line in ~/.bashrc)"
  marker='# ros2_robotics_course'
  sed -i "/$marker/d" "$HOME/.bashrc"
  echo "source \"$COURSE_DIR/scripts/course_env.sh\"  $marker" >> "$HOME/.bashrc"
else
  say "6/6  Skipping ~/.bashrc (--no-shell). In each terminal run:  source $COURSE_DIR/scripts/course_env.sh"
fi

trap - ERR
say "Installed. Now checking that everything really works ..."
"$COURSE_DIR/check_setup.sh" || exit 1
printf '\n\033[1;32mDone. Close this terminal and open a NEW one, then:  course help\033[0m\n\n'
