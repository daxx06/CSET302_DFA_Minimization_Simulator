"""Comprehensive test suite for the CSET302 DFA Minimization Simulator."""

from __future__ import annotations

import json
import threading
import unittest
from urllib.error import HTTPError
from urllib.request import Request, urlopen

from dfa_engine import (
    DFAValidationError,
    minimize_dfa,
    parse_dfa_input,
    parse_text_dsl,
    trace_string_comparison,
    verify_dfa_equivalence,
)
from dfa_engine.presets import run_validation_suite
from dfa_engine.server import create_server


class TestDFAMinimizationEngine(unittest.TestCase):
    """Tests covering normal cases, textbook benchmarks, edge cases, and errors."""

    def test_builtin_validation_suite_all_pass(self) -> None:
        suite = run_validation_suite()
        self.assertEqual(suite["total"], 8)
        self.assertTrue(suite["all_passed"], f"Suite failures: {suite}")

    def test_incomplete_dfa_error_and_auto_complete(self) -> None:
        partial = {
            "states": ["q0", "q1"],
            "alphabet": ["0", "1"],
            "start_state": "q0",
            "accept_states": ["q1"],
            "transitions": {
                "q0": {"0": "q1"},
                "q1": {"1": "q1"},
            },
        }
        with self.assertRaises(DFAValidationError) as ctx:
            minimize_dfa(partial, auto_complete=False)
        err = ctx.exception.to_dict()
        self.assertTrue(err["can_auto_complete"])
        self.assertEqual(len(err["missing_transitions"]), 2)

        completed = minimize_dfa(partial, auto_complete=True)
        self.assertEqual(completed["original_dfa"]["dead_state_added"], "DEAD")
        self.assertEqual(completed["metrics"]["minimized_states"], 3)

    def test_dead_state_name_collision_avoidance(self) -> None:
        partial_with_dead = {
            "states": ["DEAD", "q1"],
            "alphabet": ["0", "1"],
            "start_state": "DEAD",
            "accept_states": ["q1"],
            "transitions": {
                "DEAD": {"0": "q1", "1": "DEAD"},
                "q1": {"0": "q1"},
            },
        }
        res = minimize_dfa(partial_with_dead, auto_complete=True)
        self.assertEqual(res["original_dfa"]["dead_state_added"], "TRAP")

    def test_single_state_dfa(self) -> None:
        single = {
            "states": ["q0"],
            "alphabet": ["a", "b"],
            "start_state": "q0",
            "accept_states": ["q0"],
            "transitions": {"q0": {"a": "q0", "b": "q0"}},
        }
        res = minimize_dfa(single)
        self.assertEqual(res["metrics"]["minimized_states"], 1)
        self.assertTrue(res["metrics"]["already_minimal"])
        self.assertEqual(res["table_filling"]["equivalence_classes"], [["q0"]])

    def test_non_first_start_state_ordering(self) -> None:
        dfa = {
            "states": ["A", "B", "C"],
            "alphabet": ["0", "1"],
            "start_state": "B",
            "accept_states": ["C"],
            "transitions": {
                "A": {"0": "A", "1": "C"},
                "B": {"0": "A", "1": "C"},
                "C": {"0": "C", "1": "C"},
            },
        }
        res = minimize_dfa(dfa)
        self.assertEqual(res["metrics"]["minimized_states"], 2)
        self.assertEqual(res["minimized_dfa"]["start_state"], "M0")
        self.assertIn("B", res["quotient"]["class_members"]["M0"])
        self.assertIn("A", res["quotient"]["class_members"]["M0"])

    def test_invalid_inputs_rejected(self) -> None:
        with self.assertRaises(DFAValidationError):
            parse_dfa_input({"states": [], "alphabet": ["0"], "start_state": "", "accept_states": [], "transitions": {}})

        with self.assertRaises(DFAValidationError):
            parse_dfa_input(
                {
                    "states": ["q0"],
                    "alphabet": ["ε"],
                    "start_state": "q0",
                    "accept_states": [],
                    "transitions": {"q0": {"ε": "q0"}},
                }
            )

        with self.assertRaises(DFAValidationError):
            parse_dfa_input(
                {
                    "states": ["q0"],
                    "alphabet": ["0"],
                    "start_state": "q0",
                    "accept_states": [],
                    "transitions": {"q0": {"0": "q99"}},
                }
            )

    def test_product_equivalence_detects_counterexample(self) -> None:
        dfa_a = parse_dfa_input(
            {
                "states": ["q0", "q1"],
                "alphabet": ["0", "1"],
                "start_state": "q0",
                "accept_states": ["q1"],
                "transitions": {"q0": {"0": "q1", "1": "q0"}, "q1": {"0": "q1", "1": "q0"}},
            }
        )
        dfa_b = parse_dfa_input(
            {
                "states": ["p0", "p1"],
                "alphabet": ["0", "1"],
                "start_state": "p0",
                "accept_states": ["p1"],
                "transitions": {"p0": {"0": "p0", "1": "p1"}, "p1": {"0": "p0", "1": "p1"}},
            }
        )
        eq = verify_dfa_equivalence(dfa_a, dfa_b)
        self.assertFalse(eq["equivalent"])
        self.assertIn(eq["counterexample"], {"0", "1"})

    def test_dsl_parser_and_string_tracer(self) -> None:
        dsl = """
        # Sample even number of 1s
        states: q0, q1
        alphabet: 0, 1
        start: q0
        accept: q0
        transitions:
        q0, 0 -> q0
        q0, 1 -> q1
        q1, 0 -> q1
        q1, 1 -> q0
        """
        payload = parse_text_dsl(dsl)
        res = minimize_dfa(payload)
        orig = parse_dfa_input(res["original_dfa"])
        minim = parse_dfa_input(res["minimized_dfa"])
        trace = trace_string_comparison(orig, minim, "1010", res["quotient"]["orig_to_min"])
        self.assertTrue(trace["orig_accepted"])
        self.assertTrue(trace["min_accepted"])
        self.assertEqual(len(trace["steps"]), 5)

        eps_trace = trace_string_comparison(orig, minim, "ε", res["quotient"]["orig_to_min"])
        self.assertTrue(eps_trace["orig_accepted"])
        self.assertEqual(len(eps_trace["steps"]), 1)


class TestSimulatorHTTPAPI(unittest.TestCase):
    """Integration tests against the live HTTP server endpoints."""

    @classmethod
    def setUpClass(cls) -> None:
        cls.server, cls.port = create_server("127.0.0.1", 0)
        cls.base_url = f"http://127.0.0.1:{cls.port}"
        cls.thread = threading.Thread(target=cls.server.serve_forever, daemon=True)
        cls.thread.start()

    @classmethod
    def tearDownClass(cls) -> None:
        cls.server.shutdown()
        cls.server.server_close()

    def _get(self, path: str) -> tuple[int, dict]:
        with urlopen(f"{self.base_url}{path}") as resp:
            return resp.status, json.loads(resp.read().decode("utf-8"))

    def _post(self, path: str, body: dict) -> tuple[int, dict]:
        data = json.dumps(body).encode("utf-8")
        req = Request(
            f"{self.base_url}{path}",
            data=data,
            headers={"Content-Type": "application/json"},
            method="POST",
        )
        try:
            with urlopen(req) as resp:
                return resp.status, json.loads(resp.read().decode("utf-8"))
        except HTTPError as err:
            return err.code, json.loads(err.read().decode("utf-8"))

    def test_api_endpoints(self) -> None:
        status, health = self._get("/api/health")
        self.assertEqual(status, 200)
        self.assertEqual(health["status"], "ok")

        status, presets = self._get("/api/presets")
        self.assertEqual(status, 200)
        self.assertEqual(len(presets["presets"]), 8)

        first_dfa = presets["presets"][0]["dfa"]
        status, min_res = self._post("/api/minimize", {"dfa": first_dfa, "auto_complete": False})
        self.assertEqual(status, 200)
        self.assertEqual(min_res["metrics"]["minimized_states"], 3)
        self.assertTrue(min_res["verification"]["equivalence_proof"]["equivalent"])

        status, trace_res = self._post(
            "/api/trace",
            {"dfa": first_dfa, "auto_complete": False, "input_string": "0101"},
        )
        self.assertEqual(status, 200)
        self.assertTrue(trace_res["orig_accepted"])
        self.assertTrue(trace_res["min_accepted"])

        status, suite = self._get("/api/validate-suite")
        self.assertEqual(status, 200)
        self.assertTrue(suite["all_passed"])

        partial = presets["presets"][6]["dfa"]
        status, err_res = self._post("/api/minimize", {"dfa": partial, "auto_complete": False})
        self.assertEqual(status, 400)
        self.assertTrue(err_res["can_auto_complete"])


if __name__ == "__main__":
    unittest.main()
