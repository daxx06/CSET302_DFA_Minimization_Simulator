"""Phase 1: Unreachable-state identification and removal via BFS from q0."""

from __future__ import annotations

from collections import deque
from typing import Any, Dict, List

from .models import DFA


def compute_reachability(dfa: DFA) -> Dict[str, Any]:
    """Identify all states reachable from q0 and construct the trimmed reachable DFA.

    Returns a dictionary containing the reachability steps for visualization,
    the reachable/unreachable state lists, and the trimmed reachable DFA.
    """
    visited_order: List[str] = [dfa.start_state]
    visited_set = {dfa.start_state}
    queue: deque[str] = deque([dfa.start_state])

    steps: List[Dict[str, Any]] = [
        {
            "step": 0,
            "action": "init",
            "current_state": dfa.start_state,
            "queue": list(queue),
            "visited": list(visited_order),
            "explored_edges": [],
            "description": f"Initialize BFS at start state {dfa.start_state}.",
        }
    ]

    step_num = 1
    while queue:
        current = queue.popleft()
        explored_edges: List[Dict[str, Any]] = []
        newly_found: List[str] = []

        for sym in dfa.alphabet:
            nxt = dfa.delta(current, sym)
            is_new = nxt not in visited_set
            explored_edges.append(
                {
                    "from": current,
                    "symbol": sym,
                    "to": nxt,
                    "is_new": is_new,
                }
            )
            if is_new:
                visited_set.add(nxt)
                visited_order.append(nxt)
                queue.append(nxt)
                newly_found.append(nxt)

        found_text = (
            f"Discovered {', '.join(newly_found)}."
            if newly_found
            else "No new states discovered."
        )
        steps.append(
            {
                "step": step_num,
                "action": "visit",
                "current_state": current,
                "queue": list(queue),
                "visited": list(visited_order),
                "explored_edges": explored_edges,
                "description": f"Expand {current} across {{{', '.join(dfa.alphabet)}}}. {found_text}",
            }
        )
        step_num += 1

    # Preserve input order for reachable states so triangular matrix labels stay intuitive.
    reachable_states = [s for s in dfa.states if s in visited_set]
    unreachable_states = [s for s in dfa.states if s not in visited_set]

    steps.append(
        {
            "step": step_num,
            "action": "complete",
            "current_state": None,
            "queue": [],
            "visited": list(visited_order),
            "explored_edges": [],
            "description": (
                f"BFS complete. Reachable: {{{', '.join(reachable_states)}}}. "
                + (
                    f"Removed unreachable: {{{', '.join(unreachable_states)}}}."
                    if unreachable_states
                    else "No unreachable states found."
                )
            ),
        }
    )

    reachable_dfa = DFA(
        states=tuple(reachable_states),
        alphabet=dfa.alphabet,
        start_state=dfa.start_state,
        accept_states=tuple(s for s in reachable_states if s in dfa.accept_states),
        transitions={
            s: {sym: dfa.transitions[s][sym] for sym in dfa.alphabet}
            for s in reachable_states
        },
        dead_state_added=dfa.dead_state_added if dfa.dead_state_added in visited_set else None,
    )

    return {
        "bfs_order": visited_order,
        "reachable_states": reachable_states,
        "unreachable_states": unreachable_states,
        "steps": steps,
        "reachable_dfa": reachable_dfa,
    }
