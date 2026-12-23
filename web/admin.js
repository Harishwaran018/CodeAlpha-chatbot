const results = document.querySelector("#results"),
  note = document.querySelector("p");
function add(parent, tag, text = "") {
  const el = document.createElement(tag);
  el.textContent = text;
  parent.append(el);
  return el;
}
document.querySelector("form").onsubmit = async (e) => {
  e.preventDefault();
  results.replaceChildren();
  note.textContent = "Loading…";
  try {
    const r = await fetch("/api/analytics", {
      headers: {
        Authorization: "Bearer " + document.querySelector("input").value,
      },
    });
    if (!r.ok) throw Error();
    const data = await r.json();
    note.textContent =
      "All sessions · UTC · Latency measures server processing before the database write. Confidence is mean retrieval similarity.";
    const grid = add(results, "div");
    grid.className = "metrics";
    for (let [k, v] of Object.entries(data.totals)) {
      const cell = add(
        grid,
        "div",
        k === "latency" ? "Mean latency" : k[0].toUpperCase() + k.slice(1),
      );
      add(
        cell,
        "b",
        v == null
          ? "—"
          : k === "latency"
            ? v.toFixed(2) + " ms"
            : k === "confidence"
              ? (100 * v).toFixed(1) + "%"
              : v,
      );
    }
    for (const [k, title] of [
      ["topics", "Frequent topics"],
      ["daily", "Daily queries · last 30 active days"],
      ["recent", "Recent interactions · 1 helpful / 0 unhelpful"],
    ]) {
      add(results, "h3", title);
      if (!data[k].length) {
        add(results, "p", "No records yet.");
        continue;
      }
      const wrap = add(results, "div");
      wrap.className = "scroll";
      const table = add(wrap, "table"),
        head = add(table, "tr");
      Object.keys(data[k][0]).forEach((x) => add(head, "th", x));
      for (const row of data[k]) {
        const tr = add(table, "tr");
        Object.values(row).forEach((x) => add(tr, "td", x ?? "—"));
      }
    }
  } catch {
    note.textContent =
      "Unable to load analytics. Check your token and connection.";
  }
};
