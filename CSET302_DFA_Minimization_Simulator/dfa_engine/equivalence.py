"""Phase 4: Exact Product-DFA equivalence proof and synchronized string tracer."""

from __future__ import annotations

from collections import deque
from typing import Any, Dict, List, Optional, Tuple

from .models import DFA, DFAValidationError, EPSILON_TOKENS


def verify_dfa_equivalence(dfa_a: DFA, dfa_b: DFA) -> Dict[str, Any]:
    """Prove L(dfa_a) == L(dfa_b) via BFS over the product automaton Q_a x Q_b.

    If the two DFAs accept different languages, returns the shortest
    distinguishing counterexample string.
    """
    if set(dfa_a.alphabet) != set(dfa_b.alphabet):
        return {
            "equivalent": False,
            "checked_product_states": 0,
            "counterexample": None,
            "reason": "Alphabets differ between the two DFAs.",
        }

    start_pair = (dfa_a.start_state, dfa_b.start_state)
    visited = {start_pair}
    queue: deque[Tuple[str, str, List[str]]] = deque([(dfa_a.start_state, dfa_b.start_state, [])])

    while queue:
        sa, sb, path = queue.popleft()
        if dfa_a.is_accepting(sa) != dfa_b.is_accepting(sb):
            witness = "".join(path) if path else "ε"
            return {
                "equivalent": False,
                "checked_product_states": len(visited),
                "counterexample": witness,
                "reason": (
                    f"Language mismatch on '{witness}': "
                    f"{sa} ({'accept' if dfa_a.is_accepting(sa) else 'reject'}) vs "
                    f"{sb} ({'accept' if dfa_b.is_accepting(sb) else 'reject'})."
                ),
            }

        for sym in dfa_a.alphabet:
            na, nb = dfa_a.delta(sa, sym), dfa_b.delta(sb, sym)
            if (na, nb) not in visited:
                visited.add((na, nb))
                queue.append((na, nb, path + [sym]))

    return {
        "equivalent": True,
        "checked_product_states": len(visited),
        "counterexample": None,
        "reason": (
            f"Verified L(M) == L(M_min) across all strings in Σ* by exploring "
            f"{len(visited)} reachable product state pair(s) with zero accepting mismatches."
        ),
    }


def tokenize_input_string(raw_input: str, alphabet: Tuple[str, ...]) -> List[str]:
    """Tokenize an input string over Sigma, supporting epsilon and multi-char symbols."""
    cleaned = raw_input.strip()
    if cleaned in EPSILON_TOKENS:
        return []

    alphabet_set = set(alphabet)
    # If whitespace or commas are explicitly used, split on them.
    if " " in cleaned or "," in cleaned:
        tokens = [
            tok.strip()
            for part in cleaned.replace(",", " ").split()
            for tok in [part]
            if tok.strip()
        ]
    elif all(len(sym) == 1 for sym in alphabet):
        tokens = list(cleaned)
    else:
        # Greedy longest-match tokenization for multi-character symbols without spaces.
        sorted_syms = sorted(alphabet, key=len, reverse=True)
        tokens = []
        pos = 0
        while pos < len(cleaned):
            matched: Optional[str] = None
            for sym in sorted_syms:
                if cleaned.startswith(sym, pos):
                    matched = sym
                    break
            if matched is None:
                raise DFAValidationError(
                    f"Invalid character/token starting at '{cleaned[pos:]}' for alphabet {{{', '.join(alphabet)}}}."
                )
            tokens.append(matched)
            pos += len(matched)

    for tok in tokens:
        if tok not in alphabet_set:
            raise DFAValidationError(
                f"Symbol '{tok}' is not in alphabet Σ = {{{', '.join(alphabet)}}}."
            )
    return tokens


def trace_string_comparison(
    original_dfa: DFA,
    minimized_dfa: DFA,
    raw_input: str,
    orig_to_min_map: Optional[Dict[str, str]] = None,
) -> Dict[str, Any]:
    """Trace an input string step-by-step on both Original and Minimized DFAs."""
    tokens = tokenize_input_string(raw_input, original_dfa.alphabet)

    curr_orig = original_dfa.start_state
    curr_min = minimized_dfa.start_state

    steps: List[Dict[str, Any]] = [
        {
            "step": 0,
            "symbol": None,
            "consumed": "",
            "remaining": " ".join(tokens) if all(len(s) > 1 for s in original_dfa.alphabet) else "".join(tokens),
            "orig_state": curr_orig,
            "min_state": curr_min,
            "orig_prev": None,
            "min_prev": None,
            "class_consistent": (
                orig_to_min_map.get(curr_orig) == curr_min if orig_to_min_map else True
            ),
            "description": f"Start at {curr_orig} (Original) and {curr_min} (Minimized).",
        }
    ]

    for idx, sym in enumerate(tokens, start=1):
        prev_orig, prev_min = curr_orig, curr_min
        curr_orig = original_dfa.delta(prev_orig, sym)
        curr_min = minimized_dfa.delta(prev_min, sym)
        consistent = orig_to_min_map.get(curr_orig) == curr_min if orig_to_min_map else True
        rem = tokens[idx:]
        cons = tokens[:idx]
        sep = " " if any(len(s) > 1 for s in original_dfa.alphabet) else ""
        steps.append(
            {
                "step": idx,
                "symbol": sym,
                "consumed": sep.join(cons),
                "remaining": sep.join(rem),
                "orig_prev": prev_orig,
                "min_prev": prev_min,
                "orig_state": curr_orig,
                "min_state": curr_min,
                "class_consistent": consistent,
                "description": (
                    f"Read '{sym}': Original {prev_orig} -> {curr_orig} | "
                    f"Minimized {prev_min} -> {curr_min}."
                ),
            }
        )

    orig_accepted = original_dfa.is_accepting(curr_orig)
    min_accepted = minimized_dfa.is_accepting(curr_min)

    return {
        "input": raw_input if raw_input.strip() else "ε",
        "tokens": tokens,
        "steps": steps,
        "orig_final_state": curr_orig,
        "min_final_state": curr_min,
        "orig_accepted": orig_accepted,
        "min_accepted": min_accepted,
        "verdicts_match": orig_accepted == min_accepted,
    }
