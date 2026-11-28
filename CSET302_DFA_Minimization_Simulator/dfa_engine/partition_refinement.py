"""Phase 2B: Equivalence Partition Refinement (0-equiv, 1-equiv, ..., k-equiv)."""

from __future__ import annotations

from typing import Any, Dict, List, Tuple

from .models import DFA


def _block_map(partition: List[List[str]]) -> Dict[str, int]:
    """Map each state to its current 0-based partition block index."""
    mapping: Dict[str, int] = {}
    for idx, block in enumerate(partition):
        for state in block:
            mapping[state] = idx
    return mapping


def _format_partition(partition: List[List[str]]) -> str:
    return "{ " + ", ".join("{" + ", ".join(block) + "}" for block in partition) + " }"


def run_partition_refinement(dfa: DFA) -> Dict[str, Any]:
    """Iteratively refine k-equivalence partitions until Pi_{k+1} == Pi_k."""
    states = list(dfa.states)
    accepting = [s for s in states if dfa.is_accepting(s)]
    non_accepting = [s for s in states if not dfa.is_accepting(s)]

    # Initial 0-equivalence partition Pi_0 = {non_accepting, accepting} (non-empty only).
    pi_0: List[List[str]] = []
    # Put non-accepting vs accepting ordered deterministically by earliest state appearance.
    candidates = [b for b in (non_accepting, accepting) if b]
    candidates.sort(key=lambda blk: states.index(blk[0]))
    pi_0.extend(candidates)

    current_partition = pi_0
    rounds: List[Dict[str, Any]] = [
        {
            "round": 0,
            "label": "Π₀ (0-Equivalence)",
            "partition": [list(b) for b in current_partition],
            "state_signatures": [
                {
                    "state": s,
                    "block_before": 0,
                    "is_accepting": dfa.is_accepting(s),
                    "transitions": {sym: dfa.delta(s, sym) for sym in dfa.alphabet},
                    "signature": None,
                    "block_after": _block_map(current_partition)[s],
                }
                for s in states
            ],
            "splits": [],
            "description": (
                f"Initial partition separates F and Q \\ F: Π₀ = {_format_partition(current_partition)}."
            ),
        }
    ]

    round_num = 1
    while True:
        b_map = _block_map(current_partition)
        next_partition: List[List[str]] = []
        state_signatures: List[Dict[str, Any]] = []
        splits: List[Dict[str, Any]] = []

        for b_idx, block in enumerate(current_partition):
            sig_groups: Dict[Tuple[int, ...], List[str]] = {}
            sig_order: List[Tuple[int, ...]] = []

            for state in block:
                sig = tuple(b_map[dfa.delta(state, sym)] for sym in dfa.alphabet)
                if sig not in sig_groups:
                    sig_groups[sig] = []
                    sig_order.append(sig)
                sig_groups[sig].append(state)

            if len(sig_order) > 1:
                differing_symbols = [
                    dfa.alphabet[pos]
                    for pos in range(len(dfa.alphabet))
                    if len({sig[pos] for sig in sig_order}) > 1
                ]
                splits.append(
                    {
                        "source_block_index": b_idx,
                        "source_block": list(block),
                        "resulting_blocks": [list(sig_groups[sig]) for sig in sig_order],
                        "differing_symbols": differing_symbols,
                        "reason": (
                            f"Block B{b_idx} {{{', '.join(block)}}} split on symbol(s) "
                            f"{', '.join(differing_symbols)} due to differing target blocks."
                        ),
                    }
                )

            for sig in sig_order:
                next_partition.append(sig_groups[sig])

        next_partition.sort(key=lambda blk: states.index(blk[0]))
        next_map = _block_map(next_partition)
        for state in states:
            sig_dict = {sym: f"B{b_map[dfa.delta(state, sym)]}" for sym in dfa.alphabet}
            state_signatures.append(
                {
                    "state": state,
                    "block_before": b_map[state],
                    "is_accepting": dfa.is_accepting(state),
                    "transitions": {sym: dfa.delta(state, sym) for sym in dfa.alphabet},
                    "signature": sig_dict,
                    "block_after": next_map[state],
                }
            )

        converged = next_partition == current_partition
        rounds.append(
            {
                "round": round_num,
                "label": f"Π{round_num} ({round_num}-Equivalence)",
                "partition": [list(b) for b in next_partition],
                "state_signatures": state_signatures,
                "splits": splits,
                "converged": converged,
                "description": (
                    f"Fixed point reached: Π{round_num} = Π{round_num - 1} = {_format_partition(next_partition)}."
                    if converged
                    else f"Refined into {len(next_partition)} block(s): Π{round_num} = {_format_partition(next_partition)}."
                ),
            }
        )

        if converged:
            break
        current_partition = next_partition
        round_num += 1

    return {
        "rounds": rounds,
        "final_partition": current_partition,
        "total_rounds": round_num,
    }
