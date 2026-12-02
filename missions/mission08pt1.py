from collections import deque
import math
import re

from missions import MissionBase
from utils.files import FileUtils


class Node:
    id: str
    out_node: str
    in_nodes: list[str]
    dist_to_next: int
    dist_to_inc: int | None

    def __init__(self, id: str):
        self.id = id
        self.out_node = None
        self.in_nodes = []
        self.dist_to_next = math.inf
        self.dist_to_inc = None


class Mission08Pt1(MissionBase):
    def run(self):
        lines = FileUtils.readLines("data/m8/input.txt")

        nodes: dict[str, Node] = {}

        for line in lines:
            m = re.search(r'^([a-z]+)-\[([0-9]+)\]\>([a-z]+)$', line)
            if m is None:
                break

            from_id = m[1]
            dist = int(m[2])
            to_id = m[3]

            # Upsert from node
            from_node = nodes.get(from_id, Node(id=from_id))
            from_node.out_node = to_id
            from_node.dist_to_next = dist
            nodes[from_id] = from_node

            # Upsert to node
            to_node = nodes.get(to_id, Node(id=to_id))
            to_node.in_nodes.append(from_id)
            nodes[to_id] = to_node

        nodes["inc"].dist_to_inc = 0

        # Trace out backwards from incenerator, saving a dist_to_inc for each node.
        queue: deque[Node] = deque([nodes["inc"]])
        while len(queue) > 0:
            node = queue.popleft()

            for in_id in node.in_nodes:
                in_node = nodes[in_id]
                in_node.dist_to_inc = node.dist_to_inc + in_node.dist_to_next
                queue.append(in_node)

        nearest_chute = math.inf

        for node in nodes.values():
            if len(node.in_nodes) > 0:
                continue
            nearest_chute = min(nearest_chute, node.dist_to_inc)

        print(f"Fastest time: {nearest_chute}")
