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

GRID_W = 5
GRID_H = 5
STAGING_POS = Vec2D(0, 0)

class Mission10Pt1(MissionBase):
    machines: dict[int, Machine]
    tools: dict[int, Tool]

    def run(self):
        lines = FileUtils.readLines("data/m10/test.txt")

        jobs = self.parseJobs(lines)
        self.machines = self.loadMachines()
        self.tools = {} # We can lazily load these.

        total_duration = 0
        for job in jobs:
            dur = self.processJob(job)
            print(f"J{job.id} dur: {dur}")

            total_duration += dur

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

        for op in job.ops:
            machine = self.machines[op.machine]

            # 1. move tool + part to machine
            # (they move concurrenly, so time taken is max dist)    
            tool = self.getTool(op.tool)

            tool_time = tool.pos.dist(machine.pos)
            part_time = part_pos.dist(machine.pos)
            ready_time = max(tool_time, part_time)
            duration += ready_time
            print(f"\nt={duration}, ready_time={ready_time}, tool_time={tool_time}, part_time={part_time}")

            tool.pos = machine.pos
            part_pos = machine.pos

            # 2. Perform op
            duration += op.dur
            print(f"t={duration} after op")

            # 3. Return tool to origin
            duration += tool.pos.dist(STAGING_POS)
            tool.pos = STAGING_POS
            print(f"t={duration} tool returned.")

        return duration