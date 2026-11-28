"""Phase 3: Quotient DFA construction and end-to-end minimization pipeline."""

from __future__ import annotations

from typing import Any, Dict, List

from .equivalence import verify_dfa_equivalence
from .models import DFA, parse_dfa_input
from .partition_refinement import run_partition_refinement
from .reachability import compute_reachability
from .table_filling import run_table_filling


def build_minimized_dfa(
    reachable_dfa: DFA,
    equivalence_classes: List[List[str]],
) -> Dict[str, Any]:
    """Construct the quotient DFA M' = (Q', Sigma, delta', q0', F') from equivalence classes."""
    # Place the start state's equivalence class first as M0; keep remaining order deterministic.
    ordered_classes = sorted(
        [list(cls) for cls in equivalence_classes],
        key=lambda cls: (0 if reachable_dfa.start_state in cls else 1, reachable_dfa.states.index(cls[0])),
    )

    class_ids: List[str] = []
    class_labels: Dict[str, str] = {}
    class_members: Dict[str, List[str]] = {}
    orig_to_min: Dict[str, str] = {}

    for idx, cls in enumerate(ordered_classes):
        cid = f"M{idx}"
        class_ids.append(cid)
        class_labels[cid] = "{" + ", ".join(cls) + "}"
        class_members[cid] = list(cls)
        for member in cls:
            orig_to_min[member] = cid

    transitions: Dict[str, Dict[str, str]] = {}
    for cid, members in class_members.items():
        rep = members[0]
        row: Dict[str, str] = {}
        for sym in reachable_dfa.alphabet:
            target_orig = reachable_dfa.delta(rep, sym)
            target_cid = orig_to_min[target_orig]
            # Verify quotient well-definedness across every member of the equivalence class.
            for other in members[1:]:
                other_target = orig_to_min[reachable_dfa.delta(other, sym)]
                if other_target != target_cid:
                    raise RuntimeError(
                        f"Quotient invariant violated for class {cid} on '{sym}': "
                        f"{rep} -> {target_cid}, {other} -> {other_target}."
                    )
            row[sym] = target_cid
        transitions[cid] = row

    start_min = orig_to_min[reachable_dfa.start_state]
    accept_min = [
        cid for cid in class_ids if reachable_dfa.is_accepting(class_members[cid][0])
    ]

    minimized_dfa = DFA(
        states=tuple(class_ids),
        alphabet=reachable_dfa.alphabet,
        start_state=start_min,
        accept_states=tuple(accept_min),
        transitions=transitions,
    )

    return {
        "minimized_dfa": minimized_dfa,
        "class_labels": class_labels,
        "class_members": class_members,
        "orig_to_min": orig_to_min,
    }


def minimize_dfa(
    payload: Dict[str, Any],
    auto_complete: bool = False,
) -> Dict[str, Any]:
    """Execute the full 4-phase DFA minimization pipeline and equivalence verification."""
    original_dfa = parse_dfa_input(payload, auto_complete=auto_complete)

    # Phase 1: Unreachable state identification & removal.
    reach_res = compute_reachability(original_dfa)
    reachable_dfa: DFA = reach_res["reachable_dfa"]

    # Phase 2A & 2B: Both Myhill-Nerode Table-Filling and Partition Refinement.
    tf_res = run_table_filling(reachable_dfa)
    pr_res = run_partition_refinement(reachable_dfa)

    tf_sets = {frozenset(c) for c in tf_res["equivalence_classes"]}
    pr_sets = {frozenset(c) for c in pr_res["final_partition"]}
    algorithms_agree = tf_sets == pr_sets
    if not algorithms_agree:
        raise RuntimeError(
            "Internal consistency failure: Table-Filling and Partition Refinement produced different classes."
        )

    # Phase 3: Quotient DFA construction.
    quotient_res = build_minimized_dfa(reachable_dfa, tf_res["equivalence_classes"])
    minimized_dfa: DFA = quotient_res["minimized_dfa"]

    # Phase 4: Exact Product-DFA Equivalence Proof.
    eq_proof = verify_dfa_equivalence(original_dfa, minimized_dfa)
    if not eq_proof["equivalent"]:
        raise RuntimeError(
            f"Minimization equivalence check failed: {eq_proof['reason']}"
        )

    orig_count = len(original_dfa.states)
    reach_count = len(reachable_dfa.states)
    min_count = len(minimized_dfa.states)
    unreach_count = len(reach_res["unreachable_states"])
    merged_count = reach_count - min_count
    total_saved = orig_count - min_count

    state_mapping: List[Dict[str, Any]] = []
    unreachable_set = set(reach_res["unreachable_states"])
    for state in original_dfa.states:
        if state in unreachable_set:
            state_mapping.append(
                {
                    "original_state": state,
                    "status": "Unreachable (Removed)",
                    "minimized_state": None,
                    "equivalence_class": None,
                    "is_start": state == original_dfa.start_state,
                    "is_accepting": original_dfa.is_accepting(state),
                }
            )
        else:
            cid = quotient_res["orig_to_min"][state]
            members = quotient_res["class_members"][cid]
            state_mapping.append(
                {
                    "original_state": state,
                    "status": "Merged" if len(members) > 1 else "Unique (Singleton)",
                    "minimized_state": cid,
                    "equivalence_class": quotient_res["class_labels"][cid],
                    "is_start": state == original_dfa.start_state,
                    "is_accepting": original_dfa.is_accepting(state),
                }
            )

    return {
        "original_dfa": original_dfa.to_dict(),
        "reachable_dfa": reachable_dfa.to_dict(),
        "minimized_dfa": minimized_dfa.to_dict(),
        "reachability": {
            "bfs_order": reach_res["bfs_order"],
            "reachable_states": reach_res["reachable_states"],
            "unreachable_states": reach_res["unreachable_states"],
            "steps": reach_res["steps"],
        },
        "table_filling": tf_res,
        "partition_refinement": pr_res,
        "quotient": {
            "class_labels": quotient_res["class_labels"],
            "class_members": quotient_res["class_members"],
            "orig_to_min": quotient_res["orig_to_min"],
            "state_mapping": state_mapping,
        },
        "metrics": {
            "original_states": orig_count,
            "reachable_states": reach_count,
            "unreachable_removed": unreach_count,
            "minimized_states": min_count,
            "equivalent_merged": merged_count,
            "total_states_reduced": total_saved,
            "reduction_percent": round((total_saved / orig_count) * 100.0, 1) if orig_count else 0.0,
            "already_minimal": total_saved == 0,
        },
        "verification": {
            "algorithms_agree": algorithms_agree,
            "equivalence_proof": eq_proof,
        },
    }
