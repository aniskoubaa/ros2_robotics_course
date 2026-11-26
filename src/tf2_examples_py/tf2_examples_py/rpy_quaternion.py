# ros2_robotics_course — tf2_examples_py/rpy_quaternion.py
# Convert roll-pitch-yaw angles to a quaternion and back (lesson 1c).
# Copyright (c) 2026 Anis Koubaa. Licensed CC BY-NC-SA 4.0.
"""
Roll-pitch-yaw <-> quaternion with the tf_transformations library.

    ros2 run tf2_examples_py rpy_quaternion

This is the script of lesson 1c with one fix: the second quaternion of the
slide, (-3.88e-06, 0.00159, 0.00140, 0.0), is not a unit quaternion (its length
is about 0.002). A rotation quaternion must have length 1, so the script
normalises it before converting.
"""

import math

import tf_transformations as tf


def print_degrees(title, roll, pitch, yaw):
    print(title)
    print(f'  roll  = {math.degrees(roll):8.3f} deg')
    print(f'  pitch = {math.degrees(pitch):8.3f} deg')
    print(f'  yaw   = {math.degrees(yaw):8.3f} deg')


def main():
    print('-----------------------------------------')
    print(' Roll-Pitch-Yaw <-> Quaternion conversion')
    print('-----------------------------------------')

    # Three angles in radians.
    roll = math.radians(30)
    pitch = math.radians(42)
    yaw = math.radians(58)
    print_degrees('We start from these angles:', roll, pitch, yaw)

    # Angles -> quaternion (x, y, z, w).
    quaternion = tf.quaternion_from_euler(roll, pitch, yaw)
    print('The quaternion from "quaternion_from_euler" (x, y, z, w):')
    for i in range(4):
        print(f'  {quaternion[i]:.6f}')

    # Quaternion -> angles: we get the same three angles back.
    rpy = tf.euler_from_quaternion(quaternion)
    print_degrees('Back with "euler_from_quaternion":', rpy[0], rpy[1], rpy[2])
    print('We get the same initial roll-pitch-yaw values.')

    # A quaternion written by hand must be normalised first.
    q = (-3.88256895463e-06, 0.0015896463485, 0.001397167245, 0.0)
    length = math.sqrt(sum(v * v for v in q))
    print(f'A hand-written quaternion has length {length:.6f}, not 1: normalise it.')
    q = tf.unit_vector(q)
    rpy = tf.euler_from_quaternion(q)
    print_degrees('Its angles:', rpy[0], rpy[1], rpy[2])


if __name__ == '__main__':
    main()
