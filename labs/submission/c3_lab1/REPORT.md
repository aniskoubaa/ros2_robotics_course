# Course 3, Lab 1 report: frames of a real robot (TF2 and URDF)

**Name:** _[answer]_
**Date:** _[answer]_

Replace every `_[answer]_`. Short answers are fine: one to three sentences.

---

## Part A: frame arithmetic

**A0.** `./course check c3_lab1`: which checks passed after Part A? _[answer]_

**A1.** Compute by hand: the robot is at (2, 1) in `map` and faces 90 degrees. Where in `map` is
the point (1.5, 0.5) of `base_link`? Show the two steps (rotate, translate). _[answer]_

**A2.** Why does `closest_valid_beam` return `None` when no beam is valid, and not
`range_max`? _[answer]_

## Part B: TF2 lookup and live run

**B1.** Your TODO 6 line, and why the frames are in this order: _[answer]_

**B2.** One line printed by your locator at the start (closest distance, angle, point in odom):

```
_[answer]_
```

**B3.** Monitor summary (30 s run, robot turning):

```
_[answer]_
```

**B4.** While the robot turned, which numbers changed and which stayed the same: the angle in the
laser frame, the point in `odom`? Explain. _[answer]_

## Part C: rear sonar

**C1.** Your `sonar_joint` (the XML): _[answer]_

**C2.** `check_urdf` output after TODO 7 (the tree part): _[answer]_

**C3.** `tf2_echo base_link sonar_link` (translation and RPY in degrees): _[answer]_

**C4.** Monitor summary with both parts:

```
_[answer]_
```

## Part D: questions

**D1.** What could go wrong on a real robot if an empty scan meant "the way is clear"?
_[answer]_

**D2.** What does TF do if two joints give `sonar_link` two different parents? Why must the frames
form a tree? _[answer]_

**D3.** The drive plugin publishes `odom -> chassis`. Which node publishes
`base_link -> riotu_lidar_link`, and on which topic? _[answer]_
