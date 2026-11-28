/**
 * Thin API client communicating with the Python DFA Minimization backend.
 */
const DFA_API = (() => {
  async function requestJson(url, options = {}) {
    const res = await fetch(url, {
      headers: { "Content-Type": "application/json" },
      ...options,
    });
    const data = await res.json();
    if (!res.ok) {
      const err = new Error(data.error || "Request failed");
      err.payload = data;
      throw err;
    }
    return data;
  }

  return {
    getPresets: () => requestJson("/api/presets"),
    parseDsl: (text) =>
      requestJson("/api/parse-dsl", {
        method: "POST",
        body: JSON.stringify({ text }),
      }),
    minimize: (dfa, autoComplete) =>
      requestJson("/api/minimize", {
        method: "POST",
        body: JSON.stringify({ dfa, auto_complete: Boolean(autoComplete) }),
      }),
    traceString: (dfa, autoComplete, inputString) =>
      requestJson("/api/trace", {
        method: "POST",
        body: JSON.stringify({
          dfa,
          auto_complete: Boolean(autoComplete),
          input_string: inputString,
        }),
      }),
    runValidationSuite: () => requestJson("/api/validate-suite"),
  };
})();
