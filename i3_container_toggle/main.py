#!/usr/bin/env python3
"""i3-contog - Toggle the layout of the i3 container holding the focused window.

Cycles: splitv -> splith -> tabbed -> splitv
"""

import json
import subprocess
import sys


CYCLE = ["splitv", "splith", "tabbed"]


def get_tree():
    result = subprocess.run(
        ["i3-msg", "-t", "get_tree"],
        capture_output=True, text=True, check=True
    )
    return json.loads(result.stdout)


def find_focused(node):
    if node.get("focused"):
        return node
    for child in node.get("nodes", []) + node.get("floating_nodes", []):
        result = find_focused(child)
        if result:
            return result
    return None


def find_parent(node, target_id, parent=None):
    if node.get("id") == target_id:
        return parent
    for child in node.get("nodes", []) + node.get("floating_nodes", []):
        result = find_parent(child, target_id, node)
        if result is not None:
            return result
    return None


def set_layout(layout):
    subprocess.run(["i3-msg", "layout", layout], check=True, capture_output=True)


def main():
    tree = get_tree()
    focused = find_focused(tree)

    if not focused:
        print("No focused window found", file=sys.stderr)
        sys.exit(1)

    parent = find_parent(tree, focused["id"])

    if not parent:
        print("No parent container found", file=sys.stderr)
        sys.exit(1)

    current = parent.get("layout", "splitv")

    # Normalise layout name
    if current == "splith":
        current = "splith"
    elif current == "splitv":
        current = "splitv"
    elif current == "tabbed":
        current = "tabbed"
    else:
        current = "splitv"

    next_layout = CYCLE[(CYCLE.index(current) + 1) % len(CYCLE)] if current in CYCLE else CYCLE[0]

    print(f"{current} -> {next_layout}")
    set_layout(next_layout)


if __name__ == "__main__":
    main()