# behavior_trees — custom Nav2 behavior trees

Course 3, module 8 (lessons 8a–8c). Run Nav2 with one of them:

```bash
ros2 launch nav2_goals_py tb3_world.launch.py
ros2 launch behavior_trees nav_with_bt.launch.py tree:=recovery_subtree
ros2 run nav2_goals_py set_initial_pose          # within a minute
ros2 run nav2_goals_py go_to_goal 3.7 0.5 0
```

| Tree | Lesson | What it shows |
|---|---|---|
| `plan_follow_recover.xml` | 8a | the slide's Fallback: Sequence(ComputePathToPose, FollowPath), Spin, BackUp |
| `recovery_subtree.xml` | 8b, 8c | RecoveryNode (4 retries) over two subtrees: Navigate (RateController 1 Hz) and Recovery (RoundRobin: clear costmaps, Spin, Wait 3 s, BackUp) |
| `replan_by_distance.xml` | 8c | the slide's PipelineSequence with DistanceController 1.0 m |

`test/test_trees.py` checks that every node exists in Jazzy's `nav2_tree_nodes.xml` and that
every SubTree is defined.

## Measured (2026-11-03, headless Gazebo)

- Goal (5.5, 0.5) outside the outer wall:
  - `plan_follow_recover`: planning fails, Spin runs (1 recovery), result **SUCCEEDED**; the
    robot is still at (-0.002, -0.005). A plain Fallback turns a successful recovery into a
    false success: this is why Nav2 uses RecoveryNode.
  - `recovery_subtree`: behavior_server runs spin, wait, backup; 5 recoveries in the feedback;
    result **ABORTED** after about 7 s.
- Goal (3.7, 0.5), about 4 m: `/plan` messages during the goal — default tree (RateController
  1 Hz) 32, `replan_by_distance` 4.
