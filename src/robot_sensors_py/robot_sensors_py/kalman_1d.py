# ros2_robotics_course — robot_sensors_py/kalman_1d.py
# Lesson "The Kalman Filter":
# A Kalman filter in one dimension, odometry (predict) and GPS (update).
# Copyright (c) 2026 Anis Koubaa. Licensed CC BY-NC-SA 4.0.
#
#   ros2 run robot_sensors_py kalman_1d      (no robot needed: a simulated drive)
#
# x: the estimate (m). P: its variance (m^2), how unsure we are.
import random


def predict(x, P, u, Q):
    """Move by u (odometry). The variance grows by Q."""
    return x + u, P + Q


def update(x, P, z, R):
    """Blend in a measurement z whose variance is R. Returns x, P and the gain K."""
    K = P / (P + R)
    x = x + K * (z - x)
    P = (1.0 - K) * P
    return x, P, K


def main():
    random.seed(1)
    v, dt = 0.5, 1.0           # the robot drives at 0.5 m/s for 60 s
    Q, R = 0.02, 0.3           # odometry step noise, GPS noise (variances)
    true_x, odom_x = 0.0, 0.0
    x, P = 0.0, 0.1
    sq = [0.0, 0.0, 0.0]       # squared errors: odometry, GPS, Kalman
    print(' t   true   odom    gps  kalman      P')
    for t in range(1, 61):
        true_x += v * dt
        odom_x += v * dt * 1.03                        # wheels 3 % off: odometry drifts
        z = true_x + random.gauss(0.0, R ** 0.5)       # GPS: noisy, but no drift
        x, P = predict(x, P, v * dt * 1.03, Q)
        x, P, K = update(x, P, z, R)
        for k, e in enumerate((odom_x, z, x)):
            sq[k] += (e - true_x) ** 2
        if t % 10 == 0:
            print(f'{t:2d} {true_x:6.2f} {odom_x:6.2f} {z:6.2f} {x:7.2f} {P:6.3f}')
    rms = [(e / 60) ** 0.5 for e in sq]
    print(f'RMS error: odometry {rms[0]:.2f} m, GPS {rms[1]:.2f} m, Kalman {rms[2]:.2f} m')


if __name__ == '__main__':
    main()
