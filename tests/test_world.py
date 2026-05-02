import unittest
from pathlib import Path

from wumpus.world import WumpusWorld


class WorldTests(unittest.TestCase):
    def test_generator_never_places_hazard_at_start(self) -> None:
        for seed in range(30):
            world = WumpusWorld.generate(size=4, seed=seed)
            self.assertNotIn(world.start, world.pits)
            self.assertNotEqual(world.start, world.wumpus)

    def test_breeze_and_stench_are_exactly_adjacent_to_hazards(self) -> None:
        world = WumpusWorld(size=4, pits={(2, 2)}, wumpus=(4, 4), gold=(1, 3))
        breeze_cells = {cell for cell in world.cells() if world.percepts_at(cell).breeze}
        stench_cells = {cell for cell in world.cells() if world.percepts_at(cell).stench}
        self.assertEqual(breeze_cells, {(1, 2), (2, 1), (2, 3), (3, 2)})
        self.assertEqual(stench_cells, {(3, 4), (4, 3)})

    def test_json_roundtrip_preserves_world(self) -> None:
        world = WumpusWorld(size=4, pits={(2, 2)}, wumpus=(4, 4), gold=(1, 3))
        path = Path(__file__).with_name("_tmp_world.json")
        try:
            world.to_json(path)
            loaded = WumpusWorld.from_json(path)
        finally:
            if path.exists():
                path.unlink()
        self.assertEqual(loaded.size, world.size)
        self.assertEqual(loaded.pits, world.pits)
        self.assertEqual(loaded.wumpus, world.wumpus)
        self.assertEqual(loaded.gold, world.gold)


if __name__ == "__main__":
    unittest.main()
