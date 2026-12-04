from collections import deque
import heapq

from missions import MissionBase
from utils.data_classes import Vec2D
from utils.files import FileUtils

Grid = list[list[int]]

class Node:
    pos: Vec2D
    val: int
    neighbors: "Node"

class Mission09Pt1(MissionBase):
    def run(self):
        lines = FileUtils.readLines("data/m9/input.txt")

        grid, start, end = self.parseGrid(lines)
        shortest = self.findShortestPath(grid, start, end)
        print(f"Shortest path: {shortest}")


    def parseGrid(self, lines: list[str]) -> tuple[Grid, Vec2D, Vec2D]:
        grid: Grid = []
        for line in lines:
            grid.append(line.split(" "))

        def find(grid: Grid, char: str) -> Vec2D:
            for y in range(0, len(grid)):
                for x in range(0, len(grid[0])):
                    if grid[y][x] == char:
                        return Vec2D(x, y)
            raise ValueError("Char not found in grid: " + char)

        start = find(grid, "^")
        end = find(grid, "*")

        def value(char: str) -> int:
            if char in ["^", "*"]:
                return 0
            return int(char)

        num_grid = [[value(char) for char in row] for row in grid]
        return (num_grid, start, end)

    def findValidNeighborsForAllPositions(self, grid: Grid) -> dict[Vec2D, list[Vec2D]]:
        valid_neighors: dict[Vec2D, list[Vec2D]] = {}

        def isValid(pos: Vec2D, nbr: Vec2D):
            if nbr.x < 0 or nbr.x >= len(grid[0]) or nbr.y < 0 or nbr.y >= len(grid):
                return False
            delta = grid[nbr.y][nbr.x] - grid[pos.y][pos.x]
            return delta in [-1, 0, 1]
            
        
        for y in range(0, len(grid)):
            for x in range(0, len(grid[0])):
                pos = Vec2D(x, y)
                nbrs = [pos.upLeft(), pos.up(), pos.upRight(), pos.left(), pos.right(), pos.downLeft(), pos.down(), pos.downRight()]
                valid_neighors[pos] = [nbr for nbr in nbrs if isValid(pos, nbr)]

        return valid_neighors

    def findShortestPath(self, grid: Grid, start: Vec2D, end: Vec2D) -> int:
        valid_nbrs = self.findValidNeighborsForAllPositions(grid)

        queue: deque[tuple[int, Vec2D]] = deque([(0, start)])
        visited: set[Vec2D] = set()

        while queue:
            steps, pos = queue.popleft()
            if pos in visited:
                continue

            if pos == end:
                return steps

            visited.add(pos)

            for nbr in valid_nbrs[pos]:
                queue.append((steps+1, nbr))

        return ValueError("End not found")