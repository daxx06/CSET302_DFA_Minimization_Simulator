# CSET302 — Individual Accountability & M2 Viva Preparation Guide

This guide prepares every group member for **Section 8 (Live Demonstration & Explanation)** and **Section 9 (Individual Accountability)** of the CSET302 Consolidated Plan.

---

## 1. Team Contribution Split (Batch 65)

| Member | Owned Module(s) | Key Concepts & Code to Explain in Viva |
| :--- | :--- | :--- |
| **1. Daksh Bhatnagar (`S24CSU2466`)** | `dfa_engine/models.py`, `dfa_engine/reachability.py`, `dfa_engine/server.py`, `run_simulator.py` | 5-tuple validation, `ε` alphabet guard, text DSL parser, incomplete DFA detection & `DEAD` trap completion, BFS unreachable state elimination, local HTTP server. |
| **2. Pranjal (`S24CSU2452`)** | `dfa_engine/table_filling.py`, Matrix Inspector UI | Myhill–Nerode distinguishability relation, Pass 0 (`ε`) vs synchronous Pass $k$ (`|w|=k`), shortest witness string reconstruction, Union-Find equivalence extraction. |
| **3. Kushal Garg (`S24CSEU2468`)** | `dfa_engine/partition_refinement.py`, `dfa_engine/quotient.py` | Initial $\Pi_0 = \{Q\setminus F, F\}$ (including $F=\emptyset$ / $F=Q$), transition signature tuples, split detection, fixed-point convergence, Quotient DFA synthesis & consistency assertions. |
| **4. Rakesh Kukkadapu (`S24CSEU2438`)** | `dfa_engine/equivalence.py`, `dfa_engine/presets.py`, `static/js/graph.js`, `tests/test_dfa_minimization.py` | Exact Product-DFA BFS equivalence proof ($L(M)=L(M')$), synchronized string tracer, layered SVG graph renderer & node dragging, 8-case validation suite & unit/API tests. |

---

## 2. Live M2 Demonstration Script (5 Minutes)

1. **Launch live simulator:** Run `python3 run_simulator.py` from `CSET302_DFA_Minimization_Simulator/`.
2. **Normal Case (`1. Classic 6-State DFA`):**
   - Point out the 5-stage pipeline bar at the top.
   - Show 6 states (`q0..q5`) recognizing binary strings ending in `01` minimizing by **50%** to 3 states `M0 {q0, q4}`, `M1 {q1, q3}`, `M2 {q2, q5}`.
3. **Textbook Benchmark with Unreachable State + Multi-Pass Splitting (`2. Hopcroft–Ullman 8-State DFA`):**
   - Switch preset to #2. Click **Reset** on BFS and step through `Next` to show state `D` never being reached (`Unreachable: D`).
   - Open **Table-Filling** tab: click cell `(G, A)` to display `×₂` with witness symbol `0` and shortest distinguishing string `01`.
   - Open **Partition Refinement** tab: step `Π₀ → Π₁ → Π₂ → Π₃` showing `{A, E, G}` splitting into `{A, E}` and `{G}` in `Π₂`.
4. **Edge Case (`7. Partial DFA -> DEAD State`):**
   - Switch to Preset #7, uncheck `Auto-complete`, click **Run DFA Minimization** to demonstrate missing-transition validation, then click **Auto-Complete with DEAD State & Minimize**.
5. **Custom Input + String Trace + Validation Suite:**
   - Open **String Tester & Validation Suite**, trace `01` and `ε` side-by-side, and click **Run All 8 Test Cases** showing `ALL 8/8 TEST CASES PASSED` + `Product-DFA Proven`.
6. **Terminal Tests (if asked):** Run `python3 -m unittest discover -s tests -v` showing `9/9 OK`.

---

## 3. Essential Automata Theory Viva Questions & Answers

1. **Why must unreachable states be removed *before* running Table-Filling or Partition Refinement?**
   - Unreachable states do not affect $L(M)$, yet keeping an unreachable state (especially an unreachable accepting state like `u2` in Preset #3) can either remain isolated or falsely merge/split tables and prevent a true minimal state count. Furthermore, the Myhill–Nerode theorem applies to states reachable from $q_0$.
2. **What makes two states $p$ and $q$ equivalent ($p \equiv_M q$)?**
   - For every string $w \in \Sigma^*$, $\hat{\delta}(p, w) \in F \iff \hat{\delta}(q, w) \in F$. That means replacing $p$ with $q$ changes no future acceptance outcome.
3. **Is $\equiv_M$ an equivalence relation? Why does that matter?**
   - Yes: it is reflexive, symmetric, and transitive. That guarantees the reachable states partition cleanly into disjoint equivalence classes (quotient states $Q'$), and $\delta'([q], a) = [\delta(q, a)]$ is well-defined independent of which representative member $q \in [q]$ is chosen.
4. **How do Table-Filling and Partition Refinement relate to each other?**
   - They compute the exact same equivalence classes: Table-Filling works bottom-up by finding *distinguishable* pairs ($(p, q)$ separated in Pass $k$ iff their shortest distinguishing string has length $k$), while Partition Refinement works top-down by splitting *congruence blocks* ($\Pi_k$ groups states with identical future behavior on all strings of length $\le k$). Our engine asserts both match on every run.
5. **What happens if $F = \emptyset$ or $F = Q$?**
   - In $\Pi_0$, one block of $\{Q \setminus F, F\}$ is empty and omitted; every reachable state has the same transition signature pointing to that single block, so the DFA immediately collapses to **1 state** (accepting all strings $\Sigma^*$ if $F = Q$, or $\emptyset$ if $F = \emptyset$).
6. **How does your simulator prove $L(M) = L(M')$ instead of only checking finite sample strings?**
   - It runs a BFS over the **product automaton** $Q \times Q'$ starting from $(q_0, q_0')$. Since $Q \times Q'$ is finite, if no reachable pair $(u, v)$ has $(u \in F) \ne (v \in F')$, no string of *any* length in $\Sigma^*$ can ever be accepted by one and rejected by the other.
7. **What are the current limitations of this simulator?**
   - It assumes deterministic automata (NFAs or $\varepsilon$-NFAs must be converted to a DFA via subset construction first; partial DFAs require `DEAD` state completion). Also, synchronous Table-Filling is $O(|\Sigma|\cdot n^3)$ whereas Hopcroft's worklist algorithm achieves $O(|\Sigma| \cdot n \log n)$ for massive DFAs (thousands of states), though educational DFAs typically have $n \le 25$ where step-by-step clarity is prioritized.
