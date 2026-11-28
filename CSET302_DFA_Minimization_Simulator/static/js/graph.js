/**
 * Interactive SVG Automata Renderer with BFS layered layout, draggable nodes,
 * curved bidirectional edges, self-loops, equivalence class coloring, and SVG export.
 */
const DFAGraph = (() => {
  const SVG_NS = "http://www.w3.org/2000/svg";
  const NODE_RADIUS = 23;

  const CLASS_PALETTE = [
    { fill: "#e0e7ff", stroke: "#4338ca", text: "#1e1b4b" },
    { fill: "#d1fae5", stroke: "#059669", text: "#064e3b" },
    { fill: "#fef3c7", stroke: "#d97706", text: "#78350f" },
    { fill: "#fce7f3", stroke: "#db2777", text: "#831843" },
    { fill: "#cffafe", stroke: "#0891b2", text: "#164e63" },
    { fill: "#ede9fe", stroke: "#7c3aed", text: "#4c1d95" },
    { fill: "#ffedd5", stroke: "#ea580c", text: "#7c2d12" },
    { fill: "#dcfce7", stroke: "#16a34a", text: "#14532d" },
  ];

  function createSvgEl(tag, attrs = {}) {
    const el = document.createElementNS(SVG_NS, tag);
    for (const [k, v] of Object.entries(attrs)) {
      el.setAttribute(k, String(v));
    }
    return el;
  }

  function computeLayeredPositions(dfa, width, height) {
    const states = dfa.states || [];
    const n = states.length;
    const positions = {};
    if (n === 0) return positions;

    const layers = new Map();
    const queue = [];
    if (dfa.start_state && states.includes(dfa.start_state)) {
      layers.set(dfa.start_state, 0);
      queue.push(dfa.start_state);
    }
    while (queue.length > 0) {
      const curr = queue.shift();
      const dist = layers.get(curr);
      const row = (dfa.transitions && dfa.transitions[curr]) || {};
      for (const sym of dfa.alphabet || []) {
        const nxt = row[sym];
        if (nxt && states.includes(nxt) && !layers.has(nxt)) {
          layers.set(nxt, dist + 1);
          queue.push(nxt);
        }
      }
    }

    const maxReachLayer = layers.size ? Math.max(...layers.values()) : 0;
    const unreachableCol = maxReachLayer + 1;
    const buckets = new Map();

    for (const s of states) {
      const col = layers.has(s) ? layers.get(s) : unreachableCol;
      if (!buckets.has(col)) buckets.set(col, []);
      buckets.get(col).push(s);
    }

    const colKeys = Array.from(buckets.keys()).sort((a, b) => a - b);
    const leftPad = 88;
    const rightPad = 60;
    const usableW = Math.max(120, width - leftPad - rightPad);

    colKeys.forEach((col, colIdx) => {
      const nodes = buckets.get(col);
      const x =
        colKeys.length === 1
          ? width / 2
          : leftPad + (colIdx / (colKeys.length - 1)) * usableW;
      const topPad = 74;
      const botPad = 56;
      const usableH = Math.max(80, height - topPad - botPad);

      nodes.forEach((state, idx) => {
        let y;
        if (nodes.length === 1) {
          // Subtle vertical stagger across single-node columns keeps skip edges readable.
          const offset = colKeys.length > 2 ? (colIdx % 2 === 0 ? -16 : 16) : 0;
          y = height / 2 + offset;
        } else {
          y = topPad + (idx / (nodes.length - 1)) * usableH;
        }
        positions[state] = { x, y };
      });
    });

    return positions;
  }

  function hasIntermediateColinearNode(p1, p2, allPositions, excludeA, excludeB) {
    const dx = p2.x - p1.x;
    const dy = p2.y - p1.y;
    const lenSq = dx * dx + dy * dy;
    if (lenSq < 1) return false;
    for (const [name, p] of Object.entries(allPositions)) {
      if (name === excludeA || name === excludeB) continue;
      const t = ((p.x - p1.x) * dx + (p.y - p1.y) * dy) / lenSq;
      if (t <= 0.08 || t >= 0.92) continue;
      const projX = p1.x + t * dx;
      const projY = p1.y + t * dy;
      const dist = Math.hypot(p.x - projX, p.y - projY);
      if (dist < NODE_RADIUS + 14) return true;
    }
    return false;
  }

  class GraphCanvas {
    constructor(svgEl) {
      this.svg = svgEl;
      this.positions = {};
      this.dfa = null;
      this.options = {};
      this.dragging = null;
      this.bindDragEvents();
    }

    bindDragEvents() {
      const toSvgCoords = (evt) => {
        const pt = this.svg.createSVGPoint();
        pt.x = evt.clientX;
        pt.y = evt.clientY;
        const ctm = this.svg.getScreenCTM();
        return ctm ? pt.matrixTransform(ctm.inverse()) : { x: evt.clientX, y: evt.clientY };
      };

      this.svg.addEventListener("pointermove", (evt) => {
        if (!this.dragging || !this.dfa) return;
        const vb = this.svg.viewBox.baseVal;
        const pt = toSvgCoords(evt);
        const pad = NODE_RADIUS + 10;
        this.positions[this.dragging] = {
          x: Math.min(Math.max(pt.x, pad), vb.width - pad),
          y: Math.min(Math.max(pt.y, pad), vb.height - pad),
        };
        this.redraw();
      });

      const stopDrag = () => {
        this.dragging = null;
      };
      this.svg.addEventListener("pointerup", stopDrag);
      this.svg.addEventListener("pointerleave", stopDrag);
    }

    render(dfa, options = {}, resetLayout = false) {
      this.dfa = dfa;
      this.options = options;
      const vb = this.svg.viewBox.baseVal;
      const width = vb && vb.width ? vb.width : 600;
      const height = vb && vb.height ? vb.height : 320;

      const states = dfa ? dfa.states || [] : [];
      const sameKeys =
        !resetLayout &&
        states.length === Object.keys(this.positions).length &&
        states.every((s) => Boolean(this.positions[s]));

      if (!sameKeys) {
        this.positions = computeLayeredPositions(dfa || { states: [] }, width, height);
      }
      this.redraw();
    }

    resetLayout() {
      if (!this.dfa) return;
      const vb = this.svg.viewBox.baseVal;
      this.positions = computeLayeredPositions(
        this.dfa,
        vb && vb.width ? vb.width : 600,
        vb && vb.height ? vb.height : 320
      );
      this.redraw();
    }

    redraw() {
      const svg = this.svg;
      while (svg.firstChild) svg.removeChild(svg.firstChild);
      if (!this.dfa || !this.dfa.states || this.dfa.states.length === 0) return;

      const dfa = this.dfa;
      const opts = this.options || {};
      const activeStates = new Set(opts.activeStates || []);
      const visitedStates = opts.visitedStates ? new Set(opts.visitedStates) : null;
      const unreachableStates = new Set(opts.unreachableStates || []);
      const stateColorIndex = opts.stateColorIndex || {};
      const subLabels = opts.subLabels || {};
      const activeEdge = opts.activeEdge || null;

      // Arrowhead marker definitions
      const defs = createSvgEl("defs");
      const addMarker = (id, color) => {
        const marker = createSvgEl("marker", {
          id,
          viewBox: "0 0 10 10",
          refX: "8.5",
          refY: "5",
          markerWidth: "7",
          markerHeight: "7",
          orient: "auto-start-reverse",
        });
        marker.appendChild(createSvgEl("path", { d: "M 0 1.5 L 9 5 L 0 8.5 z", fill: color }));
        defs.appendChild(marker);
      };
      const uid = svg.id || "g";
      addMarker(`${uid}-arrow`, "#475569");
      addMarker(`${uid}-arrow-active`, "#4338ca");
      addMarker(`${uid}-arrow-dim`, "#cbd5e1");
      svg.appendChild(defs);

      // Aggregate parallel edges (u, v) -> [symbols]
      const edgeMap = new Map();
      for (const src of dfa.states) {
        const row = (dfa.transitions && dfa.transitions[src]) || {};
        for (const sym of dfa.alphabet || []) {
          const dst = row[sym];
          if (!dst || !this.positions[dst]) continue;
          const key = `${src}=>${dst}`;
          if (!edgeMap.has(key)) edgeMap.set(key, { src, dst, symbols: [] });
          edgeMap.get(key).symbols.push(sym);
        }
      }

      const edgesLayer = createSvgEl("g");
      const nodesLayer = createSvgEl("g");
      svg.appendChild(edgesLayer);
      svg.appendChild(nodesLayer);

      // Start arrow
      if (dfa.start_state && this.positions[dfa.start_state]) {
        const p = this.positions[dfa.start_state];
        const sx = Math.max(12, p.x - NODE_RADIUS - 36);
        const ex = p.x - NODE_RADIUS - 3;
        edgesLayer.appendChild(
          createSvgEl("line", {
            x1: sx,
            y1: p.y,
            x2: ex,
            y2: p.y,
            stroke: "#0f172a",
            "stroke-width": "2.2",
            "marker-end": `url(#${uid}-arrow)`,
          })
        );
        const startTxt = createSvgEl("text", {
          x: (sx + ex) / 2,
          y: p.y - 8,
          "text-anchor": "middle",
          "font-size": "11",
          "font-weight": "700",
          fill: "#0f172a",
        });
        startTxt.textContent = "Start";
        edgesLayer.appendChild(startTxt);
      }

      // Draw transitions
      for (const edge of edgeMap.values()) {
        const { src, dst, symbols } = edge;
        const p1 = this.positions[src];
        const p2 = this.positions[dst];
        const isEdgeActive =
          activeEdge &&
          activeEdge.from === src &&
          activeEdge.to === dst &&
          (!activeEdge.symbol || symbols.includes(activeEdge.symbol));
        const isSrcUnreachable = unreachableStates.has(src);
        const strokeColor = isEdgeActive
          ? "#4338ca"
          : isSrcUnreachable
          ? "#cbd5e1"
          : "#475569";
        const markerId = isEdgeActive
          ? `${uid}-arrow-active`
          : isSrcUnreachable
          ? `${uid}-arrow-dim`
          : `${uid}-arrow`;
        const strokeWidth = isEdgeActive ? "2.8" : "1.7";
        const label = symbols.join(", ");

        if (src === dst) {
          // Self-loop above node (flip downward only if node is near top edge)
          const flipDown = p1.y < 60;
          const dir = flipDown ? 1 : -1;
          const startAng = flipDown ? 0.9 : -0.9;
          const endAng = flipDown ? 2.24 : -2.24;
          const sx = p1.x + NODE_RADIUS * Math.cos(startAng);
          const sy = p1.y + NODE_RADIUS * Math.sin(startAng);
          const ex = p1.x + (NODE_RADIUS + 2) * Math.cos(endAng);
          const ey = p1.y + (NODE_RADIUS + 2) * Math.sin(endAng);
          const cx1 = p1.x + 26;
          const cy1 = p1.y + dir * (NODE_RADIUS + 38);
          const cx2 = p1.x - 26;
          const cy2 = p1.y + dir * (NODE_RADIUS + 38);
          const pathD = `M ${sx} ${sy} C ${cx1} ${cy1}, ${cx2} ${cy2}, ${ex} ${ey}`;
          edgesLayer.appendChild(
            createSvgEl("path", {
              d: pathD,
              fill: "none",
              stroke: strokeColor,
              "stroke-width": strokeWidth,
              "stroke-dasharray": isSrcUnreachable ? "4 3" : "none",
              "marker-end": `url(#${markerId})`,
            })
          );
          this.drawEdgeLabel(edgesLayer, p1.x, p1.y + dir * (NODE_RADIUS + 34), label, isEdgeActive);
          continue;
        }

        const hasReverse = edgeMap.has(`${dst}=>${src}`);
        const blocked = hasIntermediateColinearNode(p1, p2, this.positions, src, dst);
        const dx = p2.x - p1.x;
        const dy = p2.y - p1.y;
        const dist = Math.hypot(dx, dy) || 1;
        const ux = dx / dist;
        const uy = dy / dist;
        // Normal vector (right-hand perpendicular so bidirectional arcs separate cleanly)
        const nx = -uy;
        const ny = ux;
        const curveOffset = hasReverse ? 28 : blocked ? -44 : 0;

        const mx = (p1.x + p2.x) / 2 + nx * curveOffset;
        const my = (p1.y + p2.y) / 2 + ny * curveOffset;

        // Tangent directions from endpoints toward control point
        const tx1 = mx - p1.x;
        const ty1 = my - p1.y;
        const td1 = Math.hypot(tx1, ty1) || 1;
        const sx = p1.x + (tx1 / td1) * NODE_RADIUS;
        const sy = p1.y + (ty1 / td1) * NODE_RADIUS;

        const tx2 = p2.x - mx;
        const ty2 = p2.y - my;
        const td2 = Math.hypot(tx2, ty2) || 1;
        const ex = p2.x - (tx2 / td2) * (NODE_RADIUS + 3);
        const ey = p2.y - (ty2 / td2) * (NODE_RADIUS + 3);

        const pathD =
          curveOffset === 0
            ? `M ${sx} ${sy} L ${ex} ${ey}`
            : `M ${sx} ${sy} Q ${mx} ${my} ${ex} ${ey}`;

        edgesLayer.appendChild(
          createSvgEl("path", {
            d: pathD,
            fill: "none",
            stroke: strokeColor,
            "stroke-width": strokeWidth,
            "stroke-dasharray": isSrcUnreachable ? "4 3" : "none",
            "marker-end": `url(#${markerId})`,
          })
        );

        // Quadratic Bezier midpoint at t=0.5 is 0.25*P0 + 0.5*C + 0.25*P1
        const lx = curveOffset === 0 ? (sx + ex) / 2 : 0.25 * sx + 0.5 * mx + 0.25 * ex;
        const ly = curveOffset === 0 ? (sy + ey) / 2 - 9 : 0.25 * sy + 0.5 * my + 0.25 * ey;
        this.drawEdgeLabel(edgesLayer, lx, ly, label, isEdgeActive);
      }

      // Draw state nodes
      const acceptSet = new Set(dfa.accept_states || []);
      for (const state of dfa.states) {
        const pos = this.positions[state];
        const isAccept = acceptSet.has(state);
        const isActive = activeStates.has(state);
        const isUnreachable = unreachableStates.has(state);
        const isVisited = visitedStates ? visitedStates.has(state) : true;

        let fill = "#ffffff";
        let stroke = "#334155";
        let textColor = "#0f172a";

        if (isUnreachable) {
          fill = "#fef2f2";
          stroke = "#ef4444";
          textColor = "#991b1b";
        } else if (stateColorIndex[state] !== undefined) {
          const pal = CLASS_PALETTE[stateColorIndex[state] % CLASS_PALETTE.length];
          fill = pal.fill;
          stroke = pal.stroke;
          textColor = pal.text;
        } else if (visitedStates && !isVisited) {
          fill = "#f8fafc";
          stroke = "#94a3b8";
          textColor = "#64748b";
        }

        if (isActive) {
          stroke = "#4338ca";
        }

        const g = createSvgEl("g", {
          style: "cursor: grab;",
          "data-state": state,
        });

        g.addEventListener("pointerdown", (evt) => {
          evt.preventDefault();
          this.dragging = state;
        });

        if (isActive) {
          g.appendChild(
            createSvgEl("circle", {
              cx: pos.x,
              cy: pos.y,
              r: NODE_RADIUS + 5,
              fill: "none",
              stroke: "#4338ca",
              "stroke-width": "2.5",
              "stroke-opacity": "0.45",
            })
          );
        }

        g.appendChild(
          createSvgEl("circle", {
            cx: pos.x,
            cy: pos.y,
            r: NODE_RADIUS,
            fill,
            stroke,
            "stroke-width": isActive ? "3" : "2",
            "stroke-dasharray": isUnreachable ? "4 3" : "none",
          })
        );

        if (isAccept) {
          g.appendChild(
            createSvgEl("circle", {
              cx: pos.x,
              cy: pos.y,
              r: NODE_RADIUS - 4.5,
              fill: "none",
              stroke,
              "stroke-width": "1.6",
            })
          );
        }

        const labelEl = createSvgEl("text", {
          x: pos.x,
          y: pos.y + 4.5,
          "text-anchor": "middle",
          "font-size": state.length > 4 ? "11" : "13",
          "font-weight": "700",
          fill: textColor,
        });
        labelEl.textContent = state;
        g.appendChild(labelEl);

        if (subLabels[state]) {
          const sub = subLabels[state];
          const w = Math.max(36, sub.length * 6.5 + 10);
          g.appendChild(
            createSvgEl("rect", {
              x: pos.x - w / 2,
              y: pos.y + NODE_RADIUS + 4,
              width: w,
              height: 16,
              rx: "4",
              fill: "#f8fafc",
              stroke: "#cbd5e1",
              "stroke-width": "1",
            })
          );
          const subTxt = createSvgEl("text", {
            x: pos.x,
            y: pos.y + NODE_RADIUS + 15,
            "text-anchor": "middle",
            "font-size": "10",
            "font-weight": "600",
            fill: "#334155",
          });
          subTxt.textContent = sub;
          g.appendChild(subTxt);
        }

        nodesLayer.appendChild(g);
      }
    }

    drawEdgeLabel(layer, x, y, text, isActive) {
      const w = Math.max(20, text.length * 7 + 10);
      layer.appendChild(
        createSvgEl("rect", {
          x: x - w / 2,
          y: y - 9,
          width: w,
          height: 16,
          rx: "4",
          fill: isActive ? "#eef2ff" : "rgba(255, 255, 255, 0.92)",
          stroke: isActive ? "#4338ca" : "#cbd5e1",
          "stroke-width": "1",
        })
      );
      const t = createSvgEl("text", {
        x,
        y: y + 2.5,
        "text-anchor": "middle",
        "font-size": "11",
        "font-weight": "700",
        fill: isActive ? "#3730a3" : "#1e293b",
      });
      t.textContent = text;
      layer.appendChild(t);
    }
  }

  function exportSvg(svgEl, filename) {
    const serializer = new XMLSerializer();
    const source = serializer.serializeToString(svgEl);
    const blob = new Blob([source], { type: "image/svg+xml;charset=utf-8" });
    const url = URL.createObjectURL(blob);
    const a = document.createElement("a");
    a.href = url;
    a.download = filename;
    document.body.appendChild(a);
    a.click();
    a.remove();
    URL.revokeObjectURL(url);
  }

  return { GraphCanvas, CLASS_PALETTE, exportSvg };
})();
