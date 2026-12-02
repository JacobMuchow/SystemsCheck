from collections import deque
from functools import cache
import math
import re

from missions import MissionBase
from utils.data_classes import Rect, Vec2D
from utils.files import FileUtils


class Mission05Pt2(MissionBase):
    def run(self):
        lines = FileUtils.readLines("data/m5/input.txt")
        unmerged_rects: list[Rect] = []

        for line in lines:
            print(line)

            m = re.search(
                "([0-9]+),([0-9]+) ([0-9]+),([0-9]+) ([0-9]+),([0-9]+) ([0-9]+),([0-9]+)", line)
            rect = Rect(p1=Vec2D(int(m[1]), int(m[2])),
                        p2=Vec2D(int(m[5]), int(m[6])))
            unmerged_rects.append(rect)

        grid_w = 0
        grid_h = 0
        for rect in unmerged_rects:
            grid_w = max(grid_w, rect.p1.x+1, rect.p2.x+1)
            grid_h = max(grid_h, rect.p1.y+1, rect.p2.y+1)

        grid: list[list[str]] = [
            ["."] * grid_w for _ in range(grid_h)]

        self.mergeRects(grid, unmerged_rects)
        self.printGrid(grid)

        border_count = self.countBorder(grid)
        print(f"Border count: {border_count}")

        corners = self.findCorners(grid)
        print(f"Num corners: {len(corners)}")
        print("Corners:")
        for corner in corners:
            print(f"{corner}")

        corners.insert(0, Vec2D(0, 0))

        best_order_dist = self.heldKarp(corners)

        print(f"Best order dist: {best_order_dist}")

        total_cost = border_count + best_order_dist
        print(f"Total cost: {total_cost}")

    def mergeRects(self, grid: list[list[str]], rects: list[Rect]):
        def updateCell(grid: list[list[str]], x: int, y: int, desired: str):
            current = grid[y][x]

            if desired == '#':
                if current == '.' or current == '#':
                    grid[y][x] = '#'
                else:
                    # Already space, remains a space.
                    pass
            elif desired == ' ':
                grid[y][x] = ' '
            else:
                raise ValueError(f'Invalid target value given: {desired}')

        for rect in rects:
            for x in range(rect.p1.x, rect.p2.x+1):
                updateCell(grid, x, rect.p1.y, '#')
                updateCell(grid, x, rect.p2.y, '#')
            for y in range(rect.p1.y+1, rect.p2.y):
                updateCell(grid, rect.p1.x, y, '#')
                updateCell(grid, rect.p2.x, y, '#')
                for x in range(rect.p1.x+1, rect.p2.x):
                    updateCell(grid, x, y, ' ')

    def findCorners(self, grid: list[list[str]]):
        corners: list[Vec2D] = []
        visited: set[Vec2D] = set()

        for y in range(0, len(grid)):
            for x in range(0, len(grid[y])):
                cell = grid[y][x]
                pos = Vec2D(x, y)

                if (cell == "#" or cell == " ") and not pos in visited:
                    corners.append(pos)

                    queue: deque[Vec2D] = deque([pos])

                    while len(queue) > 0:
                        pos = queue.popleft()

                        if pos.x < 0 or pos.x >= len(grid[y]) or pos.y < 0 or pos.y >= len(grid):
                            continue
                        if grid[pos.y][pos.x] == ".":
                            continue
                        if pos in visited:
                            continue

                        visited.add(pos)
                        queue.extend(
                            [pos.right(), pos.below(), pos.left(), pos.above()])

        return corners

    def heldKarp(self, corners: list[Vec2D]) -> int:
        n = len(corners)
        all_visited = (1 << n) - 1  # bitmask where 1 = visited

        def distance(i: int, j: int):
            ci = corners[i]
            cj = corners[j]
            return abs(ci.x - cj.x) + abs(ci.y - cj.y)

        @cache
        def solve(current: int, visited: int):
            if visited == all_visited:
                return distance(current, 0)

            best = math.inf

            for i in range(n):
                # Point already visited (rep'd in bitmask) -> skip
                if visited & (1 << i):
                    continue

                cost = distance(current, i) + solve(i, visited | (1 << i))

                best = min(best, cost)

            return best

        return solve(0, 1)

    def countBorder(self, grid: list[list[str]]):
        border_count = 0
        for y in range(0, len(grid)):
            for x in range(0, len(grid[0])):
                if grid[y][x] == '#':
                    border_count += 1
        return border_count

    def printGrid(self, grid: list[list[str]]):
        for line in grid:
            print("".join(line))
        print()
