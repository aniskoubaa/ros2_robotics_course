# ros2_robotics_course — behavior_trees/test/test_trees.py
# Every tree is valid XML, uses only nodes Nav2 knows, and every SubTree exists.
# Copyright (c) 2026 Anis Koubaa. Licensed CC BY-NC-SA 4.0.
import glob
import os
import xml.etree.ElementTree as ET

from ament_index_python.packages import get_package_share_directory

HERE = os.path.dirname(os.path.abspath(__file__))
TREES = sorted(glob.glob(os.path.join(HERE, '..', 'behavior_trees', '*.xml')))

# Nodes of BehaviorTree.CPP itself (not listed by Nav2).
BUILT_IN = {'root', 'BehaviorTree', 'SubTree', 'Sequence', 'Fallback', 'ReactiveSequence',
            'ReactiveFallback', 'Parallel', 'Inverter', 'ForceSuccess', 'ForceFailure',
            'Repeat', 'RetryUntilSuccessful', 'Timeout', 'Delay', 'AlwaysSuccess',
            'AlwaysFailure'}


def nav2_nodes():
    path = os.path.join(get_package_share_directory('nav2_behavior_tree'),
                        'nav2_tree_nodes.xml')
    models = ET.parse(path).getroot().find('TreeNodesModel')
    return {child.get('ID') for child in models}


def test_there_are_trees():
    assert len(TREES) >= 3


def test_every_node_is_known():
    known = BUILT_IN | nav2_nodes()
    for tree in TREES:
        for element in ET.parse(tree).getroot().iter():
            assert element.tag in known, f'{os.path.basename(tree)}: unknown node {element.tag}'


def test_subtrees_exist():
    for tree in TREES:
        root = ET.parse(tree).getroot()
        ids = {bt.get('ID') for bt in root.findall('BehaviorTree')}
        assert root.get('main_tree_to_execute') in ids
        for sub in root.iter('SubTree'):
            assert sub.get('ID') in ids, f'{os.path.basename(tree)}: missing {sub.get("ID")}'
