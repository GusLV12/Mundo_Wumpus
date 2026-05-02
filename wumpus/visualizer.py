from __future__ import annotations

import tkinter as tk
from tkinter import ttk

from .agent import LogicalAgent
from .world import Coord, WumpusWorld


class WumpusApp(tk.Tk):
    def __init__(self, world: WumpusWorld) -> None:
        super().__init__()
        self.title("Agente logico - Mundo de Wumpus")
        self.agent = LogicalAgent(world)
        self.world = world
        self.cell = 72
        self.padding = 28

        self.real_canvas = tk.Canvas(
            self,
            width=self.cell * world.size + self.padding * 2,
            height=self.cell * world.size + self.padding * 2,
            bg="#f7f3e8",
        )
        self.known_canvas = tk.Canvas(
            self,
            width=self.cell * world.size + self.padding * 2,
            height=self.cell * world.size + self.padding * 2,
            bg="#eef4f8",
        )
        self.log = tk.Text(self, width=96, height=12, wrap="word")
        self.step_button = ttk.Button(self, text="Paso", command=self.step)
        self.run_button = ttk.Button(self, text="Ejecutar", command=self.run_all)
        self.reset_button = ttk.Button(self, text="Reiniciar", command=self.reset)

        ttk.Label(self, text="Mundo real").grid(row=0, column=0, pady=(8, 0))
        ttk.Label(self, text="Conocimiento del agente").grid(row=0, column=1, pady=(8, 0))
        self.real_canvas.grid(row=1, column=0, padx=10, pady=8)
        self.known_canvas.grid(row=1, column=1, padx=10, pady=8)
        self.step_button.grid(row=2, column=0, sticky="e", padx=6, pady=4)
        self.run_button.grid(row=2, column=1, sticky="w", padx=6, pady=4)
        self.reset_button.grid(row=2, column=1, sticky="e", padx=6, pady=4)
        self.log.grid(row=3, column=0, columnspan=2, padx=10, pady=(4, 10))
        self.draw()

    def reset(self) -> None:
        self.agent = LogicalAgent(self.world)
        self.log.delete("1.0", tk.END)
        self.draw()

    def run_all(self) -> None:
        for _ in range(80):
            if self.agent.finished or not self.agent.alive:
                break
            self.step()

    def step(self) -> None:
        if self.agent.finished or not self.agent.alive:
            return
        entry = self.agent.step(len(self.agent.trace))
        self.log.insert(
            tk.END,
            f"Paso {entry.step} en {entry.position}: {', '.join(entry.percepts.labels())}. "
            f"Accion: {entry.action}. Seguras: {entry.safe}. Peligro: {entry.dangers}\n",
        )
        self.log.see(tk.END)
        self.draw()

    def draw(self) -> None:
        self.real_canvas.delete("all")
        self.known_canvas.delete("all")
        self._draw_grid(self.real_canvas, reveal=True)
        self._draw_grid(self.known_canvas, reveal=False)

    def _draw_grid(self, canvas: tk.Canvas, reveal: bool) -> None:
        for x in range(1, self.world.size + 1):
            for y in range(1, self.world.size + 1):
                coord = (x, y)
                left, top, right, bottom = self._box(coord)
                fill = self._cell_color(coord, reveal)
                canvas.create_rectangle(left, top, right, bottom, fill=fill, outline="#34495e", width=1)
                label = self._label(coord, reveal)
                canvas.create_text(
                    (left + right) / 2,
                    (top + bottom) / 2,
                    text=label,
                    font=("Segoe UI", 10, "bold"),
                    fill="#1f2d3d",
                    justify="center",
                )
                canvas.create_text(left + 15, bottom - 12, text=f"{coord}", font=("Segoe UI", 7), fill="#566")

    def _box(self, coord: Coord) -> tuple[int, int, int, int]:
        x, y = coord
        left = self.padding + (x - 1) * self.cell
        top = self.padding + (self.world.size - y) * self.cell
        return left, top, left + self.cell, top + self.cell

    def _cell_color(self, coord: Coord, reveal: bool) -> str:
        if coord == self.agent.position:
            return "#f9d65c"
        if reveal:
            if coord in self.world.pits:
                return "#d8c3a5"
            if coord == self.world.wumpus and self.world.wumpus_alive:
                return "#ee6c4d"
            if coord == self.world.gold:
                return "#ffd166"
            return "#f7f3e8"
        if coord in self.agent.kb.visited:
            return "#d9ead3"
        if coord in self.agent.kb.safe:
            return "#cfe8d5"
        if coord in self.agent.kb.probable_dangers():
            return "#f4cccc"
        return "#e9eef2"

    def _label(self, coord: Coord, reveal: bool) -> str:
        if coord == self.agent.position:
            return "A"
        if reveal:
            parts: list[str] = []
            if coord in self.world.pits:
                parts.append("P")
            if coord == self.world.wumpus and self.world.wumpus_alive:
                parts.append("W")
            if coord == self.world.gold:
                parts.append("O")
            percepts = self.world.percepts_at(coord)
            if percepts.breeze:
                parts.append("B")
            if percepts.stench:
                parts.append("H")
            return "\n".join(parts) or "."

        if coord in self.agent.kb.visited:
            return "V"
        if coord in self.agent.kb.safe:
            return "Safe"
        dangers = self.agent.kb.probable_dangers()
        if coord in dangers:
            return "?"
        return ""


def launch(world: WumpusWorld) -> None:
    app = WumpusApp(world)
    app.mainloop()
