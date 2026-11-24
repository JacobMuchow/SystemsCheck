import math
import re
from dataclasses import dataclass

from missions import MissionBase
from utils.files import FileUtils


@dataclass
class CapacityChangeEvent:
    time: int
    delta: int


class Mission01Pt2(MissionBase):
    def run(self):

        lines = FileUtils.readLines("data/m1/input.txt")

        events: list[CapacityChangeEvent] = []
        last_event: CapacityChangeEvent = None
        cells = set()

        # There may be multiple events for one time T, so we need to merge
        # all the events into one event with a time + delta in capacity.
        # I already validated the input to ensure times only go in increasing order
        # and states always flip.
        for line in lines:
            m = re.search(r"t=([0-9]+) #([0-9]+) (disabled|enabled)", line)
            time = int(m[1])
            cell = m[2]
            enabled = m[3] == "enabled"

            if last_event and last_event.time == time:
                last_event.delta += 1 if enabled else -1
            else:
                last_event = CapacityChangeEvent(
                    time=time, delta=1 if enabled else -1)
                events.append(last_event)

            cells.add(cell)

        # Track current capacity, the T time the current capacity changed, lowest capacity seen, and duration at lowest cap.
        cur_capacity = len(cells)
        t_start = 0
        low_capacity = cur_capacity
        dur_low_cap = 0

        for event in events:
            t = event.time
            d = event.delta
            time_at_cap = t - t_start

            # Nothing changed -> only update duration at lowest capacity if relevant.
            if d == 0:
                if cur_capacity == low_capacity and time_at_cap > dur_low_cap:
                    dur_low_cap = time_at_cap
                continue

            # Capacity decreased
            elif d < 0:
                cur_capacity += d
                t_start = t
                if cur_capacity < low_capacity:
                    low_capacity = cur_capacity
                    dur_low_cap = 0
                continue

            # Capacity increased
            else:
                if cur_capacity == low_capacity and time_at_cap > dur_low_cap:
                    dur_low_cap = time_at_cap
                cur_capacity += d
                t_start = t
                continue

        # Once the log ends, we need to consider one final event which is the system reset.
        time_at_cap = last_event.time+1 - t_start
        if cur_capacity == low_capacity and time_at_cap > dur_low_cap:
            dur_low_cap = time_at_cap

        print(f"Lowest capacity: {low_capacity}")
        print(f"Duration: {dur_low_cap}")
