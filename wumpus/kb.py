from __future__ import annotations

from dataclasses import dataclass

from .logic import Clause, Literal, ResolutionResult, negate, pl_resolution
from .world import Coord, Percepts


def sym(prefix: str, coord: Coord) -> str:
    x, y = coord
    return f"{prefix}_{x}_{y}"


@dataclass(frozen=True)
class ProductionRule:
    antecedents: frozenset[Literal]
    consequent: Literal
    name: str


class KnowledgeBase:
    def __init__(self, size: int, start: Coord = (1, 1)) -> None:
        self.size = size
        self.start = start
        self.clauses: set[Clause] = set()
        self.facts: set[Literal] = set()
        self.rules: set[ProductionRule] = set()
        self.visited: set[Coord] = set()
        self.safe: set[Coord] = {start}
        self.suspected_pits: set[Coord] = set()
        self.suspected_wumpus: set[Coord] = set()
        self.inferred_pits: set[Coord] = set()
        self.inferred_wumpus: set[Coord] = set()
        self._build_static_clauses()
        self.add_fact(negate(sym("P", start)))
        self.add_fact(negate(sym("W", start)))
        self.add_fact(sym("Safe", start))

    def cells(self) -> list[Coord]:
        return [(x, y) for x in range(1, self.size + 1) for y in range(1, self.size + 1)]

    def adjacent(self, coord: Coord) -> list[Coord]:
        x, y = coord
        candidates = [(x + 1, y), (x - 1, y), (x, y + 1), (x, y - 1)]
        return [(a, b) for a, b in candidates if 1 <= a <= self.size and 1 <= b <= self.size]

    def add_clause(self, *literals: Literal) -> None:
        self.clauses.add(frozenset(literals))

    def add_fact(self, literal: Literal) -> None:
        if literal not in self.facts:
            self.facts.add(literal)
            self.add_clause(literal)

    def _build_static_clauses(self) -> None:
        cells = self.cells()
        possible_wumpus = [cell for cell in cells if cell != self.start]
        self.add_clause(*(sym("W", cell) for cell in possible_wumpus))
        for left, right in combinations_coords(possible_wumpus):
            self.add_clause(negate(sym("W", left)), negate(sym("W", right)))

        for cell in cells:
            adj = self.adjacent(cell)
            self.add_clause(negate(sym("B", cell)), *(sym("P", item) for item in adj))
            self.add_clause(negate(sym("H", cell)), *(sym("W", item) for item in adj))
            for item in adj:
                self.add_clause(negate(sym("P", item)), sym("B", cell))
                self.add_clause(negate(sym("W", item)), sym("H", cell))

            self.add_clause(sym("P", cell), sym("W", cell), sym("Safe", cell))
            self.add_clause(negate(sym("Safe", cell)), negate(sym("P", cell)))
            self.add_clause(negate(sym("Safe", cell)), negate(sym("W", cell)))

    def observe(self, coord: Coord, percepts: Percepts) -> list[str]:
        self.visited.add(coord)
        self.safe.add(coord)
        added: list[str] = []
        for literal in [
            negate(sym("P", coord)),
            negate(sym("W", coord)),
            sym("Safe", coord),
            sym("B", coord) if percepts.breeze else negate(sym("B", coord)),
            sym("H", coord) if percepts.stench else negate(sym("H", coord)),
            sym("G", coord) if percepts.glitter else negate(sym("G", coord)),
        ]:
            if literal not in self.facts:
                added.append(literal)
            self.add_fact(literal)
        added.extend(self.forward_chain())
        return added

    def forward_chain(self) -> list[str]:
        inferred: list[str] = []

        for coord in sorted(self.visited):
            has_breeze = sym("B", coord) in self.facts
            has_stench = sym("H", coord) in self.facts
            no_breeze = negate(sym("B", coord)) in self.facts
            no_stench = negate(sym("H", coord)) in self.facts

            if no_breeze and no_stench:
                for adj in self.adjacent(coord):
                    for literal in [negate(sym("P", adj)), negate(sym("W", adj)), sym("Safe", adj)]:
                        if literal not in self.facts:
                            self.add_fact(literal)
                            inferred.append(literal)
                    self.safe.add(adj)

            if has_breeze:
                for adj in self.adjacent(coord):
                    if negate(sym("P", adj)) not in self.facts and adj not in self.visited:
                        self.suspected_pits.add(adj)

            if has_stench:
                for adj in self.adjacent(coord):
                    if negate(sym("W", adj)) not in self.facts and adj not in self.visited:
                        self.suspected_wumpus.add(adj)

        for coord in self.cells():
            if sym("Safe", coord) in self.facts:
                self.safe.add(coord)
                self.suspected_pits.discard(coord)
                self.suspected_wumpus.discard(coord)
            if sym("P", coord) in self.facts:
                self.inferred_pits.add(coord)
            if sym("W", coord) in self.facts:
                self.inferred_wumpus.add(coord)

        self._infer_single_remaining_hazards(inferred)
        return inferred

    def _infer_single_remaining_hazards(self, inferred: list[str]) -> None:
        for coord in sorted(self.visited):
            if sym("B", coord) in self.facts:
                candidates = [
                    adj for adj in self.adjacent(coord)
                    if negate(sym("P", adj)) not in self.facts
                ]
                if len(candidates) == 1:
                    literal = sym("P", candidates[0])
                    if literal not in self.facts:
                        self.add_fact(literal)
                        self.inferred_pits.add(candidates[0])
                        inferred.append(literal)
            if sym("H", coord) in self.facts:
                candidates = [
                    adj for adj in self.adjacent(coord)
                    if negate(sym("W", adj)) not in self.facts
                ]
                if len(candidates) == 1:
                    literal = sym("W", candidates[0])
                    if literal not in self.facts:
                        self.add_fact(literal)
                        self.inferred_wumpus.add(candidates[0])
                        inferred.append(literal)

    def entails(self, literal: Literal, keep_trace: bool = False) -> ResolutionResult:
        return pl_resolution(self.clauses, literal, keep_trace=keep_trace)

    def is_safe(self, coord: Coord) -> bool | None:
        if coord in self.safe or sym("Safe", coord) in self.facts:
            return True
        if self.entails(sym("Safe", coord)).entailed:
            self.safe.add(coord)
            return True
        if self.entails(sym("P", coord)).entailed or self.entails(sym("W", coord)).entailed:
            return False
        return None

    def safe_cells(self) -> set[Coord]:
        for coord in self.cells():
            self.is_safe(coord)
        return set(self.safe)

    def probable_dangers(self) -> set[Coord]:
        return (self.suspected_pits | self.suspected_wumpus | self.inferred_pits | self.inferred_wumpus) - self.safe


def combinations_coords(coords: list[Coord]) -> list[tuple[Coord, Coord]]:
    pairs: list[tuple[Coord, Coord]] = []
    for index, left in enumerate(coords):
        for right in coords[index + 1:]:
            pairs.append((left, right))
    return pairs
