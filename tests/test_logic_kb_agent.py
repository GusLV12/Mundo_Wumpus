import unittest

from wumpus.agent import LogicalAgent
from wumpus.kb import KnowledgeBase, sym
from wumpus.logic import pl_resolution
from wumpus.world import Percepts, WumpusWorld


class LogicKbAgentTests(unittest.TestCase):
    def test_resolution_entails_modus_ponens_style_clause(self) -> None:
        clauses = {
            frozenset({"~A", "B"}),
            frozenset({"A"}),
        }
        self.assertTrue(pl_resolution(clauses, "B").entailed)

    def test_forward_chaining_marks_adjacent_cells_safe_without_breeze_or_stench(self) -> None:
        kb = KnowledgeBase(size=4)
        kb.observe((1, 1), Percepts())
        self.assertIn((1, 2), kb.safe)
        self.assertIn((2, 1), kb.safe)
        self.assertIn(f"~{sym('P', (1, 2))}", kb.facts)
        self.assertIn(f"~{sym('W', (2, 1))}", kb.facts)

    def test_resolution_can_infer_safe_cell_from_observation(self) -> None:
        kb = KnowledgeBase(size=4)
        kb.observe((1, 1), Percepts())
        self.assertTrue(kb.entails(sym("Safe", (1, 2))).entailed)
        self.assertTrue(kb.entails(sym("Safe", (2, 1))).entailed)

    def test_agent_takes_gold_and_exits_simple_world(self) -> None:
        world = WumpusWorld(size=4, pits={(4, 4)}, wumpus=(4, 3), gold=(2, 1))
        agent = LogicalAgent(world)
        agent.run(max_steps=40)
        self.assertTrue(agent.has_gold)
        self.assertTrue(agent.finished)
        self.assertTrue(agent.alive)

    def test_agent_exits_when_no_safe_action_exists(self) -> None:
        world = WumpusWorld(size=4, pits={(2, 1)}, wumpus=(1, 2), gold=(4, 4))
        agent = LogicalAgent(world)
        agent.run(max_steps=5)
        self.assertTrue(agent.finished)
        self.assertFalse(agent.has_gold)
        self.assertTrue(agent.alive)


if __name__ == "__main__":
    unittest.main()
