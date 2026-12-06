from dataclasses import dataclass
import heapq
from itertools import count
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
    job: Job
    machine: int
    tool: int
    dur: int
    done: bool

@dataclass
class Part:
    id: int
    pos: Vec2D

@dataclass
class Machine:
    id: int
    pos: Vec2D
    in_use: bool
    free_at: int

@dataclass
class Tool:
    id: int
    pos: Vec2D
    in_use: bool
    free_at: int

    def __hash__(self):
        return self.id

@dataclass
class Action():
    job: Job
@dataclass
class OperationAction(Action):
    op: Operation
@dataclass
class MachineFreeAction(Action):
    machine: Machine
@dataclass
class ToolReturnAction(Action):
    tool: Tool
# @dataclass
# class PartMoveAction(Action):
#     part: Part

def actionRank(action: Action):
    if isinstance(action, MachineFreeAction):
        return 1
    # if isinstance(action, PartMoveAction):
    #     return 2
    if isinstance(action, ToolReturnAction):
        return 3
    if isinstance(action, OperationAction):
        return 4
    
        

GRID_W = 5
GRID_H = 5
STAGING_POS = Vec2D(0, 0)

class Mission10Pt2(MissionBase):
    machines: dict[int, Machine]
    tools: dict[int, Tool]
    parts: dict[int, Part]

    def run(self):
        lines = FileUtils.readLines("data/m10/test.txt")

        jobs = self.parseJobs(lines)
        self.machines = self.loadMachines()
        self.tools = {} # We can lazily load these.
        self.parts = { job.id: Part(job.id, STAGING_POS) for job in jobs }

        total_duration = self.processAllJobs(jobs)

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
                job=job,
                machine=int(m[2]),
                tool=int(m[3]),
                dur=int(m[4]),
                done=False
            )
            job.ops.append(op)

        return jobs

    def loadMachines(self) -> dict[int, Machine]:
        """Essentiallly giving me a dict of machine ID -> pos"""
        machines: dict[int, Machine] = {}
        x = 1
        y = 0
        for i in range(1, 25):
            machines[i] = Machine(i, Vec2D(x, y), in_use=False, free_at=0)
            x += 1
            if x >= GRID_W:
                x = 0
                y += 1

        return machines

    def getTool(self, id: int) -> Tool:
        """Returns tool (and its pos), initialize to 0,0 if DNE."""
        if not id in self.tools:
            self.tools[id] = Tool(id, STAGING_POS, in_use=False, free_at=0)
        return self.tools[id]

    def processAllJobs(self, jobs: list[Job]) -> int:
        """Process all ops for job, returning total duration."""

        # incomplete_jobs = list(jobs)
        # while incomplete_jobs:

        queue: list[tuple[int, int, int, int, Action]] = []
        tiebreak = count()
        t = 0
        i = 0

        def enqueue(sch_t: int, action: Action):
            heapq.heappush(queue, (sch_t, actionRank(action), action.job.id, next(tiebreak), action))

        # Enqueue 1st op of all jbos to start
        for job in jobs:
            enqueue(0, OperationAction(job, job.ops[0]))

        while queue:
            t, _, _, _, action = heapq.heappop(queue)

            # Handle operation
            if isinstance(action, OperationAction):
                op = action.op
                machine = self.machines[op.machine]
                tool = self.getTool(op.tool)

                if not op.done:
                    print(f"\nt={t}: op start. job={op.job.id}, op={op.id}")
                    # if machine or tool is in use, enqueue one tick behind the next action.
                    # this forces other things to process. It's time t will be advanced to
                    # whatever last value was.
                    if machine.in_use and tool.in_use:
                        next_t = max(machine.free_at, tool.free_at)
                        print(f"Machine and tool in use, re-checking at t={next_t} (mach={machine.free_at}, tool={tool.free_at})")
                        enqueue(next_t, action)
                        i += 1
                        continue
                    elif machine.in_use:
                        print(f"Machine in use, re-checking at t={machine.free_at}")
                        enqueue(machine.free_at, action)
                        i += 1
                        continue
                    elif tool.in_use:
                        print(f"Tool in use, re-checking at t={tool.free_at}")
                        enqueue(tool.free_at, action)
                        i += 1
                        continue

                    # Claim the machine & tool
                    machine.in_use = True
                    tool.in_use = True

                    # Move the tool
                    t += tool.pos.dist(machine.pos)
                    tool.pos = machine.pos

                    # Run the op
                    t += op.dur
                    op.done = True
                    machine.free_at = t
                    tool.free_at = t + tool.pos.dist(STAGING_POS)

                    # Release is done in next scheduled action, so in-between actions run in "parallel".
                    enqueue(t, action)

                # Op is done.
                else:
                    print(f"\nt={t}: op end. job={op.job.id}, op={op.id}")
                    machine.in_use = False
                    machine.free_at = 0

                    # Return tool
                    enqueue(t + tool.pos.dist(STAGING_POS), ToolReturnAction(action.job, tool))

                    # Enqueue next op (which serves as moving the part)
                    if op.id < len(op.job.ops):
                        next_op = op.job.ops[op.id] #ids are 1-indexed so this is OK.
                        next_machine = self.machines[next_op.machine]
                        dist_to_next_machine = machine.pos.dist(next_machine.pos)
                        next_t = t + dist_to_next_machine

                        print(f"Enqueing next op ({next_op.id}) for t={next_t}")
                        enqueue(t + dist_to_next_machine, OperationAction(action.job, next_op))
                    

            elif isinstance(action, ToolReturnAction):
                print(f"\nt={t}: tool return. job={action.job.id}, tool={tool.id}")
                tool = action.tool
                tool.in_use = False
                tool.free_at = 0
                tool.pos = STAGING_POS

            i += 1

        return t


            