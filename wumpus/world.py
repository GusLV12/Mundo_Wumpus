from __future__ import annotations

from dataclasses import dataclass
import json
import random
from pathlib import Path
from typing import Iterable

Coord = tuple[int, int]


@dataclass(frozen=True)
class Percepts:
    breeze: bool = False
    stench: bool = False
    glitter: bool = False
    bump: bool = False
    scream: bool = False

    def labels(self) -> list[str]:
        labels: list[str] = []
        if self.breeze:
            labels.append("brisa")
        if self.stench:
            labels.append("hedor")
        if self.glitter:
            labels.append("resplandor")
        if self.bump:
            labels.append("golpe")
        if self.scream:
            labels.append("grito")
        return labels or ["sin percepciones"]


@dataclass
class WumpusWorld:
    size: int = 4
    pits: set[Coord] | None = None
    wumpus: Coord | None = None
    gold: Coord | None = None
    start: Coord = (1, 1)
    wumpus_alive: bool = True

    def __post_init__(self) -> None:
        self.pits = set(self.pits or set())
        if not 4 <= self.size <= 8:
            raise ValueError("El tamano recomendado esta entre 4 y 8.")
        for coord in [*self.pits, self.wumpus, self.gold, self.start]:
            if coord is not None and not self.in_bounds(coord):
                raise ValueError(f"Coordenada fuera del tablero: {coord}")
        if self.start in self.pits or self.start == self.wumpus:
            raise ValueError("La casilla inicial no puede contener pozo ni Wumpus.")

    @classmethod
    def generate(
        cls,
        size: int = 4,
        pit_density: float = 0.18,
        seed: int | None = None,
        start: Coord = (1, 1),
    ) -> "WumpusWorld":
        rng = random.Random(seed)
        cells = [(x, y) for x in range(1, size + 1) for y in range(1, size + 1)]
        candidates = [cell for cell in cells if cell != start]
        wumpus = rng.choice(candidates)
        remaining = [cell for cell in candidates if cell != wumpus]
        pit_count = max(1, min(len(remaining) // 3, round(len(remaining) * pit_density)))
        pits = set(rng.sample(remaining, pit_count))
        gold_candidates = [cell for cell in remaining if cell not in pits]
        gold = rng.choice(gold_candidates)
        return cls(size=size, pits=pits, wumpus=wumpus, gold=gold, start=start)

    @classmethod
    def from_json(cls, path: str | Path) -> "WumpusWorld":
        data = json.loads(Path(path).read_text(encoding="utf-8"))
        return cls(
            size=data["size"],
            start=tuple(data.get("start", [1, 1])),
            pits={tuple(item) for item in data.get("pits", [])},
            wumpus=tuple(data["wumpus"]) if data.get("wumpus") else None,
            gold=tuple(data["gold"]) if data.get("gold") else None,
            wumpus_alive=data.get("wumpus_alive", True),
        )

    def to_json(self, path: str | Path) -> None:
        data = {
            "size": self.size,
            "start": list(self.start),
            "pits": [list(coord) for coord in sorted(self.pits or set())],
            "wumpus": list(self.wumpus) if self.wumpus else None,
            "gold": list(self.gold) if self.gold else None,
            "wumpus_alive": self.wumpus_alive,
        }
        Path(path).write_text(json.dumps(data, indent=2), encoding="utf-8")

    def cells(self) -> list[Coord]:
        return [(x, y) for y in range(1, self.size + 1) for x in range(1, self.size + 1)]

    def in_bounds(self, coord: Coord) -> bool:
        x, y = coord
        return 1 <= x <= self.size and 1 <= y <= self.size

    def adjacent(self, coord: Coord) -> list[Coord]:
        x, y = coord
        neighbors = [(x + 1, y), (x - 1, y), (x, y + 1), (x, y - 1)]
        return [item for item in neighbors if self.in_bounds(item)]

    def percepts_at(self, coord: Coord, bump: bool = False, scream: bool = False) -> Percepts:
        adjacent = self.adjacent(coord)
        return Percepts(
            breeze=any(cell in self.pits for cell in adjacent),
            stench=self.wumpus_alive and self.wumpus in adjacent,
            glitter=coord == self.gold,
            bump=bump,
            scream=scream,
        )

    def has_hazard(self, coord: Coord) -> bool:
        return coord in self.pits or (self.wumpus_alive and coord == self.wumpus)

    def shoot(self, target: Coord) -> bool:
        if self.wumpus_alive and target == self.wumpus:
            self.wumpus_alive = False
            return True
        return False

    def render_text(self, reveal: bool = True, agent: Coord | None = None) -> str:
        lines: list[str] = []
        for y in range(self.size, 0, -1):
            row: list[str] = []
            for x in range(1, self.size + 1):
                coord = (x, y)
                if agent == coord:
                    row.append("A")
                elif not reveal:
                    row.append("?")
                elif coord == self.gold:
                    row.append("O")
                elif coord == self.wumpus and self.wumpus_alive:
                    row.append("W")
                elif coord in self.pits:
                    row.append("P")
                else:
                    tags: list[str] = []
                    percepts = self.percepts_at(coord)
                    if percepts.breeze:
                        tags.append("B")
                    if percepts.stench:
                        tags.append("H")
                    row.append("".join(tags) or ".")
            lines.append(" ".join(f"{cell:>2}" for cell in row))
        return "\n".join(lines)


def manhattan_path(start: Coord, goal: Coord) -> Iterable[Coord]:
    x, y = start
    gx, gy = goal
    while x != gx:
        x += 1 if gx > x else -1
        yield (x, y)
    while y != gy:
        y += 1 if gy > y else -1
        yield (x, y)
