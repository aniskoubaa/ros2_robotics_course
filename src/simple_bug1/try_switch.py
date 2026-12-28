from simple_bug1.behaviors import switch
from simple_bug1.memory import Lap

print(switch('GO', 3.0, 0.4, 2.0, None), end=' ')
lap = Lap((0, 0), 3.0)
for point, distance in [((0, 2), 3.6), ((2, 2), 2.2), ((2, 0), 1.0), ((0, 0), 3.0)]:
    lap.update(point, distance)
    print(switch('LAP', distance, 0.4, 0.4, lap), end=' ')
print(lap.best, lap.meters)
print(switch('TURN', 3.0, 0.4, 0.4, lap))
lap.update((2, 0), 1.0)
print(switch('TO Q', 1.0, 3.0, 0.4, lap))
print(switch('GO', 1.0, 0.4, 0.4, lap))
