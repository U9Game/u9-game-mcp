"""Check a finite gameplay graph for reachable states with no route to any goal.

Usage: python scripts/check_routes.py graph.json
{"start":"spawn","goals":["clear"],"edges":[["spawn","take key","held"],
                                          ["held","open gate","clear"]]}

Export full states, including inventory and switch positions. Include all recovery
actions allowed by the rules. Goals end play. The check only covers the supplied
graph; replay the reported inputs in the game to verify the exporter.
"""
import argparse
from collections import defaultdict, deque
import json
from pathlib import Path
import sys


def label(value):
    return isinstance(value, str) and bool(value.strip())


def trace(parents, state):
    if state is None:
        return None
    states, inputs = [state], []
    while parents[state] is not None:
        state, action = parents[state]
        states.append(state)
        inputs.append(action)
    return {"states": states[::-1], "inputs": inputs[::-1]}


def check_routes(graph):
    if not isinstance(graph, dict) or set(graph) != {"start", "goals", "edges"}:
        raise ValueError("Expected an object with start, goals and edges")
    start, goals, edges = graph["start"], graph["goals"], graph["edges"]
    if not label(start):
        raise ValueError("start must be a non-empty string")
    if not isinstance(goals, list) or not goals or not all(map(label, goals)):
        raise ValueError("goals must be a non-empty array of non-empty strings")
    if not isinstance(edges, list):
        raise ValueError("edges must be an array")

    targets = set(goals)
    forward, reverse = defaultdict(list), defaultdict(list)
    for i, edge in enumerate(edges):
        if not isinstance(edge, list) or len(edge) != 3 or not all(map(label, edge)):
            raise ValueError(f"edges[{i}] must contain three non-empty strings: from, input, to")
        source, action, dest = edge
        if source not in targets:
            forward[source].append((action, dest))
            reverse[dest].append(source)

    # Breadth-first discovery order gives shortest witnesses without copying paths.
    parents = {start: None}
    queue = deque([start])
    while queue:
        source = queue.popleft()
        for action, dest in forward.get(source, ()):
            if dest not in parents:
                parents[dest] = (source, action)
                queue.append(dest)

    # One reverse traversal covers all goals, including cycles with an exit.
    can_finish = targets.copy()
    queue = deque(targets)
    while queue:
        for source in reverse.get(queue.popleft(), ()):
            if source not in can_finish:
                can_finish.add(source)
                queue.append(source)

    winner = next((s for s in parents if s in targets), None)
    trapped = [s for s in parents if s not in can_finish]
    return {
        "ok": winner is not None and not trapped,
        "goal_reachable": winner is not None,
        "winning_path": trace(parents, winner),
        "softlocks": trapped,
        "softlock_example": trace(parents, trapped[0]) if trapped else None,
        "unreachable_goals": [s for s in dict.fromkeys(goals) if s not in parents],
    }


def main():
    parser = argparse.ArgumentParser(description="Find softlocks in a gameplay graph.")
    parser.add_argument("graph", type=Path)
    args = parser.parse_args()
    try:
        report = check_routes(json.loads(args.graph.read_text(encoding="utf-8-sig")))
        output = json.dumps(report, ensure_ascii=False).encode("utf-8")
    except (OSError, ValueError, RecursionError) as exc:
        print(json.dumps({"error": str(exc)}))
        return 2
    sys.stdout.buffer.write(output + b"\n")
    return 0 if report["ok"] else 1


if __name__ == "__main__":
    sys.exit(main())
