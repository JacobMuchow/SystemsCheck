from dataclasses import dataclass
import re

from missions import MissionBase
from utils.data_classes import Vec2D
from utils.files import FileUtils

@dataclass
class Job:
    id: int
    ops: list["Operation"]

@dataclass
class Operation:
    id: int
    machine: int
    tool: int
    dur: int

@dataclass
class Machine:
    id: int
    pos: Vec2D

@dataclass
class Tool:
    id: int
    pos: Vec2D

    def __hash__(self):
        return self.id

GRID_W = 5
GRID_H = 5
STAGING_POS = Vec2D(0, 0)

class Mission10Pt1(MissionBase):
    machines: dict[int, Machine]
    tools: dict[int, Tool]

    def run(self):
        lines = FileUtils.readLines("data/m10/input.txt")

        jobs = self.parseJobs(lines)
        self.machines = self.loadMachines()
        self.tools = {} # We can lazily load these.

        total_duration = 0
        for job in jobs:
            total_duration += self.processJob(job)

        print(f"Total duration: {total_duration}")

    def parseJobs(self, lines: list[str]) -> list[Job]:
        jobs: list[Job] = []
        job: Job | None = None

        for line in lines:
            if not line:
                job = None
                continue

            if not job:
                m = re.search(r'^J([0-9]+)$', line)
                if m is None:
                    raise ValueError(f"Expected job ID in line: " + line)
                job = Job(id=int(m[1]), ops=[])
                jobs.append(job)
                continue

            m = re.search(r'^OP([0-9]+) M([0-9]+) T([0-9]+) D([0-9]+)$', line)
            if m is None:
                raise ValueError(f"Expected operation info in line: " + line)
            op = Operation(
                id=int(m[1]),
                machine=int(m[2]),
                tool=int(m[3]),
                dur=int(m[4])
            )
            job.ops.append(op)

        return jobs

    def loadMachines(self) -> dict[int, Machine]:
        """Essentiallly giving me a dict of machine ID -> pos"""
        machines: dict[int, Machine] = {}
        x = 1
        y = 0
        for i in range(1, 25):
            machines[i] = Machine(i, Vec2D(x, y))
            x += 1
            if x >= GRID_W:
                x = 0
                y += 1

        return machines

    def getTool(self, id: int) -> Tool:
        """Returns tool (and its pos), initialize to 0,0 if DNE."""
        return self.tools.get(id, Tool(id, STAGING_POS))

    def processJob(self, job: Job) -> int:
        """Process all ops for job, returning total duration."""
        part_pos = STAGING_POS
        duration = 0
        # Map tools to scheduled return times.
        tool_return_times: dict[Tool, int] = {}

        for op in job.ops:
            machine = self.machines[op.machine]

            # 1. Check if tool was scheduled for return and if we need to wait for it.   
            tool = self.getTool(op.tool)

            if tool in tool_return_times:
                return_time = tool_return_times[tool]
                # Await tool return
                if return_time > duration:
                    duration = return_time

            # in any case, tool should be at staging. I don't have a mechanism
            # that moves it back at the right moment currently.
            tool.pos = STAGING_POS

            # 2. move tool + part to machine
            # (they move concurrenly, so time taken is max dist) 
            tool_time = tool.pos.dist(machine.pos)
            part_time = part_pos.dist(machine.pos)
            ready_time = max(tool_time, part_time)
            duration += ready_time

            tool.pos = machine.pos
            part_pos = machine.pos

            # 3. Perform op
            duration += op.dur

            # 4. Set a time that tool would be returned. On following
            # iterations we may need to await one.
            tool_return_times[tool] = duration + tool.pos.dist(STAGING_POS)

        # Return part to staging.
        duration += part_pos.dist(STAGING_POS)
        part_pos = STAGING_POS

        # Also return all tools in parallel.
        for tool, return_time in tool_return_times.items():
            duration = max(duration, return_time)
            tool.pos = STAGING_POS

        return duration