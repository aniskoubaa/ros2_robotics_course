# Course 2, Lab 2 report: wander without hitting anything

**Name:** _[answer]_
**Date:** _[answer]_

Replace every `_[answer]_`. Short answers are fine: one to three sentences.

---

## Part A: from a scan to sector reports

**A1.** `./course check c2_lab2`: which checks passed after TODO 1 and 2? _[answer]_

**A2.** A sector of 41 beams has 20 VALID beams (nearest 0.9 m) and 21 `nan` beams. What does
`status(0.5)` return, and why is that the safe answer? _[answer]_

## Part B: the decision

**B1.** The "covered laser" test (`fake_scan` with `pattern:=covered`): what did `/cmd_vel` show, and
which line of your code decided it? _[answer]_

**B2.** In your first run, how does the robot behave in front of the first cylinder? _[answer]_

## Part C: measurements

Paste the monitor summary of each run.

**C1 (reference values):**
```
_[paste]_
```

**C2 (`CLEAR_DIST = 0.50`, no hysteresis):**
```
_[paste]_
```

**C3 (`STOP_DIST = 0.30`, `CLEAR_DIST = 0.45`):**
```
_[paste]_
```

**C4.** Your predictions and what really happened: which run had close calls, which one switched
state most often, and why? _[answer]_

## Part D: questions

**D1.** Why must an UNKNOWN front stop the robot instead of counting as "clear"? Give one real
situation where it matters. _[answer]_

**D2.** Without hysteresis (C2), what did you see near an obstacle, and what would it do to a real
robot's motors? _[answer]_

**D3.** The front sector is −20 … +20 degrees. Describe one situation where the robot still
touches something, and one change that would fix it. _[answer]_

**D4.** Your node stops when no scan has arrived for 0.5 s. Why is 0.5 s a reasonable value for a
laser that publishes 5 scans per second? _[answer]_
