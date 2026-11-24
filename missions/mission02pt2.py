from dataclasses import dataclass
import math

from missions import MissionBase
from utils.data_classes import Vec2D
from utils.files import FileUtils


@dataclass
class QueueItem:
    pos: Vec2D
    path_cost: int
    path: list[Vec2D]


class Mission02Pt2(MissionBase):
    def run(self):
        grid = FileUtils.readLines("data/m2/input.txt")
        for row in grid:
            print(row)

        start = Vec2D(x=0, y=0)
        goal = self.find_goal(grid)
        print(f"\nGoal: {goal}")
        battery_costs = self.build_cost_map(grid)

        visited: dict[str, int] = {}
        queue: list[QueueItem] = [QueueItem(start, 0, [start])]
        lowest_cost = math.inf

        while len(queue) > 0:
            item = queue.pop(0)
            pos = item.pos
            path_cost = item.path_cost
            path = item.path

            # Hit goal
            if pos == goal and path_cost < lowest_cost:
                lowest_cost = path_cost
                continue

            # Out of bounds
            if pos.x < 0 or pos.x >= len(grid[0]) or pos.y < 0 or pos.y >= len(grid):
                continue

            # Hit a crate
            if grid[pos.y][pos.x] == "#":
                continue

            # Already visited on shorter path
            if pos.key() in visited and visited[pos.key()] <= path_cost:
                continue

            # Mark visited
            visited[pos.key()] = path_cost

            # Enqueue all 4 directions
            def enqueue(pos: Vec2D):
                queue.append(QueueItem(pos=pos, path_cost=path_cost +
                             battery_costs.get(pos.key(), 0), path=path + [pos]))

            enqueue(pos.right())
            enqueue(pos.below())
            enqueue(pos.left())
            enqueue(pos.above())

        print(f"Lowest cost path: {lowest_cost}\n")

    def find_goal(self, grid: list[str]) -> Vec2D:
        for y in range(len(grid)-1, 0, -1):
            for x in range(len(grid[0])-1, 0, -1):
                if grid[y][x] == "*":
                    return Vec2D(x, y)
        raise ValueError("Goal not found")

    def build_cost_map(self, grid: list[str]) -> dict[str, int]:
        cost_map: dict[str, int] = {}

        for y in range(0, len(grid)):
            for x in range(0, len(grid[0])):
                pos = Vec2D(x, y)
                cost_map[pos.key()] = self.cost_at_pos(grid, pos)

        return cost_map

    def cost_at_pos(self, grid: list[str], pos: Vec2D) -> int:
        offsets = [
            [-1, -1], [0, -1], [1, -1],
            [-1,  0],          [1,  0],
            [-1,  1], [0,  1], [1,  1],
        ]

        for off in offsets:
            pr = Vec2D(pos.x + off[0], pos.y + off[1])
            if pr.x < 0 or pr.x >= len(grid[0]) or pr.y < 0 or pr.y >= len(grid):
                continue
            if grid[pr.y][pr.x] == '#':
                return 2

        return 1
