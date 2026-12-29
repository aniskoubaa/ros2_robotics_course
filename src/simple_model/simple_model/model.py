"""A small model of a robot: force, acceleration, speed, position."""
import matplotlib.pyplot as plt

FORCE = 10.0     # the push of the motors, in N
FRICTION = 10.0  # N for each m/s
DT = 0.1         # the time step, in s


def acceleration(speed, mass):
    """Net force divided by mass."""
    return (FORCE - FRICTION * speed) / mass


def step(speed, position, mass):
    """Move the robot for one time step."""
    speed = speed + acceleration(speed, mass) * DT
    position = position + speed * DT
    return speed, position


def run(mass, seconds):
    """Do many steps, and return all times and speeds."""
    speed, position = 0.0, 0.0
    times, speeds = [0.0], [0.0]
    for i in range(round(seconds / DT)):
        speed, position = step(speed, position, mass)
        times.append((i + 1) * DT)
        speeds.append(speed)
    print(f'{mass} kg, {seconds} s: {speed:.2f} m/s, {position:.2f} m')
    return times, speeds


def plot(masses):
    """Draw one speed curve for each mass."""
    for mass in masses:
        times, speeds = run(mass, 10)
        plt.plot(times, speeds, label=f'{mass} kg')
    plt.xlabel('time (s)')
    plt.ylabel('speed (m/s)')
    plt.grid()
    plt.legend()
    plt.show()


def main():
    plot([20, 40])
