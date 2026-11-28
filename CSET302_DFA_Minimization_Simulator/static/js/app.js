/**
 * Main UI controller for the CSET302 DFA Minimization Simulator.
 */
(() => {
  const esc = (val) =>
    String(val ?? "")
      .replace(/&/g, "&amp;")
      .replace(/</g, "&lt;")
      .replace(/>/g, "&gt;")
      .replace(/"/g, "&quot;");

  const state = {
    presets: [],
    currentPreset: null,
    dfa: {
      states: ["q0", "q1"],
      alphabet: ["0", "1"],
      start_state: "q0",
      accept_states: ["q1"],
      transitions: {
        q0: { 0: "q1", 1: "q0" },
        q1: { 0: "q1", 1: "q1" },
      },
    },
    result: null,
    traceResult: null,
    selectedTfCell: null,
  };

  // DOM helpers
  const $ = (id) => document.getElementById(id);

  // SVG Canvases
  const origCanvas = new DFAGraph.GraphCanvas($("svg-original"));
  const minCanvas = new DFAGraph.GraphCanvas($("svg-minimized"));
  const traceOrigCanvas = new DFAGraph.GraphCanvas($("svg-trace-orig"));
  const traceMinCanvas = new DFAGraph.GraphCanvas($("svg-trace-min"));

  // Playback Steppers
  const bfsStepper = new StepPlayback({
    playButton: $("bfs-play"),
    onStepChange: (idx) => renderBfsStep(idx),
  });
  const tfStepper = new StepPlayback({
    playButton: $("tf-play"),
    onStepChange: (idx) => renderTableFillingStep(idx),
  });
  const prStepper = new StepPlayback({
    playButton: $("pr-play"),
    onStepChange: (idx) => renderPartitionStep(idx),
  });
  const strStepper = new StepPlayback({
    playButton: $("str-play"),
    intervalMs: 950,
    onStepChange: (idx) => renderStringTraceStep(idx),
  });

  function dfaToDsl(dfa) {
    const lines = [
      `states: ${dfa.states.join(", ")}`,
      `alphabet: ${dfa.alphabet.join(", ")}`,
      `start: ${dfa.start_state}`,
      `accept: ${dfa.accept_states.length ? dfa.accept_states.join(", ") : "none"}`,
      "transitions:",
    ];
    for (const s of dfa.states) {
      const row = dfa.transitions[s] || {};
      for (const sym of dfa.alphabet) {
        if (row[sym]) lines.push(`${s}, ${sym} -> ${row[sym]}`);
      }
    }
    return lines.join("\n");
  }

  function syncTextEditorsFromState() {
    $("dsl-textarea").value = dfaToDsl(state.dfa);
    $("json-textarea").value = JSON.stringify(state.dfa, null, 2);
  }

  function renderBuilder() {
    const dfa = state.dfa;

    // States chips
    $("states-chips").innerHTML = dfa.states
      .map(
        (s) =>
          `<span class="chip">${esc(s)} <button type="button" data-del-state="${esc(s)}" title="Remove state">×</button></span>`
      )
      .join("");

    // Alphabet chips
    $("alphabet-chips").innerHTML = dfa.alphabet
      .map(
        (sym) =>
          `<span class="chip">${esc(sym)} <button type="button" data-del-sym="${esc(sym)}" title="Remove symbol">×</button></span>`
      )
      .join("");

    // Transition matrix table
    const table = $("builder-table");
    const headerCells = dfa.alphabet.map((sym) => `<th>δ(·, ${esc(sym)})</th>`).join("");
    const rowsHtml = dfa.states
      .map((s) => {
        const isStart = dfa.start_state === s;
        const isAccept = dfa.accept_states.includes(s);
        const rowTrans = dfa.transitions[s] || {};
        const transCells = dfa.alphabet
          .map((sym) => {
            const val = rowTrans[sym] || "";
            const isMissing = !val || !dfa.states.includes(val);
            const opts = [
              `<option value="">—</option>`,
              ...dfa.states.map(
                (t) => `<option value="${esc(t)}" ${t === val ? "selected" : ""}>${esc(t)}</option>`
              ),
            ].join("");
            return `<td><select class="${isMissing ? "missing-cell" : ""}" data-src="${esc(s)}" data-sym="${esc(sym)}">${opts}</select></td>`;
          })
          .join("");

        return `<tr>
          <td><strong>${esc(s)}</strong></td>
          <td><input type="radio" name="start-state" value="${esc(s)}" ${isStart ? "checked" : ""} /></td>
          <td><input type="checkbox" data-accept="${esc(s)}" ${isAccept ? "checked" : ""} /></td>
          ${transCells}
        </tr>`;
      })
      .join("");

    table.innerHTML = `
      <thead>
        <tr>
          <th>State</th>
          <th>Start q₀</th>
          <th>Accept F</th>
          ${headerCells}
        </tr>
      </thead>
      <tbody>${rowsHtml}</tbody>
    `;

    syncTextEditorsFromState();
  }

  function showErrorBanner(err) {
    const banner = $("error-banner");
    const payload = err && err.payload ? err.payload : {};
    const listHtml =
      payload.errors && payload.errors.length > 1
        ? `<ul style="margin:6px 0 0;padding-left:18px;">${payload.errors
            .slice(0, 6)
            .map((e) => `<li>${esc(e)}</li>`)
            .join("")}</ul>`
        : "";
    const autoBtn = payload.can_auto_complete
      ? `<div><button id="btn-inline-autocomplete" class="btn btn-primary btn-small" type="button">Auto-Complete with DEAD State &amp; Minimize</button></div>`
      : "";

    banner.innerHTML = `<strong>Validation Error:</strong> ${esc(err.message || "Invalid DFA")}${listHtml}${autoBtn}`;
    banner.classList.remove("hidden");

    const inlineBtn = $("btn-inline-autocomplete");
    if (inlineBtn) {
      inlineBtn.addEventListener("click", () => {
        $("chk-autocomplete").checked = true;
        runMinimization();
      });
    }
  }

  function hideErrorBanner() {
    $("error-banner").classList.add("hidden");
    $("error-banner").innerHTML = "";
  }

  function buildClassColorMap() {
    const res = state.result;
    if (!res || !$("chk-color-classes").checked) return {};
    const map = {};
    const classes = res.table_filling.equivalence_classes || [];
    classes.forEach((cls, idx) => {
      cls.forEach((s) => {
        map[s] = idx;
      });
    });
    return map;
  }

  function buildMinimizedColorMap() {
    const res = state.result;
    if (!res || !$("chk-color-classes").checked) return {};
    const map = {};
    (res.minimized_dfa.states || []).forEach((cid, idx) => {
      map[cid] = idx;
    });
    return map;
  }

  async function runMinimization() {
    hideErrorBanner();
    const autoComplete = $("chk-autocomplete").checked;
    try {
      const res = await DFA_API.minimize(state.dfa, autoComplete);
      state.result = res;
      state.selectedTfCell = null;
      renderAllResults();
      await runStringTrace();
    } catch (err) {
      showErrorBanner(err);
      origCanvas.render(state.dfa, {}, true);
    }
  }

  function renderAllResults() {
    const res = state.result;
    if (!res) return;

    // KPI strip
    const m = res.metrics;
    $("kpi-orig").textContent = String(m.original_states);
    $("kpi-unreach").textContent = String(m.unreachable_removed);
    $("kpi-merged").textContent = String(m.equivalent_merged);
    $("kpi-min").textContent = String(m.minimized_states);
    $("kpi-pct").textContent = `${m.reduction_percent}%`;

    const eq = res.verification.equivalence_proof;
    $("kpi-proof").textContent = eq.equivalent
      ? `PROVEN (${eq.checked_product_states} pairs)`
      : "MISMATCH";
    $("kpi-proof-card").classList.toggle("proven", Boolean(eq.equivalent));

    // Setup steppers (start at final state of BFS so user immediately sees colored minimized output,
    // while Reset / Prev lets them step from Step 0!)
    const bfsSteps = res.reachability.steps || [];
    bfsStepper.setSteps(bfsSteps.length, bfsSteps.length - 1);

    const tfPasses = res.table_filling.passes || [];
    tfStepper.setSteps(tfPasses.length, tfPasses.length - 1);

    const prRounds = res.partition_refinement.rounds || [];
    prStepper.setSteps(prRounds.length, prRounds.length - 1);

    renderQuotientTab();
    renderSampleStringChips();
  }

  function renderBfsStep(idx) {
    const res = state.result;
    if (!res) return;
    const steps = res.reachability.steps || [];
    const step = steps[idx] || steps[0];
    $("bfs-step-label").textContent = `Step ${idx} / ${steps.length - 1}`;
    $("bfs-description").textContent = step.description;

    const queueText = step.queue.length ? step.queue.join(", ") : "∅";
    const visitedText = step.visited.join(", ");
    const unreachList = res.reachability.unreachable_states;
    const unreachText =
      idx === steps.length - 1
        ? unreachList.length
          ? unreachList.join(", ")
          : "None (All reachable)"
        : "Pending BFS completion";

    $("bfs-queue-strip").innerHTML = `
      <span class="bfs-pill"><strong>Queue:</strong> [${esc(queueText)}]</span>
      <span class="bfs-pill"><strong>Visited (${step.visited.length}):</strong> {${esc(visitedText)}}</span>
      <span class="bfs-pill"><strong>Unreachable:</strong> ${esc(unreachText)}</span>
    `;

    const isComplete = step.action === "complete";
    origCanvas.render(res.original_dfa, {
      activeStates: step.current_state ? [step.current_state] : [],
      visitedStates: isComplete ? null : step.visited,
      unreachableStates: isComplete ? res.reachability.unreachable_states : [],
      stateColorIndex: isComplete ? buildClassColorMap() : {},
    });

    minCanvas.render(res.minimized_dfa, {
      stateColorIndex: buildMinimizedColorMap(),
      subLabels: res.quotient.class_labels,
    });
  }

  function renderTableFillingStep(idx) {
    const res = state.result;
    if (!res) return;
    const tf = res.table_filling;
    const passes = tf.passes || [];
    const current = passes[idx] || passes[0];

    $("tf-step-label").textContent = `Pass ${idx} / ${passes.length - 1}`;
    $("tf-description").textContent = `${current.title}: ${current.description}`;

    const states = tf.states;
    const snap = current.table_snapshot || {};
    const newlyMarkedKeys = new Set(
      (current.newly_marked || []).map((item) => `${item.pair[0]}|${item.pair[1]}`)
    );

    // Render lower-triangular table
    let html = `<table class="tf-grid"><thead><tr><th></th>`;
    for (let j = 0; j < states.length - 1; j++) {
      html += `<th>${esc(states[j])}</th>`;
    }
    html += `</tr></thead><tbody>`;

    for (let i = 1; i < states.length; i++) {
      html += `<tr><th>${esc(states[i])}</th>`;
      for (let j = 0; j < states.length - 1; j++) {
        if (j >= i) {
          html += `<td class="tf-blank"></td>`;
          continue;
        }
        const key = `${states[i]}|${states[j]}`;
        const cell = snap[key] || { marked: false };
        let cls = "tf-cell ";
        let label = "";
        if (cell.marked) {
          cls += cell.pass === 0 ? "pass-0" : cell.pass === 1 ? "pass-1" : "pass-2";
          label = `×<sub>${cell.pass}</sub>`;
        } else {
          cls += "unmarked";
          label = "—";
        }
        if (newlyMarkedKeys.has(key)) cls += " new-this-pass";
        if (state.selectedTfCell === key) cls += " selected";

        html += `<td class="${cls}" data-tf-key="${esc(key)}">${label}</td>`;
      }
      html += `</tr>`;
    }
    html += `</tbody></table>`;

    if (states.length <= 1) {
      html = `<p class="muted">Only 1 reachable state (${esc(states[0] || "")}); no pairs to compare.</p>`;
    }
    $("tf-matrix-container").innerHTML = html;

    // Pass log
    $("tf-pass-log").innerHTML = passes
      .slice(0, idx + 1)
      .map(
        (p) =>
          `<li><strong>${esc(p.title)}:</strong> ${esc(p.description)}</li>`
      )
      .join("");

    renderTfInspector(snap);
  }

  function renderTfInspector(snapshot) {
    const el = $("tf-cell-inspector");
    if (!state.selectedTfCell || !snapshot[state.selectedTfCell]) {
      const classes = state.result ? state.result.table_filling.equivalence_classes : [];
      el.innerHTML = `Click any cell in the triangular table to see its witness.<br><br><strong>Equivalence Classes:</strong> ${classes
        .map((c) => `{${esc(c.join(", "))}}`)
        .join(", ")}`;
      return;
    }
    const [si, sj] = state.selectedTfCell.split("|");
    const cell = snapshot[state.selectedTfCell];
    if (cell.marked) {
      el.innerHTML = `
        <p><strong>Pair:</strong> (${esc(si)}, ${esc(sj)}) — <span class="badge badge-fail">Distinguishable (Pass ${cell.pass})</span></p>
        <p><strong>Witness Symbol:</strong> <code>${esc(cell.symbol)}</code></p>
        <p><strong>Shortest Distinguishing String:</strong> <code>${esc(cell.distinguishing_string)}</code></p>
        <p><strong>Reasoning:</strong> ${esc(cell.reason)}</p>
      `;
    } else {
      el.innerHTML = `
        <p><strong>Pair:</strong> (${esc(si)}, ${esc(sj)}) — <span class="badge badge-pass">Equivalent (~)</span></p>
        <p>Not separated up to this pass. No distinguishing suffix separates <code>${esc(si)}</code> from <code>${esc(sj)}</code>.</p>
      `;
    }
  }

  function renderPartitionStep(idx) {
    const res = state.result;
    if (!res) return;
    const rounds = res.partition_refinement.rounds || [];
    const round = rounds[idx] || rounds[0];
    $("pr-step-label").textContent = round.label;
    $("pr-description").textContent = round.description;

    // Render colored blocks
    $("pr-blocks-container").innerHTML = round.partition
      .map((blk, bIdx) => {
        const pal = DFAGraph.CLASS_PALETTE[bIdx % DFAGraph.CLASS_PALETTE.length];
        const pills = blk
          .map((s) => `<span class="pr-state-pill">${esc(s)}</span>`)
          .join("");
        return `<div class="pr-block" style="background:${pal.fill};border-color:${pal.stroke};color:${pal.text};">
          <div class="pr-block-title">Block B${bIdx}</div>
          <div class="pr-state-pills">${pills}</div>
        </div>`;
      })
      .join("");

    // Signature table
    const alphabet = res.reachable_dfa.alphabet || [];
    const sigCols = alphabet.map((sym) => `<th>δ(q, ${esc(sym)}) → Block</th>`).join("");
    const sigRows = (round.state_signatures || [])
      .map((row) => {
        const transCols = alphabet
          .map((sym) => {
            const target = row.transitions[sym];
            const blockStr = row.signature ? row.signature[sym] : `B${row.block_after}`;
            return `<td>${esc(target)} (${esc(blockStr)})</td>`;
          })
          .join("");
        return `<tr>
          <td><strong>${esc(row.state)}</strong></td>
          <td>${row.is_accepting ? '<span class="badge badge-pass">Accept</span>' : '<span class="badge badge-neutral">Non-Accept</span>'}</td>
          <td>${round.round === 0 ? "Initial" : `B${row.block_before}`}</td>
          ${transCols}
          <td><strong>B${row.block_after}</strong></td>
        </tr>`;
      })
      .join("");

    $("pr-signature-table").innerHTML = `
      <thead>
        <tr>
          <th>State</th>
          <th>Status</th>
          <th>Prev Block</th>
          ${sigCols}
          <th>New Block</th>
        </tr>
      </thead>
      <tbody>${sigRows}</tbody>
    `;

    // Cumulative split log up to current round idx
    const historyItems = [];
    for (let rIdx = 0; rIdx <= idx; rIdx += 1) {
      const r = rounds[rIdx];
      if (r.round === 0) {
        historyItems.push(
          `<div class="split-item"><strong>Π₀ (Initial):</strong> Separates accepting states <code>F</code> from non-accepting states <code>Q \\ F</code>.</div>`
        );
      } else if (r.splits && r.splits.length > 0) {
        r.splits.forEach((sp) => {
          historyItems.push(
            `<div class="split-item"><strong>${esc(r.label)}:</strong> ${esc(sp.reason)}<br>Result: ${sp.resulting_blocks
              .map((b) => `{${esc(b.join(", "))}}`)
              .join(" , ")}</div>`
          );
        });
      } else {
        historyItems.push(
          `<div class="split-item"><strong>${esc(r.label)} (Fixed Point):</strong> Every state in each block shares identical transition signatures across all symbols in Σ.</div>`
        );
      }
    }
    $("pr-split-log").innerHTML = historyItems.join("");
  }

  function renderTransitionTableHtml(dfa, classLabels = null) {
    const syms = dfa.alphabet || [];
    const head = syms.map((s) => `<th>δ(·, ${esc(s)})</th>`).join("");
    const acceptSet = new Set(dfa.accept_states || []);
    const rows = (dfa.states || [])
      .map((s) => {
        const tags = [];
        if (s === dfa.start_state) tags.push("→ Start");
        if (acceptSet.has(s)) tags.push("Accept");
        const label = classLabels && classLabels[s] ? `${s} ${classLabels[s]}` : s;
        const cells = syms
          .map((sym) => `<td>${esc((dfa.transitions[s] && dfa.transitions[s][sym]) || "—")}</td>`)
          .join("");
        return `<tr>
          <td><strong>${esc(label)}</strong></td>
          <td>${tags.length ? tags.map((t) => `<span class="badge badge-neutral">${esc(t)}</span>`).join(" ") : "—"}</td>
          ${cells}
        </tr>`;
      })
      .join("");
    return `<thead><tr><th>State</th><th>Role</th>${head}</tr></thead><tbody>${rows}</tbody>`;
  }

  function renderQuotientTab() {
    const res = state.result;
    if (!res) return;

    const eq = res.verification.equivalence_proof;
    $("proof-banner").textContent = `${eq.reason} (Table-Filling & Partition Refinement agree: ${
      res.verification.algorithms_agree ? "YES" : "NO"
    })`;

    // Mapping table
    const mapRows = (res.quotient.state_mapping || [])
      .map((m) => {
        const statusBadge =
          m.status === "Unreachable (Removed)"
            ? `<span class="badge badge-fail">${esc(m.status)}</span>`
            : m.status === "Merged"
            ? `<span class="badge badge-warn">${esc(m.status)}</span>`
            : `<span class="badge badge-pass">${esc(m.status)}</span>`;
        return `<tr>
          <td><strong>${esc(m.original_state)}</strong>${m.is_start ? " (q₀)" : ""}${m.is_accepting ? " *" : ""}</td>
          <td>${statusBadge}</td>
          <td>${m.minimized_state ? `<strong>${esc(m.minimized_state)}</strong>` : "—"}</td>
          <td>${m.equivalence_class ? esc(m.equivalence_class) : "—"}</td>
        </tr>`;
      })
      .join("");
    $("mapping-table").innerHTML = `
      <thead><tr><th>Original State</th><th>Classification</th><th>Minimized State</th><th>Equivalence Class</th></tr></thead>
      <tbody>${mapRows}</tbody>
    `;

    // Formal 5-tuple
    const md = res.minimized_dfa;
    $("formal-tuple-box").innerHTML = `
      <div><strong>Q′</strong> = { ${md.states.map((s) => `${esc(s)} ${esc(res.quotient.class_labels[s])}`).join(", ")} }</div>
      <div><strong>Σ</strong> = { ${md.alphabet.map(esc).join(", ")} }</div>
      <div><strong>q₀′</strong> = ${esc(md.start_state)}</div>
      <div><strong>F′</strong> = { ${md.accept_states.length ? md.accept_states.map(esc).join(", ") : "∅"} }</div>
    `;

    $("min-transition-table").innerHTML = renderTransitionTableHtml(md, res.quotient.class_labels);
    $("orig-transition-table").innerHTML = renderTransitionTableHtml(res.original_dfa);
  }

  function renderSampleStringChips() {
    const container = $("sample-string-chips");
    const samples =
      state.currentPreset && state.currentPreset.sample_strings
        ? state.currentPreset.sample_strings
        : ["ε", "0", "1", "01", "0101"];
    container.innerHTML = samples
      .map(
        (s) =>
          `<button type="button" class="sample-chip" data-sample="${esc(s)}">${esc(s)}</button>`
      )
      .join("");
  }

  async function runStringTrace() {
    if (!state.result) return;
    const raw = $("trace-input").value;
    try {
      const trace = await DFA_API.traceString(state.dfa, $("chk-autocomplete").checked, raw);
      state.traceResult = trace;
      strStepper.setSteps(trace.steps.length, trace.steps.length - 1);
    } catch (err) {
      $("trace-verdict-banner").className = "verdict-banner reject";
      $("trace-verdict-banner").textContent = err.message || "Invalid input string";
    }
  }

  function renderStringTraceStep(idx) {
    const trace = state.traceResult;
    const res = state.result;
    if (!trace || !res) return;

    const steps = trace.steps || [];
    const step = steps[idx] || steps[0];
    $("str-step-label").textContent = `Step ${idx} / ${steps.length - 1}`;

    const banner = $("trace-verdict-banner");
    banner.className = `verdict-banner ${trace.orig_accepted ? "accept" : "reject"}`;
    banner.textContent = `Input "${trace.input}" — Original DFA: ${
      trace.orig_accepted ? "ACCEPTED" : "REJECTED"
    } (${trace.orig_final_state}) | Minimized DFA: ${
      trace.min_accepted ? "ACCEPTED" : "REJECTED"
    } (${trace.min_final_state}) | Verdicts Match: ${trace.verdicts_match ? "YES" : "NO"}`;

    traceOrigCanvas.render(res.original_dfa, {
      activeStates: [step.orig_state],
      activeEdge: step.symbol
        ? { from: step.orig_prev, to: step.orig_state, symbol: step.symbol }
        : null,
      unreachableStates: res.reachability.unreachable_states,
      stateColorIndex: buildClassColorMap(),
    });

    traceMinCanvas.render(res.minimized_dfa, {
      activeStates: [step.min_state],
      activeEdge: step.symbol
        ? { from: step.min_prev, to: step.min_state, symbol: step.symbol }
        : null,
      stateColorIndex: buildMinimizedColorMap(),
      subLabels: res.quotient.class_labels,
    });

    const rows = steps
      .map((st, i) => {
        const highlight = i === idx ? 'style="background:#eef2ff;font-weight:700;"' : "";
        return `<tr ${highlight}>
          <td>${st.step}</td>
          <td><code>${esc(st.symbol || "Start")}</code></td>
          <td><code>${esc(st.remaining || "ε")}</code></td>
          <td>${esc(st.orig_state)}</td>
          <td>${esc(st.min_state)}</td>
          <td>${st.class_consistent ? '<span class="badge badge-pass">Consistent</span>' : '<span class="badge badge-fail">Mismatch</span>'}</td>
        </tr>`;
      })
      .join("");
    $("trace-steps-table").innerHTML = `
      <thead><tr><th>Step</th><th>Symbol</th><th>Remaining</th><th>Original M</th><th>Minimized M′</th><th>Class Sync</th></tr></thead>
      <tbody>${rows}</tbody>
    `;
  }

  async function runValidationSuiteUI() {
    $("suite-summary").textContent = "Running automated validation test suite...";
    try {
      const suite = await DFA_API.runValidationSuite();
      $("suite-summary").innerHTML = suite.all_passed
        ? `<span class="badge badge-pass">ALL ${suite.passed}/${suite.total} TEST CASES PASSED</span>`
        : `<span class="badge badge-fail">${suite.passed}/${suite.total} PASSED (${suite.failed} FAILED)</span>`;

      const rows = suite.cases
        .map((c) => {
          const badge = c.passed
            ? `<span class="badge badge-pass">PASS</span>`
            : `<span class="badge badge-fail">FAIL</span>`;
          const unreachExp = c.expected_unreachable.length ? c.expected_unreachable.join(", ") : "∅";
          const unreachAct = c.actual_unreachable && c.actual_unreachable.length ? c.actual_unreachable.join(", ") : "∅";
          return `<tr>
            <td style="text-align:left;"><strong>${esc(c.name)}</strong><br><span class="muted">${esc(c.category)}</span></td>
            <td>${c.original_states ?? "—"}</td>
            <td>${esc(unreachExp)} / ${esc(unreachAct)}</td>
            <td>${c.expected_states} / ${c.actual_states ?? "—"}</td>
            <td>${c.equivalence_proven ? `<span class="badge badge-pass">Proven (${c.checked_product_states})</span>` : "No"}</td>
            <td>${c.string_checks_passed}/${c.string_checks_total}</td>
            <td>${badge}</td>
          </tr>`;
        })
        .join("");

      $("suite-table").innerHTML = `
        <thead>
          <tr>
            <th>Test Case</th>
            <th>|Q|</th>
            <th>Unreachable (Exp / Act)</th>
            <th>|Q′| (Exp / Act)</th>
            <th>L(M)=L(M′) Proof</th>
            <th>Strings</th>
            <th>Status</th>
          </tr>
        </thead>
        <tbody>${rows}</tbody>
      `;
    } catch (err) {
      $("suite-summary").textContent = `Suite failed: ${err.message}`;
    }
  }

  function loadPreset(presetId) {
    const found = state.presets.find((p) => p.id === presetId) || state.presets[0];
    if (!found) return;
    state.currentPreset = found;
    state.dfa = JSON.parse(JSON.stringify(found.dfa));
    $("preset-desc").textContent = found.description;
    $("chk-autocomplete").checked = Boolean(found.auto_complete);
    if (found.sample_strings && found.sample_strings.length) {
      const nonEps = found.sample_strings.find((s) => s !== "ε");
      $("trace-input").value = nonEps || found.sample_strings[0];
    }
    renderBuilder();
    runMinimization();
  }

  function bindEvents() {
    // Mode tabs (Table / DSL / JSON)
    document.querySelectorAll(".mode-tab").forEach((btn) => {
      btn.addEventListener("click", () => {
        const mode = btn.dataset.mode;
        document.querySelectorAll(".mode-tab").forEach((b) => b.classList.remove("active"));
        document.querySelectorAll(".editor-pane").forEach((p) => p.classList.remove("active"));
        btn.classList.add("active");
        $(`editor-${mode}-pane`).classList.add("active");
      });
    });

    // Stage tabs
    document.querySelectorAll(".stage-tab").forEach((btn) => {
      btn.addEventListener("click", () => {
        const tab = btn.dataset.tab;
        document.querySelectorAll(".stage-tab").forEach((b) => b.classList.remove("active"));
        document.querySelectorAll(".tab-panel").forEach((p) => p.classList.remove("active"));
        btn.classList.add("active");
        $(`tab-${tab}`).classList.add("active");

        const pipeMap = {
          diagrams: "reachability",
          "table-filling": "algorithms",
          partition: "algorithms",
          quotient: "quotient",
          validation: "validation",
        };
        document.querySelectorAll(".pipe-pill").forEach((p) => {
          p.classList.toggle("active", p.dataset.pipe === pipeMap[tab]);
        });
      });
    });

    // Preset loading
    $("btn-load-preset").addEventListener("click", () => loadPreset($("preset-select").value));
    $("preset-select").addEventListener("change", () => loadPreset($("preset-select").value));

    // Add state / symbol
    $("btn-add-state").addEventListener("click", () => {
      const val = $("input-new-state").value.trim();
      if (!val || state.dfa.states.includes(val)) return;
      state.dfa.states.push(val);
      state.dfa.transitions[val] = {};
      $("input-new-state").value = "";
      renderBuilder();
    });

    $("btn-add-symbol").addEventListener("click", () => {
      const val = $("input-new-symbol").value.trim();
      if (!val || state.dfa.alphabet.includes(val)) return;
      state.dfa.alphabet.push(val);
      $("input-new-symbol").value = "";
      renderBuilder();
    });

    // Delete chips delegation
    $("states-chips").addEventListener("click", (e) => {
      const target = e.target.closest("[data-del-state]");
      if (!target || state.dfa.states.length <= 1) return;
      const rem = target.dataset.delState;
      state.dfa.states = state.dfa.states.filter((s) => s !== rem);
      state.dfa.accept_states = state.dfa.accept_states.filter((s) => s !== rem);
      delete state.dfa.transitions[rem];
      for (const s of state.dfa.states) {
        for (const sym of state.dfa.alphabet) {
          if (state.dfa.transitions[s] && state.dfa.transitions[s][sym] === rem) {
            delete state.dfa.transitions[s][sym];
          }
        }
      }
      if (state.dfa.start_state === rem) state.dfa.start_state = state.dfa.states[0];
      renderBuilder();
    });

    $("alphabet-chips").addEventListener("click", (e) => {
      const target = e.target.closest("[data-del-sym]");
      if (!target || state.dfa.alphabet.length <= 1) return;
      const rem = target.dataset.delSym;
      state.dfa.alphabet = state.dfa.alphabet.filter((sym) => sym !== rem);
      for (const s of state.dfa.states) {
        if (state.dfa.transitions[s]) delete state.dfa.transitions[s][rem];
      }
      renderBuilder();
    });

    // Builder table changes
    $("builder-table").addEventListener("change", (e) => {
      const el = e.target;
      if (el.name === "start-state") {
        state.dfa.start_state = el.value;
      } else if (el.dataset.accept) {
        const s = el.dataset.accept;
        if (el.checked && !state.dfa.accept_states.includes(s)) {
          state.dfa.accept_states.push(s);
        } else if (!el.checked) {
          state.dfa.accept_states = state.dfa.accept_states.filter((x) => x !== s);
        }
      } else if (el.dataset.src && el.dataset.sym) {
        const { src, sym } = el.dataset;
        if (!state.dfa.transitions[src]) state.dfa.transitions[src] = {};
        if (el.value) {
          state.dfa.transitions[src][sym] = el.value;
          el.classList.remove("missing-cell");
        } else {
          delete state.dfa.transitions[src][sym];
          el.classList.add("missing-cell");
        }
      }
      syncTextEditorsFromState();
    });

    // DSL & JSON apply
    $("btn-apply-dsl").addEventListener("click", async () => {
      hideErrorBanner();
      try {
        const res = await DFA_API.parseDsl($("dsl-textarea").value);
        state.dfa = res.dfa;
        renderBuilder();
        await runMinimization();
      } catch (err) {
        showErrorBanner(err);
      }
    });

    $("btn-apply-json").addEventListener("click", async () => {
      hideErrorBanner();
      try {
        const parsed = JSON.parse($("json-textarea").value);
        state.dfa = parsed;
        renderBuilder();
        await runMinimization();
      } catch (err) {
        showErrorBanner(err);
      }
    });

    $("btn-copy-json").addEventListener("click", () => {
      navigator.clipboard && navigator.clipboard.writeText($("json-textarea").value);
    });

    $("btn-minimize").addEventListener("click", runMinimization);

    $("btn-clear-dfa").addEventListener("click", () => {
      state.currentPreset = null;
      $("preset-desc").textContent = "Custom 2-state starting template.";
      state.dfa = {
        states: ["q0", "q1"],
        alphabet: ["0", "1"],
        start_state: "q0",
        accept_states: ["q1"],
        transitions: {
          q0: { 0: "q1", 1: "q0" },
          q1: { 0: "q1", 1: "q0" },
        },
      };
      renderBuilder();
      runMinimization();
    });

    // Stepper bindings
    $("bfs-play").dataset.playText = "▶ Play BFS";
    $("bfs-reset").addEventListener("click", () => bfsStepper.reset());
    $("bfs-prev").addEventListener("click", () => bfsStepper.prev());
    $("bfs-play").addEventListener("click", () => bfsStepper.togglePlay());
    $("bfs-next").addEventListener("click", () => bfsStepper.next());
    $("bfs-end").addEventListener("click", () => bfsStepper.end());
    $("chk-color-classes").addEventListener("change", () => renderBfsStep(bfsStepper.index));

    $("tf-play").dataset.playText = "▶ Animate Passes";
    $("tf-reset").addEventListener("click", () => tfStepper.reset());
    $("tf-prev").addEventListener("click", () => tfStepper.prev());
    $("tf-play").addEventListener("click", () => tfStepper.togglePlay());
    $("tf-next").addEventListener("click", () => tfStepper.next());
    $("tf-end").addEventListener("click", () => tfStepper.end());

    $("tf-matrix-container").addEventListener("click", (e) => {
      const cell = e.target.closest("[data-tf-key]");
      if (!cell) return;
      state.selectedTfCell = cell.dataset.tfKey;
      renderTableFillingStep(tfStepper.index);
    });

    $("pr-play").dataset.playText = "▶ Animate Πₖ";
    $("pr-reset").addEventListener("click", () => prStepper.reset());
    $("pr-prev").addEventListener("click", () => prStepper.prev());
    $("pr-play").addEventListener("click", () => prStepper.togglePlay());
    $("pr-next").addEventListener("click", () => prStepper.next());
    $("pr-end").addEventListener("click", () => prStepper.end());

    // Graph tools
    $("btn-reset-orig-layout").addEventListener("click", () => origCanvas.resetLayout());
    $("btn-reset-min-layout").addEventListener("click", () => minCanvas.resetLayout());
    $("btn-export-orig-svg").addEventListener("click", () =>
      DFAGraph.exportSvg($("svg-original"), "original_dfa.svg")
    );
    $("btn-export-min-svg").addEventListener("click", () =>
      DFAGraph.exportSvg($("svg-minimized"), "minimized_dfa.svg")
    );

    // String Trace & Validation Suite
    $("btn-trace-run").addEventListener("click", runStringTrace);
    $("trace-input").addEventListener("keydown", (e) => {
      if (e.key === "Enter") runStringTrace();
    });
    $("sample-string-chips").addEventListener("click", (e) => {
      const btn = e.target.closest("[data-sample]");
      if (!btn) return;
      $("trace-input").value = btn.dataset.sample;
      runStringTrace();
    });

    $("str-play").dataset.playText = "▶ Play";
    $("str-reset").addEventListener("click", () => strStepper.reset());
    $("str-prev").addEventListener("click", () => strStepper.prev());
    $("str-play").addEventListener("click", () => strStepper.togglePlay());
    $("str-next").addEventListener("click", () => strStepper.next());
    $("str-end").addEventListener("click", () => strStepper.end());

    $("btn-run-suite").addEventListener("click", runValidationSuiteUI);
  }

  async function init() {
    bindEvents();
    try {
      const data = await DFA_API.getPresets();
      state.presets = data.presets || [];
      $("preset-select").innerHTML = state.presets
        .map((p) => `<option value="${esc(p.id)}">${esc(p.name)}</option>`)
        .join("");
      if (state.presets.length > 0) {
        loadPreset(state.presets[0].id);
      }
      await runValidationSuiteUI();
    } catch (err) {
      showErrorBanner(err);
    }
  }

  document.addEventListener("DOMContentLoaded", init);
})();
