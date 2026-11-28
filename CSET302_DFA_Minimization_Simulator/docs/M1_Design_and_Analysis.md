# CSET302 — Milestone-I: Problem Analysis & Project Design

**Course:** CSET302 — Automata Theory and Computability (3rd Year B.Tech.)  
**Topic #3:** DFA Minimization (Unreachable / Equivalent-State Identification using Table-Filling & Partition Refinement)  
**Tutorial Batch:** Batch 65  
**Team Members:**
1. Daksh Bhatnagar (`S24CSU2466`)
2. Pranjal (`S24CSU2452`)
3. Kushal Garg (`S24CSEU2468`)
4. Rakesh Kukkadapu (`S24CSEU2438`)

---

## 1. Problem Definition & Formal Automata Specification

### 1.1 Problem Statement & Objectives
In compiler lexical analyzers, protocol verification, and pattern-matching engines, Deterministic Finite Automata (DFAs) produced from regular expressions or subset construction often contain redundant states (unreachable states or indistinguishable state pairs). This inflates memory footprints and complicates hardware/software implementations.

**Objectives:**
1. Accept any user-defined DFA $M$ dynamically via an interactive transition builder, text DSL, or JSON specification, including validation and optional trap-state completion for partial DFAs.
2. Identify and eliminate all unreachable states from $q_0$ using Breadth-First Search (BFS).
3. Implement **both** classical DFA minimization algorithms—**Myhill–Nerode Table-Filling** and **Partition Refinement ($\Pi_0, \Pi_1, \dots, \Pi_k$)**—with synchronized step-by-step visualization and witness inspection.
4. Construct the unique minimal quotient DFA $M'$ and verify language equivalence $L(M) = L(M')$ formally using Product-DFA reachability and interactive string tracing.

### 1.2 Formal Mathematical Specification
A Deterministic Finite Automaton is formally defined as a 5-tuple:
$$M = (Q, \Sigma, \delta, q_0, F)$$
where:
- $Q$ is a finite, non-empty set of states;
- $\Sigma$ is a finite, non-empty input alphabet ($\varepsilon \notin \Sigma$);
- $\delta : Q \times \Sigma \to Q$ is a total transition function (extended to strings via $\hat{\delta}(q, \varepsilon) = q$ and $\hat{\delta}(q, wa) = \delta(\hat{\delta}(q, w), a)$);
- $q_0 \in Q$ is the unique initial state;
- $F \subseteq Q$ is the set of accepting (final) states.

**Step 1 — Reachable Sub-automaton ($Q_{\text{reach}}$):**  
$$Q_{\text{reach}} = \{ q \in Q \mid \exists w \in \Sigma^*,\ \hat{\delta}(q_0, w) = q \}$$
All states in $Q \setminus Q_{\text{reach}}$ have zero effect on $L(M)$ and are pruned first.

**Step 2 — Myhill–Nerode State Equivalence ($\equiv_M$):**  
For $p, q \in Q_{\text{reach}}$, states $p$ and $q$ are **indistinguishable** ($p \equiv_M q$) iff for every suffix $w \in \Sigma^*$:
$$\hat{\delta}(p, w) \in F \iff \hat{\delta}(q, w) \in F$$
Conversely, $p$ and $q$ are **distinguishable** ($p \not\equiv_M q$) if there exists a witness string $w \in \Sigma^*$ such that one of $\hat{\delta}(p, w), \hat{\delta}(q, w)$ is in $F$ and the other is not.

**Step 3 — Minimal Quotient DFA ($M' = M / {\equiv_M}$):**  
Let $[q] = \{ p \in Q_{\text{reach}} \mid p \equiv_M q \}$ denote the equivalence class of $q$. The minimal DFA is:
$$M' = (Q', \Sigma, \delta', q_0', F')$$
where $Q' = \{ [q] \mid q \in Q_{\text{reach}} \}$, $\delta'([q], a) = [\delta(q, a)]$, $q_0' = [q_0]$, and $F' = \{ [q] \mid q \in F \cap Q_{\text{reach}} \}$. By the Myhill–Nerode Theorem, $M'$ has the minimum possible number of states among all DFAs recognizing $L(M)$ and is unique up to state renaming (isomorphism).

---

## 2. Existing Tools Analysis & Feasibility

| Tool / Library | Strengths | Limitations (Gap Addressed by Our Simulator) |
| :--- | :--- | :--- |
| **JFLAP** | Mature desktop educational tool supporting NFA/DFA/PDA/TM; includes DFA minimization UI. | Requires Java runtime; dated Swing UI; does not show side-by-side Table-Filling + Partition Refinement witness strings, nor formal Product-DFA proof or modern JSON/DSL export. |
| **FSM Simulator / Web Visualizers** | Quick browser-based graph drawing and string simulation. | Usually focuses on string execution only; rarely implements both Myhill–Nerode triangular matrices and $\Pi_k$ signature tables simultaneously. |
| **Python `automata-lib`** | Clean programmatic API for DFA operations (`minify()`). | Headless library with zero interactive visual step-by-step inspection, no intermediate matrix/partition trace, and requires pip installation. |
| **Our CSET302 Simulator** | Zero-dependency Python + Browser SVG UI; dual algorithms cross-verified; clickable witness matrix; Product-DFA proof; built-in 8-case test suite. | Runs locally via standard Python 3.9+ without internet or external libraries; directly satisfies every M1/M2 rubric criterion. |

**Feasibility Conclusion:** High technical feasibility. Python's standard library (`http.server`, `collections`, `dataclasses`, `unittest`) handles all automata logic cleanly in under 700 lines, while native SVG/DOM rendering delivers responsive diagrams with zero build-tool overhead.

---

## 3. System Architecture & Workflow

```
+-----------------------+     HTTP JSON     +---------------------------------------+
|  Browser UI (static/) | <---------------> |  Python HTTP Server (dfa_engine/)     |
|                       |                   |                                       |
| - Table / DSL / JSON  |                   | 1. models.py      (Validate/Complete) |
| - SVG Graph Canvas    |                   | 2. reachability.py (BFS from q0)      |
| - Triangular Matrix   |                   | 3. table_filling.py (Myhill-Nerode)   |
| - Partition Timeline  |                   | 4. partition_refinement.py (Pi_k)     |
| - String Tracer       |                   | 5. quotient.py    (M' + Metrics)      |
| - Test Suite Runner   |                   | 6. equivalence.py (Product-DFA Proof) |
+-----------------------+                   +---------------------------------------+
```

### Pipeline Stages (Minimum Technical Standard)
1. **User Input:** Interactive table builder, Text DSL, JSON, or 8 curated presets + optional `DEAD` trap completion.
2. **Algorithm:** BFS reachability $\to$ Dual Table-Filling & Partition Refinement $\to$ Quotient Construction.
3. **Step-by-Step Processing / Visualization:** Synchronized playback steppers, draggable color-coded SVG diagrams, clickable distinguishability cells, and $\Pi_k$ transition signature tables.
4. **Result:** Minimized 5-tuple $M'$, state-mapping breakdown, and reduction percentages.
5. **Validation:** Exact Product-DFA BFS proof over $Q \times Q'$, simultaneous string tracer, and 8 automated benchmark/edge-case tests.

---

## 4. Algorithms & Pseudocode

### 4.1 Phase 1 — Reachability (BFS)
```text
REACHABLE-STATES(Q, Sigma, delta, q0):
    visited <- {q0}
    queue <- [q0]
    while queue is not empty:
        u <- DEQUEUE(queue)
        for each a in Sigma:
            v <- delta(u, a)
            if v not in visited:
                visited <- visited U {v}
                ENQUEUE(queue, v)
    return [q in Q where q in visited], [q in Q where q not in visited]
```
**Complexity:** $O(|Q| \cdot |\Sigma|)$ time, $O(|Q|)$ space.

### 4.2 Phase 2A — Table-Filling (Myhill–Nerode)
```text
TABLE-FILLING(Q_reach, Sigma, delta, F):
    // Pass 0: Base case (distinguished by epsilon)
    for each unordered pair (p, q) with p != q:
        if (p in F) != (q in F):
            mark[p, q] <- (pass=0, witness="epsilon")

    // Inductive passes: synchronous pass k finds shortest witness length k
    k <- 1
    repeat:
        newly_marked <- empty list
        for each unmarked pair (p, q):
            for each a in Sigma:
                p' <- delta(p, a), q' <- delta(q, a)
                if p' != q' and mark[p', q'] exists from pass < k:
                    newly_marked.add((p, q), pass=k, witness=a + mark[p', q'].witness)
                    break
        if newly_marked is empty:
            break
        commit newly_marked into mark
        k <- k + 1

    return connected components of unmarked pairs as equivalence classes
```
**Complexity:** At most $\binom{n}{2}$ pairs, each scanned up to $O(n)$ passes over $|\Sigma|$ symbols $\implies O(|\Sigma| \cdot n^3)$ worst-case in naive synchronous form (or $O(|\Sigma| \cdot n^2)$ with reverse-dependency queues), where $n = |Q_{\text{reach}}|$.

### 4.3 Phase 2B — Partition Refinement ($\Pi_k$)
```text
PARTITION-REFINEMENT(Q_reach, Sigma, delta, F):
    Pi <- non-empty blocks of {Q_reach \ F, F}
    repeat:
        Pi_next <- empty list
        for each block B in Pi:
            group states q in B by signature tuple (block_id(delta(q, a)) for a in Sigma)
            append each signature group to Pi_next
        if Pi_next == Pi:
            return Pi
        Pi <- Pi_next
```
**Complexity:** Each refinement round computes signatures in $O(|\Sigma| \cdot n)$ and runs at most $n$ rounds $\implies O(|\Sigma| \cdot n^2)$ total time.

### 4.4 Phase 4 — Product-DFA Equivalence Proof
```text
PROVE-EQUIVALENCE(M1, M2):
    visited <- {(M1.q0, M2.q0)}
    queue <- [(M1.q0, M2.q0, "")]
    while queue is not empty:
        (u, v, path) <- DEQUEUE(queue)
        if (u in M1.F) != (v in M2.F):
            return NOT_EQUIVALENT(counterexample=path)
        for each a in Sigma:
            next_pair <- (M1.delta(u, a), M2.delta(v, a))
            if next_pair not in visited:
                visited.add(next_pair)
                ENQUEUE(queue, (next_pair.0, next_pair.1, path + a))
    return EQUIVALENT(checked=len(visited))
```

---

## 5. Manually Solved Validation Example (Hopcroft–Ullman 8-State DFA)

Consider $M = (\{A, B, C, D, E, F, G, H\}, \{0, 1\}, \delta, A, \{C\})$ with transitions:

| State | $\delta(\cdot, 0)$ | $\delta(\cdot, 1)$ | Accepting? |
| :---: | :---: | :---: | :---: |
| **$\to A$** | $B$ | $F$ | No |
| $B$ | $G$ | $C$ | No |
| **$C^*$** | $A$ | $C$ | **Yes** |
| $D$ | $C$ | $G$ | No |
| $E$ | $H$ | $F$ | No |
| $F$ | $C$ | $G$ | No |
| $G$ | $G$ | $E$ | No |
| $H$ | $G$ | $C$ | No |

### Step 1: Reachability from $A$
- Queue starts $[A]$.
- Expand $A \to B, F$; expand $B \to G, C$; expand $F \to C, G$; expand $G \to G, E$; expand $C \to A, C$; expand $E \to H, F$; expand $H \to G, C$.
- **Reachable:** $\{A, B, C, E, F, G, H\}$ (7 states).
- **Unreachable Removed:** $\{D\}$ (never targeted by any transition).

### Step 2: Partition Refinement on $\{A, B, C, E, F, G, H\}$
- **$\Pi_0$ (0-Equivalence):**  
  $$\Pi_0 = \{\ B_0=\{A, B, E, F, G, H\},\quad B_1=\{C\}\ \}$$
- **$\Pi_1$ (1-Equivalence Signatures over $\Pi_0$):**
  - $A: (B\to B_0,\ F\to B_0) = (B_0, B_0)$
  - $B: (G\to B_0,\ C\to B_1) = (B_0, B_1)$
  - $E: (H\to B_0,\ F\to B_0) = (B_0, B_0)$
  - $F: (C\to B_1,\ G\to B_0) = (B_1, B_0)$
  - $G: (G\to B_0,\ E\to B_0) = (B_0, B_0)$
  - $H: (G\to B_0,\ C\to B_1) = (B_0, B_1)$
  - $C: (A\to B_0,\ C\to B_1)$ (singleton)  
  $$\Pi_1 = \{\ B_0=\{A, E, G\},\ B_1=\{B, H\},\ B_2=\{C\},\ B_3=\{F\}\ \}$$
- **$\Pi_2$ (2-Equivalence Signatures over $\Pi_1$):**
  - Inside $\{A, E, G\}$:
    - $A: (B\to B_1,\ F\to B_3) = (B_1, B_3)$
    - $E: (H\to B_1,\ F\to B_3) = (B_1, B_3)$
    - $G: (G\to B_0,\ E\to B_0) = (B_0, B_0) \implies$ **$G$ splits from $\{A, E\}$!**
  - Inside $\{B, H\}$:
    - $B: (G\to B_0,\ C\to B_2) = (B_0, B_2)$
    - $H: (G\to B_0,\ C\to B_2) = (B_0, B_2) \implies$ stays intact!  
  $$\Pi_2 = \{\ \{A, E\},\ \{B, H\},\ \{C\},\ \{F\},\ \{G\}\ \}$$
- **$\Pi_3$ (Convergence):** Re-evaluating signatures over $\Pi_2$ causes zero splits ($\Pi_3 = \Pi_2$).

### Step 3: Cross-Check with Table-Filling Witnesses
- Pass 0 ($\varepsilon$): $(C, X)$ marked for all $X \in \{A, B, E, F, G, H\}$ (6 pairs).
- Pass 1 ($|w|=1$): e.g., $(B, A)$ separated on `1` because $\delta(B,1)=C \in F$ while $\delta(A,1)=F \notin F$. Total 11 pairs marked.
- Pass 2 ($|w|=2$): $(G, A)$ separated on `0` because $(\delta(G,0),\delta(A,0)) = (G, B)$, marked in Pass 1 (shortest distinguishing string `01`). Similarly $(G, E)$ separated on `0` (string `01`).
- Unmarked remaining pairs: **$(E, A)$** and **$(H, B)$**.

### Step 4: Minimized DFA $M'$ (5 States, 37.5% Reduction)
- $M_0 = \{A, E\}$ (Start), $M_1 = \{B, H\}$, $M_2 = \{C\}$ (Accept), $M_3 = \{F\}$, $M_4 = \{G\}$.
- Transitions: $\delta'(M_0, 0)=M_1, \delta'(M_0, 1)=M_3$; $\delta'(M_1, 0)=M_4, \delta'(M_1, 1)=M_2$; $\delta'(M_2, 0)=M_0, \delta'(M_2, 1)=M_2$; $\delta'(M_3, 0)=M_2, \delta'(M_3, 1)=M_4$; $\delta'(M_4, 0)=M_4, \delta'(M_4, 1)=M_0$.
- **Simulator Verification:** Matches our simulator output (`M0..M4`, 1 unreachable removed, 2 equivalent merged, Product-DFA equivalence proven across 7 reachable product state pairs).
