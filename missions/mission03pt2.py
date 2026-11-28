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

        t = 1
        while True:
            chunks_moved = self.tick()
            if not chunks_moved:
                break
            t += 1

        received_chunks = list(self.ids_to_chunks["D"])
        print(f"Received chunks: {received_chunks}")
        last_5 = list(map(lambda x: int(x), received_chunks[-5:]))
        checksum = len(received_chunks) * sum(last_5)
        print(f"Checksum: {checksum}")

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

    def tick(self) -> bool:
        s = 0
        while s < len(self.sorted_ids):
            sender = self.chooseSender(start=s)
            chunks = self.ids_to_chunks[sender]
            chunks_moved: list[str] = []

            # Sort neighbors by dist, then queue length at start of tick, finally ID.
            nbrs = sorted(self.neighbors[sender], key=lambda nbr: (
                nbr.dist,
                len(self.ids_to_chunks[nbr.id]),
                math.inf if nbr.id == "D" else int(nbr.id)
            ))

            # Go in a round robin through nodes, picking a dest for each
            # chunk one at a time. Skip chunks with no viable dest.
            # The first node to check for this particular chunk. e.g. if i=2 was chosen last time, start at i=3 for next chunk.
            node_s = 0

            for chunk in chunks:
                dest_idx = self.chooseDest(chunk, nbrs, node_s)
                dest_found = not dest_idx is None
                if dest_found:
                    dest = nbrs[dest_idx].id

                    self.ids_to_chunks[dest].append(chunk)
                    self.chunks_seen_by_relay[dest].append(chunk)
                    chunks_moved.append(chunk)

                # Move forward 1 step for next rotation. Cycle back to 0 as needed.
                node_s = dest_idx + 1 if dest_found else node_s + 1
                if node_s >= len(nbrs):
                    node_s = 0

            for chunk in chunks_moved:
                self.ids_to_chunks[sender].remove(chunk)

            # This relay sent chunks, so it owns the tick. Go to next tick.
            if len(chunks_moved) > 0:
                break

            s += 1

        return len(chunks_moved) > 0

    def chooseSender(self, start: int = 0) -> str:
        for i in range(start, len(self.sorted_ids)):
            id = self.sorted_ids[i]
            chunks = self.ids_to_chunks[id]
            if len(chunks) > 0:
                return id
        raise RuntimeError("No chunks in any relays")

    def chooseDest(self, chunk: str, nbrs: list[Neighbor], start_idx: int) -> int | None:
        i = start_idx
        seen_start = False

        while True:
            # Once start idx is seen twice, break. This is the case where
            # no good destinations are found.
            if i == start_idx:
                if seen_start:
                    break
                else:
                    seen_start = True

            # The nbrs are all pre-sorted, meaning as long as the relay hasn't
            # seen this chunk then it is chosen at the dest.
            if not chunk in self.chunks_seen_by_relay[nbrs[i].id]:
                return i

            # Step forward. Rewind to 0 when needed.
            i += 1
            if i >= len(nbrs):
                i = 0

        return None

    def printChunkState(self):
        for key in self.sorted_ids:
            print(f"{key}: {self.ids_to_chunks[key]}")
        print()
