from dataclasses import dataclass
import math

from missions import MissionBase
from utils.data_classes import Vec2D
from utils.files import FileUtils


@dataclass
class QueueItem:
    pos: Vec2D
    steps: int


class Mission02Pt1(MissionBase):
    def run(self):
        grid = FileUtils.readLines("data/m2/input.txt")
        for row in grid:
            print(row)

        start = Vec2D(x=0, y=0)
        goal = self.find_goal(grid)
        print(f"\nGoal: {goal}")

        visited: dict[str, int] = {}
        queue: list[QueueItem] = [QueueItem(start, 0)]
        shortest = math.inf

        while len(queue) > 0:
            item = queue.pop(0)
            pos = item.pos
            steps = item.steps

            # Hit goal
            if pos.x == goal.x and pos.y == goal.y:
                shortest = min(shortest, steps)
                continue

            # Out of bounds
            if pos.x < 0 or pos.x >= len(grid[0]) or pos.y < 0 or pos.y >= len(grid):
                continue

            # Hit a crate
            if grid[pos.y][pos.x] == "#":
                continue

            # Already visited on shorter path
            if pos.key() in visited and visited[pos.key()] <= steps:
                continue

            # Mark visited
            visited[pos.key()] = steps

            # Enqueue all 4 directions
            queue.append(QueueItem(pos.right(), steps+1))
            queue.append(QueueItem(pos.below(), steps+1))
            queue.append(QueueItem(pos.above(), steps+1))
            queue.append(QueueItem(pos.left(), steps+1))

        print(f"Shorted path: {shortest}")

    def find_goal(self, grid: list[str]) -> Vec2D:
        for y in range(len(grid)-1, 0, -1):
            for x in range(len(grid[0])-1, 0, -1):
                if grid[y][x] == "*":
                    return Vec2D(x, y)
        raise ValueError("Goal not found")
