import re

from missions import MissionBase
from utils.data_classes import Rect, Vec2D
from utils.files import FileUtils


class Mission05Pt1(MissionBase):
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

        for i in range(0, len(unmerged_rects)):
            rect = unmerged_rects[i]
            for x in range(rect.p1.x, rect.p2.x+1):
                updateCell(grid, x, rect.p1.y, '#')
                updateCell(grid, x, rect.p2.y, '#')
            for y in range(rect.p1.y+1, rect.p2.y):
                updateCell(grid, rect.p1.x, y, '#')
                updateCell(grid, rect.p2.x, y, '#')
                for x in range(rect.p1.x+1, rect.p2.x):
                    updateCell(grid, x, y, ' ')

        self.printGrid(grid)

        border_count = 0
        for y in range(0, grid_h):
            for x in range(0, grid_w):
                if grid[y][x] == '#':
                    border_count += 1

        print(f"Border count: {border_count}")

    def printGrid(self, grid: list[list[str]]):
        for line in grid:
            print("".join(line))
        print()
