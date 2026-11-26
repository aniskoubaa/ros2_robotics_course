# ros2_robotics_course — riotu_description/riotu_description/model_check.py
# Check that the Gazebo drive plugin agrees with the wheels of the URDF (lesson 4a).
# Copyright (c) 2026 Anis Koubaa. Licensed CC BY-NC-SA 4.0.
"""Check a robot description before you start Gazebo.

    ros2 run riotu_description check_model                        # the installed Xacro model
    ros2 run riotu_description check_model --file my_robot.urdf   # any URDF or Xacro file
    ros2 run riotu_description check_model --file robot.urdf.xacro --bridge bridge.yaml

It expands the file with xacro, lists the links and joints, reads the wheel geometry
from the URDF (joint origins, wheel collision radius) and compares it with the
numbers given to the differential drive system. Exit code 0 = consistent, 1 = not.
A drive plugin whose numbers disagree with the wheels makes the robot drive the wrong
distance and turn the wrong angle: odometry and the real motion no longer agree.
"""
import argparse
import os
import sys
import xml.etree.ElementTree as ET

GZ_DIFF_DRIVE = 'gz-sim-diff-drive-system'
CLASSIC_PREFIX = 'libgazebo_ros_'   # Gazebo Classic plugins: end of life January 2025
TOL = 1e-6


def expand(path, mappings=None):
    """Return the URDF text of a .urdf or .xacro file (xacro passes plain URDF through)."""
    import xacro
    doc = xacro.process_file(path, mappings=mappings or {})
    return doc.toxml()


def parse(text):
    return ET.fromstring(text)


def links(root):
    return [e.get('name') for e in root.findall('link')]


def joints(root):
    return {e.get('name'): e.get('type') for e in root.findall('joint')}


def _joint(root, name):
    for j in root.findall('joint'):
        if j.get('name') == name:
            return j
    return None


def wheel_geometry(root, left='left_wheel_joint', right='right_wheel_joint'):
    """Wheel separation and radius as the URDF defines them.

    separation = distance between the two wheel joint origins along y;
    radius = the collision cylinder of the left wheel link (Gazebo rolls on collisions).
    """
    lj, rj = _joint(root, left), _joint(root, right)
    if lj is None or rj is None:
        raise ValueError(f'missing wheel joint: {left} or {right}')
    ly = float(lj.find('origin').get('xyz').split()[1])
    ry = float(rj.find('origin').get('xyz').split()[1])
    child = lj.find('child').get('link')
    radius = None
    for link in root.findall('link'):
        if link.get('name') == child:
            cyl = link.find('collision/geometry/cylinder')
            if cyl is not None:
                radius = float(cyl.get('radius'))
    if radius is None:
        raise ValueError(f'{child} has no collision cylinder')
    return {'wheel_separation': abs(ly - ry), 'wheel_radius': radius}


def plugins(root):
    return [p for p in root.iter('plugin')]


def drive_params(root):
    """The numbers given to the Gazebo Harmonic differential drive system (or None)."""
    for p in plugins(root):
        if p.get('filename') == GZ_DIFF_DRIVE:
            out = {}
            for key in ('wheel_separation', 'wheel_radius', 'left_joint', 'right_joint',
                        'topic', 'odom_topic', 'frame_id', 'child_frame_id'):
                e = p.find(key)
                if e is not None:
                    out[key] = e.text.strip()
            return out
    return None


def sensors(root):
    """[(link, sensor name, type, gz topic)] for every <gazebo reference=...><sensor>."""
    out = []
    for g in root.findall('gazebo'):
        for s in g.findall('sensor'):
            t = s.find('topic')
            out.append((g.get('reference'), s.get('name'), s.get('type'),
                        t.text.strip() if t is not None else None))
    return out


def problems(root):
    """Every inconsistency the checker can find, as human-readable lines."""
    found = []
    names = set(links(root))
    for p in plugins(root):
        fn = p.get('filename', '')
        if fn.startswith(CLASSIC_PREFIX):
            found.append(f'{fn} is a Gazebo Classic plugin; '
                         'Gazebo Harmonic needs gz-sim-* systems')
    drive = drive_params(root)
    if drive is None:
        if root.findall('gazebo'):
            found.append(f'no {GZ_DIFF_DRIVE}: nothing turns the wheels in Gazebo')
    else:
        geo = wheel_geometry(root, drive.get('left_joint', 'left_wheel_joint'),
                             drive.get('right_joint', 'right_wheel_joint'))
        for key in ('wheel_separation', 'wheel_radius'):
            if key not in drive:
                found.append(f'drive plugin has no <{key}>')
            elif abs(float(drive[key]) - geo[key]) > TOL:
                found.append(f'{key}: plugin {float(drive[key]):.4f} m, URDF {geo[key]:.4f} m')
        child = drive.get('child_frame_id')
        if child and child not in names:
            found.append(f'drive child_frame_id {child} is not a link')
        if child and any(j.find('child').get('link') == child for j in root.findall('joint')):
            found.append(f'drive child_frame_id {child} already has a parent joint: '
                         f'a TF frame can have only one parent')
    for link, name, _type, topic in sensors(root):
        if link not in names:
            found.append(f'sensor {name} refers to unknown link {link}')
        if not topic:
            found.append(f'sensor {name} has no <topic>')
    return found


def model_gz_topics(root):
    """Gazebo topics the model publishes or reads: drive, joint states, sensors."""
    topics = set()
    drive = drive_params(root)
    if drive:
        topics |= {drive.get('topic', 'cmd_vel'), drive.get('odom_topic', 'odom')}
    for p in plugins(root):
        if p.get('filename') == 'gz-sim-joint-state-publisher-system':
            t = p.find('topic')
            if t is not None:
                topics.add(t.text.strip())
    topics |= {topic for _l, _n, _t, topic in sensors(root) if topic}
    return topics


def bridge_problems(root, entries):
    """Model topics that the ros_gz_bridge configuration does not carry to ROS 2."""
    bridged = {str(e.get('gz_topic_name', '')).lstrip('/') for e in entries}
    return [f'gz topic {t} is not in the bridge: ROS 2 will never see it'
            for t in sorted(model_gz_topics(root)) if t.lstrip('/') not in bridged]


def report(path, bridge=None):
    text = expand(path)
    root = parse(text)
    print(f'model: {os.path.basename(path)}  (robot "{root.get("name")}")')
    ls = links(root)
    print(f'links ({len(ls)}): ' + ' '.join(ls))
    js = joints(root)
    print(f'joints ({len(js)}): ' + ' '.join(f'{n}[{t}]' for n, t in js.items()))
    try:
        geo = wheel_geometry(root)
        print(f'URDF geometry: wheel_separation {geo["wheel_separation"]:.4f} m, '
              f'wheel_radius {geo["wheel_radius"]:.4f} m')
    except ValueError as e:
        print(f'PROBLEM: {e}')
        print('1 problem(s)')
        return 1
    drive = drive_params(root)
    if drive:
        print(f'drive plugin : wheel_separation {float(drive["wheel_separation"]):.4f} m, '
              f'wheel_radius {float(drive["wheel_radius"]):.4f} m')
    for link, name, typ, topic in sensors(root):
        print(f'sensor {name} ({typ}) on {link} -> gz topic {topic}')
    if not root.findall('gazebo'):
        print('no <gazebo> tags: a plain URDF for RViz2 (Module 4 adds the plugins)')
    found = problems(root)
    if bridge:
        import yaml
        with open(bridge) as fh:
            entries = yaml.safe_load(fh) or []
        print(f'bridge: {os.path.basename(bridge)} ({len(entries)} topics)')
        found += bridge_problems(root, entries)
    for f in found:
        print('PROBLEM: ' + f)
    print('OK: plugins match the URDF' if not found else f'{len(found)} problem(s)')
    return 0 if not found else 1


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument('--file', help='URDF or Xacro file (default: the installed riotu model)')
    ap.add_argument('--bridge', help='ros_gz_bridge YAML to check against the model topics')
    args, _ros = ap.parse_known_args(argv)
    path, bridge = args.file, args.bridge
    if path is None:
        from ament_index_python.packages import get_package_share_directory
        share = get_package_share_directory('riotu_description')
        path = os.path.join(share, 'urdf', 'riotu_robot.urdf.xacro')
        bridge = bridge or os.path.join(share, 'config', 'bridge.yaml')
    sys.exit(report(path, bridge))


if __name__ == '__main__':
    main()
