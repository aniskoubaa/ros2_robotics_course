# Course 2, Lab 3 report: Bug2 around the cup

**Name:** _[answer]_
**Date:** _[answer]_

Replace every `_[answer]_`. Short answers are fine: one to three sentences.

---

## Part A: the four functions

**A1.** `./course check c2_lab3`: did the two whole-run checks pass? If one failed first, which
TODO was wrong? _[answer]_

**A2.** Why must `dist_to_mline` measure the distance to the SEGMENT S–G and not to the infinite
line? _[answer]_

## Part B: around the cup

**B1.** Monitor summary of your Bug2 run:
```
_[paste]_
```

**B2.** Copy the HIT and LEAVE lines your program printed. Where are H and L? _[answer]_

## Part C: compare

**C1 (Bug0, goal 5, 0):**
```
_[paste]_
```

**C2 (Bug1, goal 5, 0):**
```
_[paste]_
```

**C3 (your Bug2, goal 0, 3.2 in the closed room):**
```
_[paste]_
```

**C4.** Fill in:

| Program | Reached? | Time (s) | Path (m) |
|---|---|---|---|
| Bug0 | _[answer]_ | _[answer]_ | _[answer]_ |
| Bug1 | _[answer]_ | _[answer]_ | _[answer]_ |
| your Bug2 | _[answer]_ | _[answer]_ | _[answer]_ |

## Part D: questions

**D1.** Bug0 failed in the cup. Explain, with the leave rule, why it can never get out.
_[answer]_

**D2.** Bug1 drove farther than Bug2 in this world. Draw (or describe) an obstacle where Bug2
would drive farther than Bug1. _[answer]_

**D3.** In C3, how did your program know the goal cannot be reached? Could Bug0 know it?
_[answer]_

**D4.** Your Bug2 uses `/odom` for its position. What would go wrong if you did not restart the
world between runs? _[answer]_
