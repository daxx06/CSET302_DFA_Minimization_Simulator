"""Phase 2A: Myhill-Nerode Table-Filling Algorithm for DFA state equivalence."""

from __future__ import annotations

from typing import Any, Dict, List, Optional, Tuple

from .models import DFA


def _norm_pair(i: int, j: int) -> Tuple[int, int]:
    """Return canonical lower-triangular coordinate (row > col)."""
    return (i, j) if i > j else (j, i)


def _snapshot_table(
    states: Tuple[str, ...],
    marks: Dict[Tuple[int, int], Dict[str, Any]],
) -> Dict[str, Dict[str, Any]]:
    """Serialize current triangular grid marks keyed by 'state_i|state_j'."""
    snapshot: Dict[str, Dict[str, Any]] = {}
    n = len(states)
    for i in range(1, n):
        for j in range(i):
            key = f"{states[i]}|{states[j]}"
            entry = marks.get((i, j))
            snapshot[key] = dict(entry) if entry is not None else {"marked": False}
    return snapshot


def _extract_equivalence_classes(
    states: Tuple[str, ...],
    marks: Dict[Tuple[int, int], Dict[str, Any]],
) -> List[List[str]]:
    """Group unmarked (equivalent) state pairs into equivalence classes."""
    n = len(states)
    parent = list(range(n))

    def find(x: int) -> int:
        while parent[x] != x:
            parent[x] = parent[parent[x]]
            x = parent[x]
        return x

    def union(a: int, b: int) -> None:
        ra, rb = find(a), find(b)
        if ra != rb:
            # Keep lower index as root to preserve deterministic ordering.
            if ra < rb:
                parent[rb] = ra
            else:
                parent[ra] = rb

    for i in range(1, n):
        for j in range(i):
            if (i, j) not in marks:
                union(i, j)

    groups: Dict[int, List[str]] = {}
    for idx, state in enumerate(states):
        root = find(idx)
        groups.setdefault(root, []).append(state)

    return [groups[root] for root in sorted(groups.keys())]


def run_table_filling(dfa: DFA) -> Dict[str, Any]:
    """Run the Myhill-Nerode Table-Filling algorithm on a reachable DFA.

    Synchronous passes ensure Pass k marks exactly those pairs whose shortest
    distinguishing string has length k (Pass 0 corresponds to epsilon separation).
    """
    states = dfa.states
    n = len(states)
    idx_of = {s: i for i, s in enumerate(states)}
    marks: Dict[Tuple[int, int], Dict[str, Any]] = {}
    passes: List[Dict[str, Any]] = []

    # Base case (Pass 0): separate accepting from non-accepting states.
    pass0_marked: List[Dict[str, Any]] = []
    for i in range(1, n):
        for j in range(i):
            si, sj = states[i], states[j]
            acc_i, acc_j = dfa.is_accepting(si), dfa.is_accepting(sj)
            if acc_i != acc_j:
                acc_state = si if acc_i else sj
                non_state = sj if acc_i else si
                reason = f"{acc_state} ∈ F while {non_state} ∉ F (distinguished by ε)"
                info = {
                    "marked": True,
                    "pass": 0,
                    "pair": [si, sj],
                    "symbol": "ε",
                    "target_pair": None,
                    "distinguishing_string": "ε",
                    "reason": reason,
                }
                marks[(i, j)] = info
                pass0_marked.append(info)

    passes.append(
        {
            "pass": 0,
            "title": "Pass 0 — Base Case (Accepting vs Non-Accepting)",
            "newly_marked": pass0_marked,
            "table_snapshot": _snapshot_table(states, marks),
            "description": (
                f"Marked {len(pass0_marked)} pair(s) where one state is in F and the other is in Q \\ F."
            ),
        }
    )

    # Inductive passes (Pass k >= 1): check unmarked pairs synchronously against prior marks.
    pass_num = 1
    while True:
        new_marks: Dict[Tuple[int, int], Dict[str, Any]] = {}
        new_list: List[Dict[str, Any]] = []

        for i in range(1, n):
            for j in range(i):
                if (i, j) in marks:
                    continue
                si, sj = states[i], states[j]
                for sym in dfa.alphabet:
                    ti, tj = dfa.delta(si, sym), dfa.delta(sj, sym)
                    if ti == tj:
                        continue
                    coord = _norm_pair(idx_of[ti], idx_of[tj])
                    if coord in marks:
                        prior = marks[coord]
                        prior_str = prior["distinguishing_string"]
                        dist_str = sym if prior_str == "ε" else f"{sym}{prior_str}"
                        info = {
                            "marked": True,
                            "pass": pass_num,
                            "pair": [si, sj],
                            "symbol": sym,
                            "target_pair": [ti, tj],
                            "target_pass": prior["pass"],
                            "distinguishing_string": dist_str,
                            "reason": (
                                f"On '{sym}': ({si}, {sj}) -> ({ti}, {tj}), "
                                f"already marked in Pass {prior['pass']} "
                                f"(witness string: '{dist_str}')"
                            ),
                        }
                        new_marks[(i, j)] = info
                        new_list.append(info)
                        break

        if not new_marks:
            passes.append(
                {
                    "pass": pass_num,
                    "title": f"Pass {pass_num} — Convergence Check (Fixed Point)",
                    "newly_marked": [],
                    "table_snapshot": _snapshot_table(states, marks),
                    "description": (
                        "No new distinguishable pairs discovered. Remaining unmarked pairs are equivalent."
                    ),
                }
            )
            break

        marks.update(new_marks)
        passes.append(
            {
                "pass": pass_num,
                "title": f"Pass {pass_num} — Inductive Distinguishability (|w| = {pass_num})",
                "newly_marked": new_list,
                "table_snapshot": _snapshot_table(states, marks),
                "description": (
                    f"Marked {len(new_list)} pair(s) that transition to distinguishable pairs in Pass {pass_num}."
                ),
            }
        )
        pass_num += 1

    equivalent_pairs: List[List[str]] = []
    for i in range(1, n):
        for j in range(i):
            if (i, j) not in marks:
                equivalent_pairs.append([states[i], states[j]])

    equivalence_classes = _extract_equivalence_classes(states, marks)

    return {
        "states": list(states),
        "passes": passes,
        "final_table": _snapshot_table(states, marks),
        "equivalent_pairs": equivalent_pairs,
        "equivalence_classes": equivalence_classes,
    }
