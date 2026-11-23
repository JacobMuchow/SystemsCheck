from missions import MissionBase
from utils.files import FileUtils

import re


class Mission01Pt1(MissionBase):
    def run(self):
        lines = FileUtils.readLines("data/m1/input.txt")

        cells: dict[str, tuple[bool, int]] = {}
        longest_disabled_cell = ""
        longest_disabled_time = 0
        t = 0

        for line in lines:
            m = re.search(r"t=([0-9]+) #([0-9]+) (disabled|enabled)", line)
            t = int(m[1])
            cell = m[2]
            enabled = m[3] == "enabled"

            cell_info = cells.get(cell, [True, 0])
            prev_enabled = cell_info[0]
            prev_t = cell_info[1]

            # ignore if no change in status.
            if prev_enabled == enabled:
                continue

            if enabled:
                t_disabled = t - prev_t
                if t_disabled > longest_disabled_time:
                    longest_disabled_time = t_disabled
                    longest_disabled_cell = cell

            cells[cell] = [enabled, t]

        # After the loop exits, we need to reset all disabled cells back to enabled and check those deltas too.
        t += 1
        for cell, cell_info in enumerate(cells.items()):
            enabled = cell_info[0]
            last_t = cell_info[1]

            if not enabled:
                t_disabled = t - last_t
                if t_disabled > longest_disabled_time:
                    longest_disabled_time = t_disabled
                    longest_disabled_cell = cell

        print(f"Longest diabled cell: {longest_disabled_cell}")
        print(f"Disabled for: {longest_disabled_time}")
