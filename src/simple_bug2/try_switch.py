from simple_bug2.behaviors import switch
from simple_bug2.memory import Hit

hit = Hit((0, 0), 3.0)
print('hit:    ', switch('GO', 3.0, 0.4, 0.0, None))
for point, distance, line in [((0, 2), 3.6, 2.0), ((2, 2), 2.2, 2.0), ((2, 0), 1.0, 0.0)]:
    hit.update(point)
    print(point, switch('FOLLOW', distance, 0.4, line, hit))
hit.update((-1, 0))
print('early:  ', switch('FOLLOW', 4.0, 0.4, 0.0, hit))
hit.update((0, 0.1))
print('back:   ', switch('FOLLOW', 3.0, 0.4, 0.1, hit))
print('at goal:', switch('GO', 0.1, 3.0, 0.0, hit))
