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

    def claimKey(self) -> str:
        return f"{self.job.id}.{self.id}"

@dataclass
class Part:
    id: int
    pos: Vec2D
    status: int
    free_at: int

@dataclass
class Machine:
    id: int
    pos: Vec2D
    status: int
    claim: str | None
    free_at: int

@dataclass
class Tool:
    id: int
    pos: Vec2D
    status: int
    claim: str | None
    free_at: int

    def __hash__(self):
        return self.id

IDLE = 0
MOVING = 1
IN_USE = 2

@dataclass
class Action():
    job: Job
@dataclass
class PrepareOpAction(Action):
    op: Operation
@dataclass
class ProcessOpAction(Action):
    op: Operation
@dataclass
class EndOpAction(Action):
    op: Operation
@dataclass
class MachineFreeAction(Action):
    machine: Machine
@dataclass
class ToolMoveAction(Action):
    tool: Tool
    pos: Vec2D
    free_after: bool
@dataclass
class PartMoveAction(Action):
    part: Part
    pos: Vec2D

def actionRank(action: Action):
    if isinstance(action, MachineFreeAction):
        return 1
    if isinstance(action, PartMoveAction):
        return 2
    if isinstance(action, ToolMoveAction):
        return 3
    if isinstance(action, EndOpAction):
        return 4
    if isinstance(action, PrepareOpAction):
        return 5
    if isinstance(action, ProcessOpAction):
        return 6
    raise ValueError(f"Unknown action type: {action.__class__.__name__}")
    
        

GRID_W = 5
GRID_H = 5
STAGING_POS = Vec2D(0, 0)

class Mission10Pt2(MissionBase):
    machines: dict[int, Machine]
    tools: dict[int, Tool]
    parts: dict[int, Part]

    def run(self):
        lines = FileUtils.readLines("data/m10/input.txt")

        jobs = self.parseJobs(lines)
        self.machines = self.loadMachines()
        self.tools = {} # We can lazily load these.
        self.parts = { job.id: Part(job.id, STAGING_POS, status=IDLE, free_at=0) for job in jobs }

        total_duration = self.processAllJobs(jobs)

        # Tried 16146 -> failed.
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
            machines[i] = Machine(i, Vec2D(x, y), status=IDLE, claim=None, free_at=0)
            x += 1
            if x >= GRID_W:
                x = 0
                y += 1

        return machines

    def getTool(self, id: int) -> Tool:
        """Returns tool (and its pos), initialize to 0,0 if DNE."""
        if not id in self.tools:
            self.tools[id] = Tool(id, STAGING_POS, status=IDLE, claim=None, free_at=0)
        return self.tools[id]

    def processAllJobs(self, jobs: list[Job]) -> int:
        """Process all ops for job, returning total duration."""

        queue: list[tuple[int, int, int, int, Action]] = []
        tiebreak = count()
        t = 0
        i = 0

        def enqueue(sch_t: int, action: Action):
            heapq.heappush(queue, (sch_t, actionRank(action), action.job.id, next(tiebreak), action))

        # Enqueue 1st op of all jbos to start
        for job in jobs:
            enqueue(0, PrepareOpAction(job, job.ops[0]))

        while queue:
            t, _, _, _, action = heapq.heappop(queue)
            job = action.job

            # Handle operation
            if isinstance(action, PrepareOpAction):
                self.handlePrepareOpAction(t, action, enqueue)
            elif isinstance(action, ProcessOpAction):
                self.handleProcessOpAction(t, action, enqueue)
            elif isinstance(action, EndOpAction):
                self.handleEndOpAction(t, action, enqueue)
            elif isinstance(action, ToolMoveAction):
                self.handleToolMoveAction(t, action)
            elif isinstance(action, PartMoveAction):
                self.handlePartMoveAction(t, action)

            i += 1

        print("\n\nRemaning queue:")
        while queue:
            t, _, _, _, action = heapq.heappop(queue)
            print(f"t={t}, action={action}")

        return t

    def handlePrepareOpAction(self, t: int, action: PrepareOpAction, enqueue):
        op = action.op
        job = action.job
        machine = self.machines[op.machine]
        tool = self.getTool(op.tool)
        part = self.parts[op.job.id]
        claim_key = f"{op.job.id}.{op.id}"
        print(f"\nt={t}: prepare op. op={claim_key}")

        deps_free, t_retry = self.areOpDepsFree(op)
        if not deps_free:
            print(f"Deps not free, retrying at t={t_retry}")
            enqueue(t_retry, action)
            return

        # Claim the deps
        machine.claim = claim_key
        tool.claim = claim_key

        # Enqueue part & tools moves
        t_part_ready = t
        t_tool_ready = t
        if part.pos != machine.pos:
            t_part_ready = t + part.pos.dist(machine.pos)
            part.status = MOVING
            enqueue(t_part_ready, PartMoveAction(job, part, machine.pos))
            print(f"Moving part to machine, arrives at t={t_part_ready}")
        else:
            print(f"Part already at machine.")
        if tool.pos != machine.pos:
            t_tool_ready = t + tool.pos.dist(machine.pos)
            tool.status = MOVING
            enqueue(t_tool_ready, ToolMoveAction(job, tool, machine.pos, free_after=False))
            print(f"Moving tool to machine, arrives at t={t_tool_ready}, (prev pos: {tool.pos})")
        else:
            print(f"Tool already at machine.")

        # Then the operation itself
        t_start = max(t_part_ready, t_tool_ready)

        # Set free_at times optimistically
        machine.free_at = t_start + op.dur
        tool.free_at = t_start + op.dur + tool.pos.dist(STAGING_POS)
        part.free_at = t_start + op.dur

        print(f"Scheduling job start: t={t_start}")
        enqueue(t_start, ProcessOpAction(op.job, op))

    def handleProcessOpAction(self, t: int, action: ProcessOpAction, enqueue):
        op = action.op
        job = action.job
        machine = self.machines[op.machine]
        tool = self.getTool(op.tool)
        part = self.parts[job.id]


        # We don't really do anything, this is just here for testing sanity so I
        # can see the time of each hypothetical action in logs.
        next_t = t + op.dur
        print(f"\nt={t}. processing op {op.claimKey()} for dur={op.dur}. Ends at t={next_t}")

        part.status = IN_USE
        tool.status = IN_USE
        machine.status = IN_USE

        enqueue(next_t, EndOpAction(job, op))

    def handleEndOpAction(self, t: int, action: EndOpAction, enqueue):
        op = action.op
        job = action.job
        machine = self.machines[op.machine]
        tool = self.getTool(op.tool)
        part = self.parts[job.id]

        print(f"\nt={t}: op end. op={op.claimKey()}")

        # Update statuses & claims
        machine.status = IDLE
        machine.claim = None
        machine.free_at = 0
        part.status = IDLE

        # Start moving tool back to staging.
        tool_t = t + tool.pos.dist(STAGING_POS)
        tool.status = MOVING
        tool.free_at = tool_t
        print(f"Moving tool back to staging, expected at t={tool_t}")
        enqueue(tool_t, ToolMoveAction(job, tool, STAGING_POS, free_after=True))

        # Enqueue next op
        if op.id < len(op.job.ops):
            next_op = op.job.ops[op.id] #ids are 1-indexed so this is OK.
            next_machine = self.machines[next_op.machine]
            next_tool = self.getTool(next_op.tool)
            dist_to_next_machine = machine.pos.dist(next_machine.pos)
            next_t = t + dist_to_next_machine

            # If next machine & tool are free, we can move the part there. 
            # Else it goes back to staging.
            deps_free, _ = self.areOpDepsFree(next_op)
            if not deps_free:
                part_t = t + part.pos.dist(STAGING_POS)
                part.status = MOVING
                part.free_at = part_t
                print(f"Moving part back to staging. Arrives at t={part_t}")
                enqueue(part_t, PartMoveAction(job, part, STAGING_POS))

                # we can also start the tool move
                # tool_t = t + next_tool.pos()
                # ACTUALLY: this needs to handle tiebreakers correctly, not just assume the next
                # op gets the tool. A higher rated Job ID might be awaiting it. Tells me we need
                # to enquque PrepareOp instead maybe to our queue handles ties.
                # but this might imply other changes.


            else:
                print(f"Moving part to next machine. Arrives at t={next_t}")
                next_tool = self.getTool(next_op.tool)
                print(f"Next tool: {next_tool}")
                part.status = MOVING
                part.free_at = next_t
                enqueue(next_t, PartMoveAction(job, part, next_machine.pos))

            print(f"Enqueing next op ({next_op.claimKey()}) for t={next_t}")
            enqueue(t + dist_to_next_machine, PrepareOpAction(action.job, next_op))

        else:
            # Part must return to staging at the end.
            part_t = t + part.pos.dist(STAGING_POS)
            part.status = MOVING
            part.free_at = part_t
            print(f"Job finished, returning part to staging. Expected at t={part_t}")
            enqueue(part_t, PartMoveAction(job, part, STAGING_POS))

    def handleToolMoveAction(self, t: int, action: ToolMoveAction):
        tool = action.tool
        print(f"\nt={t}: tool move. job={action.job.id}, tool={tool.id}, free_after={action.free_after}")

        tool.pos = action.pos
        tool.status = IDLE

        if action.free_after:
            tool.claim = None
            tool.free_at = 0

    def handlePartMoveAction(self, t: int, action: PartMoveAction):
        print(f"\nt={t}: part move. job={action.job.id}")
        part = action.part

        part.pos = action.pos
        part.status = IDLE
        part.free_at = 0

    def areOpDepsFree(self, op: Operation) -> tuple[bool, int]:
        machine = self.machines[op.machine]
        tool = self.getTool(op.tool)
        part = self.parts[op.job.id]
        claim_key = op.claimKey()

        if part.status != IDLE:
            print(f"Part status is {part.status}, free at t={part.free_at}")
            return (False, part.free_at)

        if machine.claim and machine.claim != claim_key:
            print(f"Machine in use, claimed by {machine.claim}, free at t={machine.free_at}")
            return (False, machine.free_at)
        
        if tool.claim and tool.claim != claim_key:
            print(f"Tool in use, claimed by {tool.claim}, free at t={tool.free_at}")
            return (False, tool.free_at)

        return (True, 0)