from __future__ import annotations

from dataclasses import dataclass
from itertools import combinations

Literal = str
Clause = frozenset[Literal]


def negate(literal: Literal) -> Literal:
    return literal[1:] if literal.startswith("~") else f"~{literal}"


def is_tautology(clause: Clause) -> bool:
    return any(negate(literal) in clause for literal in clause)


@dataclass
class ResolutionResult:
    entailed: bool
    steps: int
    derived_empty: bool
    trace: list[str]


def resolve_pair(left: Clause, right: Clause) -> set[Clause]:
    resolvents: set[Clause] = set()
    for literal in left:
        opposite = negate(literal)
        if opposite in right:
            resolvent = frozenset((left - {literal}) | (right - {opposite}))
            if not is_tautology(resolvent):
                resolvents.add(resolvent)
    return resolvents


def pl_resolution(
    clauses: set[Clause],
    query: Literal,
    max_steps: int = 20_000,
    keep_trace: bool = False,
) -> ResolutionResult:
    working = set(clauses)
    working.add(frozenset({negate(query)}))
    if frozenset({query}) in working:
        return ResolutionResult(
            True,
            1,
            True,
            [f"{format_clause(frozenset({query}))} + {format_clause(frozenset({negate(query)}))} => []"]
            if keep_trace
            else [],
        )
    new: set[Clause] = set()
    trace: list[str] = []
    steps = 0

    while steps < max_steps:
        pairs = combinations(list(working), 2)
        for left, right in pairs:
            steps += 1
            for resolvent in resolve_pair(left, right):
                if not resolvent:
                    if keep_trace:
                        trace.append(f"{format_clause(left)} + {format_clause(right)} => []")
                    return ResolutionResult(True, steps, True, trace)
                if resolvent not in working:
                    if keep_trace and len(trace) < 80:
                        trace.append(
                            f"{format_clause(left)} + {format_clause(right)} => {format_clause(resolvent)}"
                        )
                    new.add(resolvent)
                if steps >= max_steps:
                    break
            if steps >= max_steps:
                break

        if new.issubset(working):
            return ResolutionResult(False, steps, False, trace)
        working |= new
        new.clear()

    return ResolutionResult(False, steps, False, trace)


def format_clause(clause: Clause) -> str:
    if not clause:
        return "[]"
    return "(" + " v ".join(sorted(clause)) + ")"
