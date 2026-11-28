"""Curated DFA minimization presets and built-in validation test suite."""

from __future__ import annotations

from typing import Any, Dict, List

from .equivalence import trace_string_comparison
from .models import DFAValidationError
from .quotient import minimize_dfa


PRESETS: List[Dict[str, Any]] = [
    {
        "id": "ends_with_01_6state",
        "name": "1. Classic 6-State DFA (Ends with '01')",
        "category": "Normal",
        "description": (
            "6 reachable states recognizing binary strings ending in '01'. "
            "Reduces by 50% into 3 equivalence classes: {q0, q4}, {q1, q3}, {q2, q5}."
        ),
        "sample_strings": ["01", "001", "0101", "01101", "ε", "10", "010", "011"],
        "auto_complete": False,
        "dfa": {
            "states": ["q0", "q1", "q2", "q3", "q4", "q5"],
            "alphabet": ["0", "1"],
            "start_state": "q0",
            "accept_states": ["q2", "q5"],
            "transitions": {
                "q0": {"0": "q1", "1": "q0"},
                "q1": {"0": "q1", "1": "q2"},
                "q2": {"0": "q3", "1": "q4"},
                "q3": {"0": "q1", "1": "q5"},
                "q4": {"0": "q3", "1": "q0"},
                "q5": {"0": "q3", "1": "q4"},
            },
        },
        "expected": {
            "unreachable_states": [],
            "minimized_states": 3,
            "classes": [["q0", "q4"], ["q1", "q3"], ["q2", "q5"]],
            "accept_strings": ["01", "001", "0101", "01101", "1101"],
            "reject_strings": ["", "0", "1", "10", "010", "011"],
        },
    },
    {
        "id": "hopcroft_ullman_8state",
        "name": "2. Hopcroft–Ullman Textbook 8-State DFA",
        "category": "Textbook + Unreachable",
        "description": (
            "Famous 8-state textbook DFA (A..H). Removes unreachable state D in Phase 1, "
            "then runs 2 inductive passes to merge {A, E} and {B, H}, leaving 5 minimal states."
        ),
        "sample_strings": ["01", "10", "0101", "001", "101", "ε", "00", "11"],
        "auto_complete": False,
        "dfa": {
            "states": ["A", "B", "C", "D", "E", "F", "G", "H"],
            "alphabet": ["0", "1"],
            "start_state": "A",
            "accept_states": ["C"],
            "transitions": {
                "A": {"0": "B", "1": "F"},
                "B": {"0": "G", "1": "C"},
                "C": {"0": "A", "1": "C"},
                "D": {"0": "C", "1": "G"},
                "E": {"0": "H", "1": "F"},
                "F": {"0": "C", "1": "G"},
                "G": {"0": "G", "1": "E"},
                "H": {"0": "G", "1": "C"},
            },
        },
        "expected": {
            "unreachable_states": ["D"],
            "minimized_states": 5,
            "classes": [["A", "E"], ["B", "H"], ["C"], ["F"], ["G"]],
            "accept_strings": ["01", "10", "011", "101", "01001"],
            "reject_strings": ["", "0", "1", "00", "11", "010"],
        },
    },
    {
        "id": "unreachable_accept_cycle",
        "name": "3. Unreachable Accepting Cycle + Merge",
        "category": "Edge Case",
        "description": (
            "Tests unreachable accepting states (u1, u2) isolated from start state q0, "
            "alongside redundant reachable states {q0, q2} and {q1, q3}."
        ),
        "sample_strings": ["1", "01", "001", "10", "ε", "00"],
        "auto_complete": False,
        "dfa": {
            "states": ["q0", "q1", "q2", "q3", "q4", "u1", "u2"],
            "alphabet": ["0", "1"],
            "start_state": "q0",
            "accept_states": ["q4", "u2"],
            "transitions": {
                "q0": {"0": "q1", "1": "q4"},
                "q1": {"0": "q2", "1": "q4"},
                "q2": {"0": "q3", "1": "q4"},
                "q3": {"0": "q0", "1": "q4"},
                "q4": {"0": "q4", "1": "q4"},
                "u1": {"0": "u2", "1": "u1"},
                "u2": {"0": "u1", "1": "u2"},
            },
        },
        "expected": {
            "unreachable_states": ["u1", "u2"],
            "minimized_states": 2,
            "classes": [["q0", "q1", "q2", "q3"], ["q4"]],
            "accept_strings": ["1", "01", "0001", "100"],
            "reject_strings": ["", "0", "00", "0000"],
        },
    },
    {
        "id": "already_minimal_mod3",
        "name": "4. Already Minimal DFA (Binary Divisible by 3)",
        "category": "Edge Case",
        "description": (
            "Accepts binary numbers divisible by 3 (including empty string as 0). "
            "Every pair is distinguishable; 0 states removed or merged."
        ),
        "sample_strings": ["ε", "0", "11", "110", "1001", "1", "10", "101"],
        "auto_complete": False,
        "dfa": {
            "states": ["r0", "r1", "r2"],
            "alphabet": ["0", "1"],
            "start_state": "r0",
            "accept_states": ["r0"],
            "transitions": {
                "r0": {"0": "r0", "1": "r1"},
                "r1": {"0": "r2", "1": "r0"},
                "r2": {"0": "r1", "1": "r2"},
            },
        },
        "expected": {
            "unreachable_states": [],
            "minimized_states": 3,
            "classes": [["r0"], ["r1"], ["r2"]],
            "accept_strings": ["", "0", "11", "110", "1001"],
            "reject_strings": ["1", "10", "100", "101"],
        },
    },
    {
        "id": "all_accepting_4to1",
        "name": "5. All States Accepting (F = Q -> 1 State)",
        "category": "Edge Case",
        "description": (
            "Edge case where F = Q (universal language Sigma*). Initial partition Pi_0 has "
            "only one non-empty block; all reachable states merge into a single state."
        ),
        "sample_strings": ["ε", "0", "1", "0101"],
        "auto_complete": False,
        "dfa": {
            "states": ["q0", "q1", "q2", "q3"],
            "alphabet": ["0", "1"],
            "start_state": "q0",
            "accept_states": ["q0", "q1", "q2", "q3"],
            "transitions": {
                "q0": {"0": "q1", "1": "q2"},
                "q1": {"0": "q3", "1": "q0"},
                "q2": {"0": "q0", "1": "q3"},
                "q3": {"0": "q2", "1": "q1"},
            },
        },
        "expected": {
            "unreachable_states": [],
            "minimized_states": 1,
            "classes": [["q0", "q1", "q2", "q3"]],
            "accept_strings": ["", "0", "1", "0101", "111"],
            "reject_strings": [],
        },
    },
    {
        "id": "empty_language_4to1",
        "name": "6. No Accepting States (F = ∅ -> 1 State)",
        "category": "Edge Case",
        "description": (
            "Edge case where F = ∅ (empty language). All reachable states are 0-equivalent "
            "and collapse into a single rejecting state."
        ),
        "sample_strings": ["ε", "0", "1", "0101"],
        "auto_complete": False,
        "dfa": {
            "states": ["q0", "q1", "q2", "q3"],
            "alphabet": ["0", "1"],
            "start_state": "q0",
            "accept_states": [],
            "transitions": {
                "q0": {"0": "q1", "1": "q2"},
                "q1": {"0": "q3", "1": "q0"},
                "q2": {"0": "q0", "1": "q3"},
                "q3": {"0": "q2", "1": "q1"},
            },
        },
        "expected": {
            "unreachable_states": [],
            "minimized_states": 1,
            "classes": [["q0", "q1", "q2", "q3"]],
            "accept_strings": [],
            "reject_strings": ["", "0", "1", "0101", "111"],
        },
    },
    {
        "id": "incomplete_partial_dfa",
        "name": "7. Partial DFA -> Auto-Complete with DEAD State",
        "category": "Edge Case",
        "description": (
            "Incomplete DFA accepting only strings of the form '01+' (missing transitions on "
            "q0/1, q1/0, etc.). Demonstrates missing-transition detection and DEAD trap completion."
        ),
        "sample_strings": ["01", "011", "0111", "0", "1", "00", "010"],
        "auto_complete": True,
        "dfa": {
            "states": ["q0", "q1", "q2", "q3"],
            "alphabet": ["0", "1"],
            "start_state": "q0",
            "accept_states": ["q2", "q3"],
            "transitions": {
                "q0": {"0": "q1"},
                "q1": {"1": "q2"},
                "q2": {"1": "q3"},
                "q3": {"1": "q2"},
            },
        },
        "expected": {
            "unreachable_states": [],
            "minimized_states": 4,
            "classes": [["q0"], ["q1"], ["q2", "q3"], ["DEAD"]],
            "accept_strings": ["01", "011", "0111", "01111"],
            "reject_strings": ["", "0", "1", "00", "010", "101"],
        },
    },
    {
        "id": "three_symbol_abc",
        "name": "8. Three-Symbol Alphabet {a, b, c} (6 -> 3 States)",
        "category": "Multi-Symbol",
        "description": (
            "Accepts strings over {a, b, c} containing the substring 'bc'. "
            "Demonstrates 3-symbol signature tables, table-filling, and graph layout."
        ),
        "sample_strings": ["bc", "abc", "bbc", "bcabc", "ε", "cb", "ab"],
        "auto_complete": False,
        "dfa": {
            "states": ["s0", "s1", "s2", "s3", "s4", "s5"],
            "alphabet": ["a", "b", "c"],
            "start_state": "s0",
            "accept_states": ["s4", "s5"],
            "transitions": {
                "s0": {"a": "s1", "b": "s2", "c": "s0"},
                "s1": {"a": "s0", "b": "s3", "c": "s1"},
                "s2": {"a": "s0", "b": "s2", "c": "s4"},
                "s3": {"a": "s1", "b": "s3", "c": "s5"},
                "s4": {"a": "s4", "b": "s4", "c": "s4"},
                "s5": {"a": "s5", "b": "s5", "c": "s5"},
            },
        },
        "expected": {
            "unreachable_states": [],
            "minimized_states": 3,
            "classes": [["s0", "s1"], ["s2", "s3"], ["s4", "s5"]],
            "accept_strings": ["bc", "abc", "bbc", "bcabc", "acbc"],
            "reject_strings": ["", "a", "b", "c", "cb", "ab", "ccba"],
        },
    },
]


def get_presets_summary() -> List[Dict[str, Any]]:
    """Return all presets for the UI selector."""
    return PRESETS


def run_validation_suite() -> Dict[str, Any]:
    """Execute all built-in normal and edge-case validation tests against expected specs."""
    results: List[Dict[str, Any]] = []
    passed_count = 0

    for preset in PRESETS:
        exp = preset["expected"]
        auto_complete = bool(preset.get("auto_complete", False))
        case_errors: List[str] = []

        try:
            res = minimize_dfa(preset["dfa"], auto_complete=auto_complete)
        except DFAValidationError as exc:
            results.append(
                {
                    "id": preset["id"],
                    "name": preset["name"],
                    "category": preset["category"],
                    "passed": False,
                    "expected_states": exp["minimized_states"],
                    "actual_states": None,
                    "expected_unreachable": exp["unreachable_states"],
                    "actual_unreachable": None,
                    "equivalence_proven": False,
                    "string_checks_passed": 0,
                    "string_checks_total": len(exp["accept_strings"]) + len(exp["reject_strings"]),
                    "details": exc.message,
                }
            )
            continue

        actual_unreach = res["reachability"]["unreachable_states"]
        actual_min_count = res["metrics"]["minimized_states"]
        actual_classes = {frozenset(c) for c in res["table_filling"]["equivalence_classes"]}
        expected_classes = {frozenset(c) for c in exp["classes"]}
        eq_proven = bool(res["verification"]["equivalence_proof"]["equivalent"])
        algos_agree = bool(res["verification"]["algorithms_agree"])

        if actual_unreach != exp["unreachable_states"]:
            case_errors.append(
                f"Unreachable mismatch: expected {exp['unreachable_states']}, got {actual_unreach}."
            )
        if actual_min_count != exp["minimized_states"]:
            case_errors.append(
                f"Minimized count mismatch: expected {exp['minimized_states']}, got {actual_min_count}."
            )
        if actual_classes != expected_classes:
            case_errors.append(
                f"Equivalence classes mismatch: expected {exp['classes']}, got {res['table_filling']['equivalence_classes']}."
            )
        if not algos_agree:
            case_errors.append("Table-Filling and Partition Refinement disagreed.")
        if not eq_proven:
            case_errors.append("Product-DFA equivalence proof failed.")

        # Check all expected accepted & rejected strings on both original and minimized DFAs.
        from .models import parse_dfa_input

        orig_dfa = parse_dfa_input(preset["dfa"], auto_complete=auto_complete)
        min_dfa = parse_dfa_input(res["minimized_dfa"], auto_complete=False)
        str_total = 0
        str_passed = 0

        for s in exp["accept_strings"]:
            str_total += 1
            trace = trace_string_comparison(orig_dfa, min_dfa, s, res["quotient"]["orig_to_min"])
            if trace["orig_accepted"] and trace["min_accepted"] and trace["verdicts_match"]:
                str_passed += 1
            else:
                case_errors.append(f"Expected ACCEPT for '{s}', got orig={trace['orig_accepted']}, min={trace['min_accepted']}.")

        for s in exp["reject_strings"]:
            str_total += 1
            trace = trace_string_comparison(orig_dfa, min_dfa, s, res["quotient"]["orig_to_min"])
            if (not trace["orig_accepted"]) and (not trace["min_accepted"]) and trace["verdicts_match"]:
                str_passed += 1
            else:
                case_errors.append(f"Expected REJECT for '{s}', got orig={trace['orig_accepted']}, min={trace['min_accepted']}.")

        case_passed = len(case_errors) == 0
        if case_passed:
            passed_count += 1

        results.append(
            {
                "id": preset["id"],
                "name": preset["name"],
                "category": preset["category"],
                "passed": case_passed,
                "original_states": res["metrics"]["original_states"],
                "expected_states": exp["minimized_states"],
                "actual_states": actual_min_count,
                "expected_unreachable": exp["unreachable_states"],
                "actual_unreachable": actual_unreach,
                "expected_classes": [sorted(c) for c in exp["classes"]],
                "actual_classes": [sorted(c) for c in res["table_filling"]["equivalence_classes"]],
                "algorithms_agree": algos_agree,
                "equivalence_proven": eq_proven,
                "checked_product_states": res["verification"]["equivalence_proof"]["checked_product_states"],
                "string_checks_passed": str_passed,
                "string_checks_total": str_total,
                "details": "All checks passed." if case_passed else " | ".join(case_errors),
            }
        )

    return {
        "total": len(results),
        "passed": passed_count,
        "failed": len(results) - passed_count,
        "all_passed": passed_count == len(results),
        "cases": results,
    }
