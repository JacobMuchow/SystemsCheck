from dataclasses import dataclass
from itertools import count
import heapq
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
    rubbish: int

    def __init__(self, id: str):
        self.id = id
        self.out_node = None
        self.in_nodes = []
        self.dist_to_next = math.inf
        self.dist_to_inc = None
        self.rubbish = 0


@dataclass
class Beacon:
    id: str
    cur_node: str


class Mission08Pt2(MissionBase):
    def run(self):
        lines = FileUtils.readLines("data/m8/input.txt")

        nodes: dict[str, Node] = {}
        # Flag flips what we are parsing.
        parse_rubbish = False

        for line in lines:
            # At first, parse for node connections.
            if not parse_rubbish:
                m = re.search(r'^([a-z]+)-\[([0-9]+)\]\>([a-z]+)$', line)
                if m is None:
                    parse_rubbish = True
                    continue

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

            # Second phase of parsing, rubbish amounts.
            else:
                tokens = line.split(" ")
                nodes[tokens[0]].rubbish = int(tokens[1])

        nodes["inc"].dist_to_inc = 0

        # The previous reverse-BFS approach no longer works because droids
        # need to stop to "clean" and the node states may change outcomes at
        # different times. We require a more simulated approach. But I think
        # we can be smarter than going one tick at a time. We can calculate the
        # time T of next meaningful action for each beacon, and keep a sorted
        # queue (min heap) based on time. First beacon popped at node "inc" wins.

        # Action queue is a min heap, sorted by 1) scheduled time 2) node id 3) incremental tiebreaker
        action_queue: list[tuple[int, str, int, Beacon]] = []
        tiebreak = count()
        fastest_t = math.inf

        def schedule_action(t: int, node: str, beacon: Beacon):
            """Adds beacon back to heap, ordered by scheduled time & node ID."""
            heapq.heappush(
                action_queue, (t, node, next(tiebreak), beacon))

        def pop_actions() -> tuple[int, str, list[Beacon]]:
            """Pops all beacons with lowest time T and matching node ID."""

            # First item is guaranteed to be smallest, so we can run heappop so long as time & node are equal.
            now = action_queue[0][0]
            node = action_queue[0][1]
            batch: list[Beacon] = []

            while action_queue and action_queue[0][0] == now and action_queue[0][1] == node:
                _, _, _, beacon = heapq.heappop(action_queue)
                batch.append(beacon)

            return now, node, batch

        # Iniitialize a "beacon" at each chute, along with the heap.
        chutes = [node for node in nodes.values() if len(node.in_nodes) == 0]
        for chute in chutes:
            beacon = Beacon(chute.id, chute.id)
            schedule_action(0, chute.id, beacon)

        # Process heap queue, always popping next beacon(s) with lowest time T and matching node ID.
        while len(action_queue) > 0:
            now, node_id, beacons = pop_actions()
            node = nodes[node_id]

            if node_id == "inc":
                # First time we reach the incenerator is guaranteed to be the fastest,
                # since we used a min heap.
                fastest_t = now
                break

            # If there is rubbish, we need to clean it out. Else, can move forward.
            if node.rubbish > 0:
                new_t = now + node.rubbish
                for beacon in beacons:
                    schedule_action(new_t, node_id, beacon)
                node.rubbish = 0
            else:
                for beacon in beacons:
                    beacon.cur_node = node.out_node
                    new_t = now + node.dist_to_next
                    schedule_action(new_t, beacon.cur_node, beacon)

        print(f"Fastest time: {fastest_t}")
