# Course 2, Project 2 report: a complete ROS 2 driver

**Name:** _[answer]_
**Date:** _[answer]_

Replace every `_[answer]_`. Short answers are fine: one to three sentences.

---

## The numbers

**1.** How did you compute `ticks_per_turn` and `max_wheel_speed`? _[answer]_

**2.** The command is 0.20 m/s and 0.50 rad/s. Which line does your driver send? Compute it by hand. _[answer]_

## The tests

**3.** `./course check c2_project2`: how many checks pass? _[answer]_

**4.** The complete output of `./course monitor c2_project2`:

```
_[answer]_
```

**5.** A picture of RViz after a drive with the keyboard: save it in this folder as `rviz.png`.

## Think

**6.** Why must both wheels be slower by the **same** factor when one is too fast? _[answer]_

**7.** Replace TODO 6 with `return new - old`, and run the monitor. Which tests fail, and why? _[answer]_

**8.** This board has no time limit. Name one situation where your driver cannot stop the robot, and what
you would change on a real robot. _[answer]_

**9.** `/odom` is good here. Why is it worse on a real floor? _[answer]_

## Bonus

**10.** Your square program works with the new driver, without a change. Why? _[answer]_
