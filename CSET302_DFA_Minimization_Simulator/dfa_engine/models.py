"""Formal DFA representation, validation, completion, and input parsing."""

from __future__ import annotations

from dataclasses import dataclass
from typing import Any, Dict, List, Optional, Sequence, Tuple


EPSILON_TOKENS = {"", "ε", "epsilon", "eps", "lambda", "λ"}


class DFAValidationError(ValueError):
    """Structured validation error raised when a DFA specification is invalid."""

    def __init__(
        self,
        message: str,
        errors: Optional[List[str]] = None,
        missing_transitions: Optional[List[Dict[str, str]]] = None,
    ) -> None:
        super().__init__(message)
        self.message = message
        self.errors = errors or [message]
        self.missing_transitions = missing_transitions or []

    def to_dict(self) -> Dict[str, Any]:
        return {
            "error": self.message,
            "errors": self.errors,
            "missing_transitions": self.missing_transitions,
            "can_auto_complete": bool(self.missing_transitions) and len(self.errors) == len(
                [e for e in self.errors if "Missing transition" in e]
            ),
        }


@dataclass(frozen=True)
class DFA:
    """Formal 5-tuple Deterministic Finite Automaton M = (Q, Sigma, delta, q0, F)."""

    states: Tuple[str, ...]
    alphabet: Tuple[str, ...]
    start_state: str
    accept_states: Tuple[str, ...]
    transitions: Dict[str, Dict[str, str]]
    dead_state_added: Optional[str] = None

    def delta(self, state: str, symbol: str) -> str:
        """Return next state delta(state, symbol)."""
        return self.transitions[state][symbol]

    def is_accepting(self, state: str) -> bool:
        """Return True iff state belongs to F."""
        return state in self.accept_states

    def to_dict(self) -> Dict[str, Any]:
        """Serialize DFA to JSON-friendly dictionary."""
        return {
            "states": list(self.states),
            "alphabet": list(self.alphabet),
            "start_state": self.start_state,
            "accept_states": list(self.accept_states),
            "transitions": {
                s: {sym: self.transitions[s][sym] for sym in self.alphabet}
                for s in self.states
            },
            "dead_state_added": self.dead_state_added,
        }


def _dedupe_preserve_order(items: Sequence[Any]) -> List[str]:
    """Strip whitespace and deduplicate string tokens while preserving order."""
    seen = set()
    result: List[str] = []
    for raw in items:
        token = str(raw).strip()
        if not token or token in seen:
            continue
        seen.add(token)
        result.append(token)
    return result


def _choose_fresh_dead_state(existing_states: Sequence[str]) -> str:
    """Pick a collision-free name for an auto-generated dead/trap state."""
    existing = set(existing_states)
    for candidate in ("DEAD", "TRAP", "q_dead"):
        if candidate not in existing:
            return candidate
    idx = 1
    while f"DEAD_{idx}" in existing:
        idx += 1
    return f"DEAD_{idx}"


def parse_dfa_input(payload: Dict[str, Any], auto_complete: bool = False) -> DFA:
    """Validate a raw dictionary payload and build a complete DFA object.

    If ``auto_complete`` is True and the only issue is missing transition entries
    (partial DFA), a non-accepting trap/dead state is added automatically to make
    the transition function total.
    """
    if not isinstance(payload, dict):
        raise DFAValidationError("Input payload must be a JSON object.")

    raw_states = payload.get("states") or []
    raw_alphabet = payload.get("alphabet") or []
    raw_accept = payload.get("accept_states") or []
    raw_start = str(payload.get("start_state") or "").strip()
    raw_transitions = payload.get("transitions") or {}

    if not isinstance(raw_states, list) or not isinstance(raw_alphabet, list):
        raise DFAValidationError("'states' and 'alphabet' must be lists.")
    if not isinstance(raw_accept, list):
        raise DFAValidationError("'accept_states' must be a list.")
    if not isinstance(raw_transitions, dict):
        raise DFAValidationError("'transitions' must be a mapping of state -> {symbol: target}.")

    states = _dedupe_preserve_order(raw_states)
    alphabet = _dedupe_preserve_order(raw_alphabet)
    accept_states = _dedupe_preserve_order(raw_accept)

    errors: List[str] = []
    missing_transitions: List[Dict[str, str]] = []

    if not states:
        errors.append("Set of states Q cannot be empty.")
    if not alphabet:
        errors.append("Input alphabet Sigma cannot be empty.")
    for sym in alphabet:
        if sym.lower() in EPSILON_TOKENS or sym in EPSILON_TOKENS:
            errors.append(
                f"Invalid alphabet symbol '{sym}': DFAs cannot have epsilon transitions."
            )

    state_set = set(states)
    if not raw_start:
        errors.append("Start state q0 must be specified.")
    elif raw_start not in state_set:
        errors.append(f"Start state '{raw_start}' is not in states Q.")

    for acc in accept_states:
        if acc not in state_set:
            errors.append(f"Accepting state '{acc}' is not in states Q.")

    # Normalize transition table and inspect completeness & target validity.
    norm_transitions: Dict[str, Dict[str, str]] = {}
    for s in states:
        row = raw_transitions.get(s, {})
        if row is None:
            row = {}
        if not isinstance(row, dict):
            errors.append(f"Transitions for state '{s}' must be an object.")
            row = {}

        norm_row: Dict[str, str] = {}
        for sym in alphabet:
            target_raw = row.get(sym)
            target = str(target_raw).strip() if target_raw is not None else ""
            if not target:
                missing_transitions.append({"state": s, "symbol": sym})
                errors.append(f"Missing transition delta({s}, {sym}).")
            elif target not in state_set:
                errors.append(
                    f"Transition delta({s}, {sym}) = '{target}' targets an undefined state."
                )
            else:
                norm_row[sym] = target
        norm_transitions[s] = norm_row

    # Check if there are unknown state keys or unknown symbol keys in transitions.
    alphabet_set = set(alphabet)
    for src, row in raw_transitions.items():
        src_str = str(src).strip()
        if src_str not in state_set:
            errors.append(f"Transition table references unknown source state '{src_str}'.")
            continue
        if isinstance(row, dict):
            for sym in row:
                sym_str = str(sym).strip()
                if sym_str and sym_str not in alphabet_set:
                    errors.append(
                        f"Transition delta({src_str}, {sym_str}) uses unknown symbol '{sym_str}'."
                    )

    structural_errors = [e for e in errors if not e.startswith("Missing transition")]

    if structural_errors:
        raise DFAValidationError(
            errors[0], errors=errors, missing_transitions=missing_transitions
        )

    dead_state_added: Optional[str] = None
    if missing_transitions:
        if not auto_complete:
            raise DFAValidationError(
                f"DFA transition function is incomplete ({len(missing_transitions)} missing transition(s)). "
                "Fill every (state, symbol) entry or enable auto-completion with a DEAD trap state.",
                errors=errors,
                missing_transitions=missing_transitions,
            )
        dead_state_added = _choose_fresh_dead_state(states)
        states.append(dead_state_added)
        for item in missing_transitions:
            norm_transitions[item["state"]][item["symbol"]] = dead_state_added
        norm_transitions[dead_state_added] = {sym: dead_state_added for sym in alphabet}

    return DFA(
        states=tuple(states),
        alphabet=tuple(alphabet),
        start_state=raw_start,
        accept_states=tuple(accept_states),
        transitions=norm_transitions,
        dead_state_added=dead_state_added,
    )


def parse_text_dsl(text: str) -> Dict[str, Any]:
    """Parse a human-readable DFA definition block into a raw payload dictionary.

    Expected line format (order-independent, '#' comments supported):
        states: q0, q1, q2
        alphabet: 0, 1
        start: q0
        accept: q2
        transitions:
        q0, 0 -> q1
        q0, 1 -> q0
    """
    states: List[str] = []
    alphabet: List[str] = []
    start_state = ""
    accept_states: List[str] = []
    transitions: Dict[str, Dict[str, str]] = {}

    for raw_line in text.splitlines():
        line = raw_line.split("#", 1)[0].strip()
        if not line:
            continue
        lower = line.lower()
        if lower.startswith("states:"):
            states = _dedupe_preserve_order(line.split(":", 1)[1].split(","))
        elif lower.startswith("alphabet:"):
            alphabet = _dedupe_preserve_order(line.split(":", 1)[1].split(","))
        elif lower.startswith("start:"):
            start_state = line.split(":", 1)[1].strip()
        elif lower.startswith("accept:"):
            raw_acc = line.split(":", 1)[1].strip()
            if raw_acc and raw_acc.lower() not in {"none", "empty", "∅", "{}"}:
                accept_states = _dedupe_preserve_order(raw_acc.split(","))
        elif lower == "transitions:":
            continue
        elif "->" in line:
            lhs, rhs = line.split("->", 1)
            target = rhs.strip()
            parts = [p.strip() for p in lhs.split(",")]
            if len(parts) != 2 or not parts[0] or not parts[1]:
                raise DFAValidationError(
                    f"Invalid transition line '{line}'. Expected format: 'state, symbol -> next_state'."
                )
            src, sym = parts
            transitions.setdefault(src, {})[sym] = target
        else:
            raise DFAValidationError(
                f"Unrecognized DSL line '{line}'. Use headers (states:, alphabet:, start:, accept:) or 'q, a -> p'."
            )

    return {
        "states": states,
        "alphabet": alphabet,
        "start_state": start_state,
        "accept_states": accept_states,
        "transitions": transitions,
    }
