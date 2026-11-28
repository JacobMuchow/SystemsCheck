from collections import deque
from dataclasses import dataclass
from itertools import combinations
import math
import re

from missions import MissionBase
from utils.files import FileUtils
from utils.data_classes import Vec2D
from utils.perf_timer import perf_timer


@dataclass
class QueueItem:
    relay_id: str
    visited: set[str]


@dataclass
class Neighbor:
    id: str
    dist: int


class Mission03Pt2(MissionBase):
    def run(self):
        lines = FileUtils.readLines("data/m3/test2.txt")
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

                id = "0" if m[1] == "S" else m[1]
                pos = Vec2D(int(m[2]), int(m[3]))

                ids_to_coords[id] = pos
                coords_to_ids[pos] = id

        # Compute neighbors within send radius for each station.
        with perf_timer("Find neighbors"):
            ids = ids_to_coords.keys()
            self.neighbors: dict[str, list[Neighbor]] = {}

            for l, r in combinations(ids, 2):
                pos_l = ids_to_coords[l]
                pos_r = ids_to_coords[r]
                dist = abs(pos_r.y - pos_l.y) + abs(pos_r.x - pos_l.x)

                # Add each as a neighbor of the other if within 5 spaces.
                if dist <= 5:
                    self.addNeighbor(l, Neighbor(r, dist))
                    self.addNeighbor(r, Neighbor(l, dist))

        # Sort neighbors by distance
        for id, nbrs in self.neighbors.items():
            pos = ids_to_coords[id]
            self.neighbors[id] = sorted(nbrs, key=lambda nbr: nbr.dist)

        # Read chunks, initialize state
        chunks = lines[len(lines)-1].split(",")
        self.ids_to_chunks: dict[str, deque[str]] = {}
        for id in ids:
            self.ids_to_chunks[id] = deque()
        self.ids_to_chunks["0"] = deque(chunks)
        self.chunks_seen_by_relay = {k: v.copy()
                                     for k, v in self.ids_to_chunks.items()}

        self.sorted_ids = sorted(list(self.ids_to_chunks.keys()))

        print("\n###### t = 0 ######")
        self.printChunkState()

        for t in range(1, 9):
            self.tick(t)
            print(f"\n###### t = {t} ######")
            self.printChunkState()

    def addNeighbor(self, relay_id: str, new_nbr: Neighbor) -> list[Neighbor]:
        def sorted_insert(nbrs: list[Neighbor], new_nbr: Neighbor) -> list[Neighbor]:
            for i in range(0, len(nbrs)):
                if new_nbr.dist < nbrs[i].dist:
                    nbrs.insert(i, new_nbr)
                    return nbrs
                if new_nbr.dist == nbrs[i].dist and new_nbr.id < nbrs[i].id:
                    nbrs.insert(i, new_nbr)
                    return nbrs
            nbrs.append(new_nbr)
            return nbrs

        nbrs = self.neighbors.get(relay_id, [])
        self.neighbors[relay_id] = sorted_insert(nbrs, new_nbr)

    def tick(self, t: int):
        s = 0
        while s < len(self.sorted_ids):
            sender = self.chooseSender(t=t, start=s)
            chunks = self.ids_to_chunks[sender]
            chunks_moved: list[str] = []

            debugLog(t, f"Chosen sender: {sender}, chunks: {chunks}")
            debugLog(t, f"[t{t}] Sender: {sender}, Chunks: {chunks}")

            for chunk in chunks:
                dest = self.chooseDest(t, sender, chunk)
                debugLog(t, f"Chunk {chunk} -> {dest}")
                if dest is None:
                    continue

                # Dists from 2 | 1: 4, 3: 4, S: 5, 5: 5
                # Seen: S: all, 1: 9,5,4,8,6

                # Logic: 10 -> 1, 3 -> 3,

                self.ids_to_chunks[dest].append(chunk)
                self.chunks_seen_by_relay[dest].append(chunk)
                chunks_moved.append(chunk)

            for chunk in chunks_moved:
                self.ids_to_chunks[sender].remove(chunk)

            # This relay sent chunks, so it owns the tick. Go to next tick.
            if len(chunks_moved) > 0:
                break

            print()
            s += 1

    def chooseSender(self, t: int, start: int = 0) -> str:
        debugLog(t, f"Choosing sender (start={start})")
        for i in range(start, len(self.sorted_ids)):
            id = self.sorted_ids[i]
            chunks = self.ids_to_chunks[id]
            debugLog(t, f"#{id}: {chunks}")
            if len(chunks) > 0:
                return id
        raise RuntimeError("No chunks in any relays")

    def chooseDest(self, t: int, sender: str, chunk: str) -> str | None:
        # New solution:
        # For each chunk (resolution = this function)...
        # Sort neighbors by 1) dist 2) queue len 3) ID

        debugLog(t, f"\nChoosing dest for chunk: {chunk}")
        debugLog(t, f"Chunks seen: {self.chunks_seen_by_relay}")

        nbrs = sorted(self.neighbors[sender], key=lambda nbr: (
            nbr.dist,
            len(self.ids_to_chunks[nbr.id]),
            nbr.id
        ))

        debugLog(t, f"Sorted neighbors: {nbrs}")

        for nbr in nbrs:
            if chunk in self.chunks_seen_by_relay[nbr.id]:
                continue
            return nbr.id
        return None

        # # Only consider nodes that have not seen the chunk
        # nbrs = self.neighbors[sender]
        # debugLog(t, f"Nbrs: {nbrs}")
        # nbrs = [nbr for nbr in nbrs if not chunk in self.chunks_seen_by_relay[nbr.id]]
        # if len(nbrs) <= 0:
        #     debugLog(t, f"Chunk seen by all neighbors")
        #     return None

        # # Neighbors have been pre-sorted by distance asc.
        # # We should use the nearest neighbor (if only 1 definitvely).
        # dist = nbrs[0].dist
        # nearest_nbrs = [nbr for nbr in nbrs if nbr.dist == dist]
        # if len(nearest_nbrs) <= 0:
        #     raise RuntimeError(
        #         "Logical error... at least one neighbor should have been left")
        # if len(nearest_nbrs) == 1:
        #     debugLog(t, "a")
        #     return nbrs[0].id

        # # In the case where there are > 1 of equal distance, we refer to smallest queue.
        # least_chunks = math.inf
        # for nbr in nbrs:
        #     least_chunks = min(least_chunks, len(self.ids_to_chunks[nbr.id]))
        # debugLog(t, f"Least chunks: {least_chunks}")
        # nbrs = [nbr for nbr in nbrs if len(
        #     self.ids_to_chunks[nbr.id]) == least_chunks]
        # debugLog(t, f"Nbrs with least: {nbrs}")
        # if len(nbrs) <= 0:
        #     debugLog(t, "b")
        #     return None
        # if len(nbrs) == 1:
        #     debugLog(t, "c")
        #     return nbrs[0].id

        # # If those are equal, we use the lowest ID.
        # lowest_id = min(
        #     nbrs, key=lambda nbr: math.inf if nbr.id == "D" else int(nbr.id))
        # debugLog(t, "d")
        # return lowest_id.id

    def printChunkState(self):
        for key in self.sorted_ids:
            print(f"{key}: {self.ids_to_chunks[key]}")
        print()


def debugLog(t: int, log: str):
    if t == 3:
        print(log)
