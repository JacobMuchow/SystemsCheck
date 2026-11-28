from dataclasses import dataclass


@dataclass
class Vec2D[T: (int, float)]:
    x: T
    y: T

    def __str__(self) -> str:
        return f"({self.x},{self.y})"

    def __hash__(self) -> int:
        return self.key().__hash__()

    def key(self) -> str:
        return f"({self.x},{self.y})"

    def above(self) -> "Vec2D":
        return Vec2D(self.x, self.y-1)

    def below(self) -> "Vec2D":
        return Vec2D(self.x, self.y+1)

    def right(self) -> "Vec2D":
        return Vec2D(self.x+1, self.y)

    def left(self) -> "Vec2D":
        return Vec2D(self.x-1, self.y)


@dataclass
class Vec3D[T: (int, float)]:
    x: T
    y: T
    z: T

    def __str__(self) -> str:
        return f"({self.x},{self.y},{self.z})"

    def key(self) -> str:
        return f"({self.x},{self.y},{self.z})"


@dataclass
class Rect:
    p1: Vec2D
    p2: Vec2D

    def key(self) -> str:
        return f"{self.p1}-{self.p2}"

    def __str__(self):
        return self.key()

    def __hash__(self):
        return self.key()
