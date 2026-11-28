# CSET302 — DFA Minimization Simulator

Interactive web and Python simulator for **DFA Minimization** (Topic #3, CSET302: *Automata Theory and Computability*).  
Implements the full pipeline:

`User Input → Reachability (BFS) → Table-Filling & Partition Refinement → Quotient DFA → Validation`

---

## Features

1. **Dynamic Input Builder**
   - Interactive state/alphabet/transition matrix editor with missing-transition detection.
   - Text DSL (`q0, 0 -> q1`) and JSON import/export modes.
   - Optional one-click auto-completion of partial DFAs using a fresh `DEAD` / `TRAP` state.
   - 8 curated presets covering textbook benchmarks (`Hopcroft–Ullman 8-State DFA`, `Ends with '01'`) and edge cases (`F = ∅`, `F = Q`, already minimal, unreachable accepting cycles, partial DFA, 3-symbol alphabet).
2. **Phase 1 — Reachability Analysis (BFS)**
   - Step-by-step BFS queue/visited trace starting from `q₀`.
   - Identifies and removes unreachable states before equivalence partitioning.
3. **Phase 2A & 2B — Dual Minimization Engines**
   - **Myhill–Nerode Table-Filling:** Lower-triangular matrix animated per pass (`Pass 0`, `Pass 1`, ...) with clickable cells showing the witness symbol and shortest distinguishing string.
   - **Partition Refinement (`Π₀ → Π₁ → ... → Πₖ`):** Color-coded blocks, transition signature tables per round, and cumulative split reasoning.
   - Cross-verifies that both algorithms produce identical equivalence classes.
4. **Phase 3 — Quotient DFA Construction & Interactive SVG Graphs**
   - Layered SVG layout with draggable nodes, bidirectional curved edges, self-loops, double accepting rings, and SVG export.
   - Displays state mapping (`Merged`, `Unique`, `Unreachable Removed`), formal 5-tuple `M′`, and reduction metrics.
5. **Phase 4 — Formal Verification & Validation**
   - **Product-DFA Equivalence Proof:** Exact BFS over `Q × Q′` proving `L(M) = L(M′)` over all strings in `Σ*`.
   - **Synchronized String Tracer:** Steps character-by-character (including `ε`) on both `M` and `M′` side-by-side.
   - **Built-in 8-Case Validation Suite:** Compares expected vs. generated states, unreachable sets, equivalence classes, and string verdicts.

---

## Quick Start (Zero External Dependencies)

Requires **Python 3.9+** (uses only the Python standard library to run the simulator).

```bash
cd CSET302_DFA_Minimization_Simulator
python3 run_simulator.py
```

The simulator opens automatically in your browser at `http://127.0.0.1:8765/`.

Optional flags:

```bash
python3 run_simulator.py --port 9000 --no-browser
```

---

## Running Automated Tests

```bash
cd CSET302_DFA_Minimization_Simulator
python3 -m unittest discover -s tests -v
```

---

## Project Structure

```
CSET302_DFA_Minimization_Simulator/
├── run_simulator.py                   # Entry point launching HTTP server & browser
├── dfa_engine/
│   ├── models.py                      # Formal DFA model, validation, DEAD completion, DSL parser
│   ├── reachability.py                # Phase 1: BFS reachable states & step snapshots
│   ├── table_filling.py               # Phase 2A: Myhill-Nerode matrix & witness strings
│   ├── partition_refinement.py        # Phase 2B: Moore/Hopcroft k-equivalence partitions
│   ├── quotient.py                    # Phase 3: Quotient DFA construction & pipeline
│   ├── equivalence.py                 # Phase 4: Product-DFA equivalence proof & string tracer
│   ├── presets.py                     # 8 presets & expected-vs-actual validation suite
│   └── server.py                      # Zero-dependency JSON API + static file server
├── static/
│   ├── index.html                     # Single-page simulator UI
│   ├── css/style.css                  # Academic/engineering UI styles
│   └── js/
│       ├── api.js                     # Backend fetch wrapper
│       ├── graph.js                   # Interactive SVG graph renderer & SVG exporter
│       ├── stepper.js                 # Reusable step playback controller
│       └── app.js                     # UI bindings, builder, matrix & validation views
├── tests/
│   └── test_dfa_minimization.py       # Unit & HTTP API integration tests
└── docs/
    ├── M1_Design_and_Analysis.md      # M1 design, formal spec, pseudocode & manual trace
    ├── M2_Technical_Report.html       # Printable M2 HTML report
    ├── M2_Technical_Report.pdf        # Final M2 PDF report with embedded screenshots
    ├── Viva_and_Accountability_Guide.md # Demo script, 5-member split & viva Q&A
    ├── capture_screenshots.py         # Playwright E2E UI verification & screenshot script
    ├── generate_report.py             # Generates M2_Technical_Report.pdf from HTML
    └── screenshots/                   # Real live screenshots of the running simulator
```
