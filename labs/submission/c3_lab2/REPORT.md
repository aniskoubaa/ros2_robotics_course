# Course 3, Lab 2 report: map a world and navigate it

**Name:** _[answer]_
**Date:** _[answer]_

Replace every `_[answer]_`. Short answers are fine: one to three sentences.

---

## Part A: build the map

**A1.** How did you drive during mapping (teleop or `mapping_tour`), and for how long? _[answer]_

**A2.** Paste the lines of your `~/map.yaml`:

```
_[answer]_
```

**A3.** Your map is _[answer]_ × _[answer]_ cells. How many metres wide is it? Show the
computation. _[answer]_

**A4.** Where is (0, 0) of your map in the Gazebo world, and why? _[answer]_

## Part B: check the goals (no robot needed)

**B1.** `./course check c3_lab2`: paste the last line. _[answer]_

**B2.** On which cell of YOUR map is goal 1 (1.45, -0.05)? Is it free? _[answer]_

**B3.** Change goal 2 to a point inside a pillar. What does your program print, and why
is it better to check before sending the goal? _[answer]_

## Part C: navigate to three goals

**C1.** Monitor summary (`c3_lab2_monitor`):

```
_[answer]_
```

**C2.** Which goal took the longest? Look at the distance driven: why? _[answer]_

**C3.** Before sending goals, your program publishes an initial pose. What happens if
you skip it? Try it once and describe what you see in RViz. _[answer]_

## Part D: questions

**D1.** Two velocity sources: what happens if `teleop_keyboard` is still running while
Nav2 drives? _[answer]_

**D2.** A goal can end SUCCEEDED, ABORTED or CANCELED. Give one situation for each in
this world. _[answer]_
