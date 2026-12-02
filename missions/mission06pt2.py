import math
from dataclasses import dataclass

from missions import MissionBase
from utils.data_classes import Vec2D
from utils.files import FileUtils


@dataclass
class Object:
    p: Vec2D[int]
    v: Vec2D[int]


class Mission06Pt2(MissionBase):
    def run(self):
        lines = FileUtils.readLines("data/m6/input.txt")

        ship = Object(p=Vec2D(0, 0), v=Vec2D(0, 1))
        asteroids: list[Object] = []

        for line in lines:
            tokens = line.split(" ")
            pos_tokens = tokens[0].split(",")
            vel_tokens = tokens[1].split(",")

            asteroids.append(Object(
                p=Vec2D(int(pos_tokens[0]), int(pos_tokens[1])),
                v=Vec2D(int(vel_tokens[0]), int(vel_tokens[1]))
            ))

        least_collisions = math.inf

        for dx in range(-10, 11):
            ship.p.x = dx
            collisions = self.countCollisions(ship, asteroids)
            least_collisions = min(least_collisions, collisions)

        print(f"Least collisions: {least_collisions}")

    def countCollisions(self, ship: Object, asteroids: list[Object]) -> int:
        collisions = 0
        for asteroid in asteroids:
            if self.collides(asteroid, ship):
                collisions += 1
        return collisions

    def collides(self, asteroid: Object, ship: Object) -> bool:
        # x is always 0, so solve for t where Ax = 0
        dx = ship.p.x - asteroid.p.x

        # Must divide evenly
        if dx % asteroid.v.x != 0:
            return False

        t = dx / asteroid.v.x
        if t < 0:
            return False

        # Now compute y for each of ship & asteroid and compare.
        ys = ship.p.y + (ship.v.y * t)
        ya = asteroid.p.y + (asteroid.v.y * t)

        return ys == ya
