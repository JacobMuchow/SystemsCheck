import math

from missions import MissionBase
from utils.data_classes import Vec2D
from utils.files import FileUtils


class Mission07Pt1(MissionBase):
    def run(self):
        lines = FileUtils.readLines("data/m7/input.txt")

        sum_damaged = 0

        for line in lines:
            tokens = line.split(" ")
            power_in = int(tokens[1])
            power_out = int(tokens[2])

            eff = math.floor(float(power_out / power_in) * 100)

            if eff < 97:
                sum_damaged += eff

        print(f"Sum damanged: {sum_damaged}")
