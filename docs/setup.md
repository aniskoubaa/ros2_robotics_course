# Setup

The course runs on **Ubuntu 24.04** with **ROS 2 Jazzy** (supported until May 2029) and
**Gazebo Harmonic**. `./install.sh` does everything below for you. This page explains the
steps, and what to do on Windows or macOS.

## Which computer

| You have | Do this |
|---|---|
| Ubuntu 24.04 (installed, or dual boot) | the best choice: run `./install.sh` |
| Windows 11 | install WSL2 with Ubuntu 24.04 (below), then run `./install.sh` inside it |
| macOS or another Linux | use a virtual machine with Ubuntu 24.04 (8 GB RAM, 40 GB disk, 3D acceleration on) |

You need about 8 GB of RAM and 15 GB of free disk. A graphics card helps Gazebo but is not required:
`./course sim bug nogui` runs the simulator without its window.

### Windows 11: WSL2

In PowerShell as administrator:

```powershell
wsl --install -d Ubuntu-24.04
```

Restart, open "Ubuntu 24.04" from the Start menu, create your user, then continue with the
install below. Gazebo and RViz windows open on the Windows desktop (WSLg).

## What install.sh does, step by step

If you prefer to type the commands yourself, these are the same steps.

```bash
# 1. UTF-8 locale
locale                                  # LANG must end in UTF-8
sudo apt update && sudo apt install -y locales
sudo locale-gen en_US en_US.UTF-8
sudo update-locale LC_ALL=en_US.UTF-8 LANG=en_US.UTF-8

# 2. the ROS 2 repository (the official ros2-apt-source package)
sudo apt install -y software-properties-common curl
sudo add-apt-repository -y universe
export ROS_APT_SOURCE_VERSION=$(curl -s https://api.github.com/repos/ros-infrastructure/ros-apt-source/releases/latest | grep -F "tag_name" | awk -F\" '{print $4}')
curl -L -o /tmp/ros2-apt-source.deb "https://github.com/ros-infrastructure/ros-apt-source/releases/download/${ROS_APT_SOURCE_VERSION}/ros2-apt-source_${ROS_APT_SOURCE_VERSION}.$(. /etc/os-release && echo $VERSION_CODENAME)_all.deb"
sudo dpkg -i /tmp/ros2-apt-source.deb

# 3. ROS 2, Gazebo, TurtleBot3, Nav2
sudo apt update
sudo apt install -y ros-jazzy-desktop ros-jazzy-ros-gz ros-jazzy-turtlebot3 \
  ros-jazzy-turtlebot3-simulations ros-jazzy-navigation2 ros-jazzy-nav2-bringup \
  ros-jazzy-slam-toolbox ros-jazzy-turtlebot3-cartographer ros-jazzy-tf2-tools \
  ros-jazzy-xacro ros-jazzy-joint-state-publisher-gui \
  python3-colcon-common-extensions python3-rosdep python3-opencv

# 4. check ROS 2 works: talker in one terminal, listener in another
source /opt/ros/jazzy/setup.bash
ros2 run demo_nodes_cpp talker
ros2 run demo_nodes_py listener

# 5. the course workspace
mkdir -p ~/ros2_ws/src && cd ~/ros2_ws/src
git clone https://github.com/aniskoubaa/ros2_robotics_course.git
cd ~/ros2_ws
sudo rosdep init        # only the first time on this computer
rosdep update
rosdep install -i --from-paths src -y
colcon build --symlink-install
source install/setup.bash

# 6. every new terminal ready
echo "source ~/ros2_ws/src/ros2_robotics_course/scripts/course_env.sh" >> ~/.bashrc
```

Then run `./course doctor` from the repository folder. It ends with `ALL GOOD` when everything
works.

## When the installation fails

1. Read the last red line: the installer says which step stopped.
2. Run `./install.sh` again. It is safe to run many times; it only adds what is missing.
3. Look for your error in [troubleshooting.md](troubleshooting.md).
4. Still stuck: run `./course doctor > doctor.txt 2>&1` and send `doctor.txt` to the
   course forum.
