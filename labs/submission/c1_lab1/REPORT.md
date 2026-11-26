# Course 1 lab report: Talking Nodes

**Name:** ______________________ · **Date:** ____________

## 1. Prediction (write it BEFORE you run anything)

The highest temperature I expect on `/lab/readings`: ________ °C, because ______________________

## 2. Results

Paste the last 11 lines of `monitor.txt` (the 10 checks and the RESULT line):

```
(paste here)
```

| Question | Your answer |
|---|---|
| Measured publish rate (`ros2 topic hz /lab/readings`) | |
| Highest temperature you saw. Was your prediction right? | |
| `count` from the service, called twice 10 s apart. What changed, and why? | |
| What happens when you call `/lab/stats` before any reading has arrived? | |

## 3. Explain

1. Why does `lab_stats` read the parameter `limit` in the callback and not only once at start?
   What would change if it read it once?
2. A topic or a service: which one would you use to ask "what is the mean temperature now"?
   Why is the stream of readings a topic?
3. The monitor's `stats count` is larger than the number of readings it saw. Why?

## 4. One thing that did not work the first time, and how you fixed it

