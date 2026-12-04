from collections import deque
import heapq
from itertools import count

from missions import MissionBase
from utils.data_classes import Vec2D
from utils.files import FileUtils

Grid = list[list[int]]

class Node:
    pos: Vec2D
    val: int
    neighbors: "Node"

class Mission09Pt2(MissionBase):
    def run(self):
        lines = FileUtils.readLines("data/m9/input.txt")

        grid, start, end = self.parseGrid(lines)
        shortest = self.findShortestPath(grid, end, start)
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

        queue: list[tuple[int, int, Vec2D]] = []
        best_cost: dict[Vec2D, int] = {}
        tiebreak = count()

        def enqueue(cost: int, pos: Vec2D):
            # skip enqueue if there was already a better path found to this pos.
            if pos in best_cost and best_cost[pos] <= cost:
                return
            
            best_cost[pos] = cost
            heapq.heappush(queue, (cost, next(tiebreak), pos))

        enqueue(0, start)
        while queue:
            cost, _, pos = heapq.heappop(queue)

            if pos == end:
                return cost

            for nbr in valid_nbrs[pos]:
                diff = grid[nbr.y][nbr.x] - grid[pos.y][pos.x]
                enqueue(cost + (5 if diff > 0 else 1), nbr)

        raise ValueError("End not found")