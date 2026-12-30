"""Exercise the offline route checker through its public CLI."""
import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest


SCRIPT = Path(__file__).resolve().parents[1] / "skills/u9-game-dev/scripts/check_routes.py"


class RouteChecks(unittest.TestCase):
    def check(self, graph, status=0):
        with tempfile.TemporaryDirectory() as folder:
            path = Path(folder) / "graph.json"
            path.write_text(graph if isinstance(graph, str) else json.dumps(graph), encoding="utf8")
            result = subprocess.run([sys.executable, "-B", str(SCRIPT), str(path)],
                                    capture_output=True, timeout=15)
        self.assertEqual(result.returncode, status, result)
        self.assertEqual(result.stderr, b"")
        return json.loads(result.stdout.decode("utf8"))

    def test_shortest_path_cycle_with_exit_and_terminal_goal(self):
        report = self.check({"start": "spawn", "goals": ["bonus", "clear"], "edges": [
            ["spawn", "detour", "hall"], ["hall", "back", "spawn"],
            ["hall", "search", "held"], ["spawn", "拿钥匙", "held"],
            ["held", "open gate", "clear"], ["clear", "next round", "bonus"],
            ["clear", "fall", "pit"], ["unseen", "wait", "unseen"],
        ]})
        self.assertTrue(report["ok"] and report["goal_reachable"])
        self.assertEqual(report["winning_path"], {
            "states": ["spawn", "held", "clear"], "inputs": ["拿钥匙", "open gate"]})
        self.assertEqual(report["unreachable_goals"], ["bonus"])
        self.assertEqual(report["softlocks"], [])
        self.assertIsNone(report["softlock_example"])

    def test_win_and_trapped_branch(self):
        report = self.check({"start": "spawn", "goals": ["clear"], "edges": [
            ["spawn", "take key", "held"], ["held", "open", "clear"],
            ["held", "discard", "lost"], ["lost", "enter", "cell"],
            ["cell", "leave", "lost"],
        ]}, 1)
        self.assertFalse(report["ok"])
        self.assertTrue(report["goal_reachable"])
        self.assertEqual(report["softlocks"], ["lost", "cell"])
        self.assertEqual(report["softlock_example"], {
            "states": ["spawn", "held", "lost"], "inputs": ["take key", "discard"]})

    def test_start_is_trapped_or_already_won(self):
        report = self.check({"start": "a", "goals": ["b"], "edges": [["a", "wait", "a"]]}, 1)
        self.assertFalse(report["goal_reachable"])
        self.assertIsNone(report["winning_path"])
        self.assertEqual(report["softlock_example"], {"states": ["a"], "inputs": []})
        report = self.check({"start": "b", "goals": ["b"], "edges": []})
        self.assertEqual(report["winning_path"], {"states": ["b"], "inputs": []})

    def test_invalid_json_and_invalid_shapes(self):
        graph = {"start": "a", "goals": ["b"], "edges": []}
        for value in ["{", [], {}, dict(graph, start=0), dict(graph, goals=[]),
                      dict(graph, goals="b"), dict(graph, edges={}),
                      dict(graph, edges=[["a", " ", "b"]]), dict(graph, edges=["abc"])]:
            with self.subTest(value=value):
                self.assertIn("error", self.check(value, 2))


if __name__ == "__main__":
    unittest.main()
