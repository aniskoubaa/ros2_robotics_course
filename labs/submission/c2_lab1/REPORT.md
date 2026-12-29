# Course 2, Lab 1 report: drive the turtle to a goal

**Name:** _[answer]_
**Date:** _[answer]_

Replace every `_[answer]_`. Short answers are fine: one to three sentences.

---

## Part A: one goal

**A0.** `./course check c2_lab1`: which checks passed before Part C? _[answer]_

**A1.** Monitor summary for the goal (8, 8):

```
_[answer]_
```

**A2.** The path was longer than the straight line. By how much, and why? _[answer]_

**A3.** Why must the heading error be wrapped? Give a numeric example where it matters.
_[answer]_

## Part B: gains

| Run | duration (s) | path length (m) | final error (m) |
|---|---|---|---|
| B1 reference | _[answer]_ | _[answer]_ | _[answer]_ |
| B2 K_LINEAR 0.3 | _[answer]_ | _[answer]_ | _[answer]_ |
| B3 K_ANGULAR 0.5 | _[answer]_ | _[answer]_ | _[answer]_ |
| B4 no turn-first | _[answer]_ | _[answer]_ | _[answer]_ |

**B5.** Your prediction before the runs, and what really happened: _[answer]_

**B6.** Why does a P controller slow down near the goal? _[answer]_

## Part C: square

**C1.** Monitor summary of the square run:

```
_[answer]_
```

**C2.** Did the turtle cut the corners or stop at each one? Which line of the code decides
that? _[answer]_

## Part D: questions

**D1.** This controller uses the pose from turtlesim, which is perfect. On a real robot the
pose comes from odometry. What can go wrong? _[answer]_

**D2.** Lesson "Stopping Conditions" moved the turtle "for 3 m" using `speed × time`. Why is the controller of this
lab more reliable? _[answer]_
