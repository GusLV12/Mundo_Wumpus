from __future__ import annotations

from collections import deque
from dataclasses import dataclass, field

from .kb import KnowledgeBase, sym
from .world import Coord, Percepts, WumpusWorld


@dataclass
class TraceEntry:
    step: int
    position: Coord
    percepts: Percepts
    facts_added: list[str]
    action: str
    safe: list[Coord] = field(default_factory=list)
    dangers: list[Coord] = field(default_factory=list)


class LogicalAgent:
    def __init__(self, world: WumpusWorld) -> None:
        self.world = world
        self.position = world.start
        self.kb = KnowledgeBase(world.size, world.start)
        self.has_gold = False
        self.alive = True
        self.finished = False
        self.arrow_available = True
        self.path: list[Coord] = [world.start]
        self.trace: list[TraceEntry] = []

    def run(self, max_steps: int = 80) -> list[TraceEntry]:
        for step in range(max_steps):
            if self.finished or not self.alive:
                break
            self.step(step)
        return self.trace

    def step(self, step: int) -> TraceEntry:
        percepts = self.world.percepts_at(self.position)
        facts_added = self.kb.observe(self.position, percepts)
        action = self.decide_action(percepts)
        entry = TraceEntry(
            step=step,
            position=self.position,
            percepts=percepts,
            facts_added=facts_added,
            action=action,
            safe=sorted(self.kb.safe_cells()),
            dangers=sorted(self.kb.probable_dangers()),
        )
        self.trace.append(entry)
        self.apply_action(action)
        return entry

    def decide_action(self, percepts: Percepts) -> str:
        if percepts.glitter and not self.has_gold:
            return "tomar_oro"
        if self.has_gold:
            if self.position == self.world.start:
                return "salir"
            return f"mover:{self.next_step_to(self.world.start)}"

        shot_target = self.inferred_wumpus_target()
        if self.arrow_available and shot_target is not None:
            return f"disparar:{shot_target}"

        for coord in sorted(self.world.adjacent(self.position)):
            if coord not in self.kb.visited and self.kb.is_safe(coord) is True:
                return f"mover:{coord}"

        target = self.closest_unvisited_safe()
        if target is not None and target != self.position:
            return f"mover:{self.next_step_to(target)}"

        if self.position != self.world.start:
            return f"mover:{self.next_step_to(self.world.start)}"
        return "salir"

    def apply_action(self, action: str) -> None:
        if action == "tomar_oro":
            self.has_gold = True
            return
        if action == "salir":
            self.finished = True
            return
        if action.startswith("disparar:"):
            self.arrow_available = False
            target = parse_coord(action.split(":", 1)[1])
            if self.world.shoot(target):
                self.kb.add_fact(f"~{sym('W', target)}")
                self.kb.forward_chain()
            return
        if action.startswith("mover:"):
            target = parse_coord(action.split(":", 1)[1])
            if not self.world.in_bounds(target):
                return
            self.position = target
            self.path.append(target)
            if self.world.has_hazard(target):
                self.alive = False

    def inferred_wumpus_target(self) -> Coord | None:
        for coord in self.world.cells():
            if sym("W", coord) in self.kb.facts or self.kb.entails(sym("W", coord)).entailed:
                return coord
        return None

    def closest_unvisited_safe(self) -> Coord | None:
        safe = self.kb.safe_cells()
        queue: deque[Coord] = deque([self.position])
        parent: dict[Coord, Coord | None] = {self.position: None}
        while queue:
            coord = queue.popleft()
            if coord not in self.kb.visited and coord in safe:
                return coord
            for adj in self.world.adjacent(coord):
                if adj in safe and adj not in parent:
                    parent[adj] = coord
                    queue.append(adj)
        return None

    def next_step_to(self, target: Coord) -> Coord:
        if target == self.position:
            return self.position
        safe = self.kb.safe_cells()
        queue: deque[Coord] = deque([self.position])
        parent: dict[Coord, Coord | None] = {self.position: None}
        while queue:
            coord = queue.popleft()
            if coord == target:
                break
            for adj in self.world.adjacent(coord):
                if adj in safe and adj not in parent:
                    parent[adj] = coord
                    queue.append(adj)
        if target not in parent:
            return self.path[-2] if len(self.path) > 1 else self.position
        cursor = target
        while parent[cursor] != self.position:
            previous = parent[cursor]
            if previous is None:
                return self.position
            cursor = previous
        return cursor


def parse_coord(text: str) -> Coord:
    cleaned = text.strip().strip("()")
    left, right = cleaned.split(",")
    return int(left), int(right)
