from __future__ import annotations

import argparse
from pathlib import Path

from wumpus.agent import LogicalAgent
from wumpus.visualizer import launch
from wumpus.world import WumpusWorld


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(description="Agente logico para el mundo de Wumpus.")
    parser.add_argument("--size", type=int, default=4, help="Tamano del mundo generado.")
    parser.add_argument("--seed", type=int, default=7, help="Semilla para generar mundo.")
    parser.add_argument("--pit-density", type=float, default=0.18, help="Densidad de pozos.")
    parser.add_argument("--world", type=Path, help="Archivo JSON de mundo predefinido.")
    parser.add_argument("--save-world", type=Path, help="Guardar el mundo generado en JSON.")
    parser.add_argument("--visual", action="store_true", help="Abrir visualizador Tkinter.")
    parser.add_argument("--max-steps", type=int, default=80, help="Limite de pasos de simulacion.")
    return parser


def load_world(args: argparse.Namespace) -> WumpusWorld:
    if args.world:
        return WumpusWorld.from_json(args.world)
    world = WumpusWorld.generate(args.size, args.pit_density, args.seed)
    if args.save_world:
        world.to_json(args.save_world)
    return world


def simulate(world: WumpusWorld, max_steps: int) -> None:
    agent = LogicalAgent(world)
    print("Mundo real:")
    print(world.render_text(agent=agent.position))
    print()
    for entry in agent.run(max_steps):
        print(
            f"Paso {entry.step:02d} | pos={entry.position} | "
            f"percepciones={', '.join(entry.percepts.labels())} | accion={entry.action}"
        )
        if entry.facts_added:
            print(f"  KB agrega/infiere: {', '.join(entry.facts_added)}")
        print(f"  seguras={entry.safe}")
        print(f"  peligro={entry.dangers}")
    print()
    if agent.has_gold and agent.finished:
        print("Resultado: exito, el agente tomo el oro y salio.")
    elif not agent.alive:
        print("Resultado: fallo, el agente entro en una casilla peligrosa.")
    elif agent.finished:
        print("Resultado: el agente salio sin oro por falta de acciones seguras.")
    else:
        print("Resultado: limite de pasos alcanzado.")


def main() -> None:
    args = build_parser().parse_args()
    world = load_world(args)
    if args.visual:
        launch(world)
    else:
        simulate(world, args.max_steps)


if __name__ == "__main__":
    main()
