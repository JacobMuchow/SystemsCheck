from collections import deque
from dataclasses import dataclass
from itertools import combinations
import re

from missions import MissionBase
from utils.files import FileUtils
from utils.data_classes import Vec2D
from utils.perf_timer import perf_timer


@dataclass
class QueueItem:
    relay_id: str
    visited: set[str]


class Mission03Pt1(MissionBase):
    def run(self):
        lines = FileUtils.readLines("data/m3/input.txt")
        for line in lines:
            print(line)

        # Parse all coords into these maps (both directions represented).
        with perf_timer("Parsing"):
            ids_to_coords: dict[str, Vec2D] = {}
            coords_to_ids: dict[Vec2D, str] = {}

            for line in lines:
                m = re.search(r"^#(S|D|[0-9]+) X([0-9]+) Y([0-9]+)", line)
                if m is None:
                    break

                id = m[1]
                pos = Vec2D(int(m[2]), int(m[3]))

                ids_to_coords[id] = pos
                coords_to_ids[pos] = id

        # Compute neighbors within send radius for each station.
        with perf_timer("Find neighbors"):
            ids = ids_to_coords.keys()
            neighbors: dict[str, list[str]] = {}

            for l, r in combinations(ids, 2):
                pos_l = ids_to_coords[l]
                pos_r = ids_to_coords[r]
                dist = abs(pos_r.y - pos_l.y) + abs(pos_r.x - pos_l.x)

                # Add each as a neighbor of the other if within 5 spaces.
                if dist <= 5:
                    nbs_l = neighbors.get(l, [])
                    nbs_r = neighbors.get(r, [])
                    nbs_l.append(r)
                    nbs_r.append(l)
                    neighbors[l] = nbs_l
                    neighbors[r] = nbs_r

        # Count distinct paths from start to dest.
        with perf_timer("Path queue"):
            queue: deque[QueueItem] = deque([QueueItem("S", set())])
            unique_paths = 0

            while len(queue) > 0:
                item = queue.popleft()
                relay_id = item.relay_id
                visited = item.visited

                if relay_id == "D":
                    unique_paths += 1
                    continue

                visited.add(relay_id)

                for nbr in neighbors[relay_id]:
                    if nbr in visited:
                        continue
                    queue.append(QueueItem(nbr, set(visited)))

        print(f"Unique paths: {unique_paths}")
