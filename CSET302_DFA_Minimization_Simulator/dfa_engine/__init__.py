"""DFA Minimization Simulator core engine.

Implements formal DFA modeling, BFS unreachable-state elimination,
Myhill-Nerode table-filling, Moore/Hopcroft-style partition refinement,
quotient DFA construction, and product-automaton equivalence verification.
"""

from .models import DFA, DFAValidationError, parse_dfa_input, parse_text_dsl
from .reachability import compute_reachability
from .table_filling import run_table_filling
from .partition_refinement import run_partition_refinement
from .quotient import build_minimized_dfa, minimize_dfa
from .equivalence import verify_dfa_equivalence, trace_string_comparison

__all__ = [
    "DFA",
    "DFAValidationError",
    "parse_dfa_input",
    "parse_text_dsl",
    "compute_reachability",
    "run_table_filling",
    "run_partition_refinement",
    "build_minimized_dfa",
    "minimize_dfa",
    "verify_dfa_equivalence",
    "trace_string_comparison",
]
