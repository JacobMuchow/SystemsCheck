import math

from missions import MissionBase
from utils.files import FileUtils


class Mission07Pt2(MissionBase):
    def run(self):
        lines = FileUtils.readLines("data/m7/input.txt")

        sums_by_load_type: dict[str, int] = {}

        for line in lines:
            tokens = line.split(" ")
            power_in = int(tokens[1])
            power_out = int(tokens[2])

            eff = math.floor(float(power_out / power_in) * 100)

            if eff < 97:
                load_str = tokens[0].split("|")[1]
                t1 = load_str[:3]
                t2 = load_str[3:6]
                t3 = load_str[6:]

                sums_by_load_type[t1] = sums_by_load_type.get(t1, 0) + eff
                sums_by_load_type[t2] = sums_by_load_type.get(t2, 0) + eff
                sums_by_load_type[t3] = sums_by_load_type.get(t3, 0) + eff

        highest = max(sums_by_load_type.values())
        print(f"Highest: {highest}")
