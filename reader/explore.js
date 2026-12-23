(() => {
  "use strict";
  const get = id => document.getElementById(id);
  const data = JSON.parse(get("data").textContent);
  const {scale, counts} = data;
  const ids = Array.from({length: 8}, (_, i) => i);
  const base = get("b"), pesto = get("p"), budget = get("k");
  const tasks = document.querySelectorAll('input[name="task"]');
  let task, loss, curves, scores;

  // Integers share a denominator across full and reduced pools. Keep the
  // signed difference exact until the last step, then round halves away from zero.
  function decimal(n, d, places) {
    const scaled = Math.abs(n) * 10 ** places;
    const q = Math.floor(scaled / d) + (2 * (scaled % d) >= d ? 1 : 0);
    const s = String(q).padStart(places + 1, "0");
    return (n < 0 ? "−" : "") + s.slice(0, -places) + "." + s.slice(-places);
  }
  const raw = v => loss ? decimal(v, scale, 6) : decimal(v * 100, scale, 3) + "%";
  const gap = (b, p) => loss ? b - p : p - b;
  const diff = (g, d = scale) => (g > 0 ? "+" : "") + decimal(g * (loss ? 1 : 100), d, loss ? 6 : 3);
  const unit = () => loss ? "loss" : "pp";
  const printed = n => loss ? decimal(n, 10000, 4) : decimal(n, 100, 1) + "%";
  const esc = text => text.replaceAll("&", "&amp;").replaceAll("<", "&lt;").replaceAll(">", "&gt;");

  function setTask(name, b, p) {
    task = name === "GRPO" ? name : "nanoGPT";
    loss = task === "nanoGPT";
    ({curves, scores} = data[task]);
    tasks.forEach(r => r.checked = r.value === task);
    for (const [select, side, choice] of [[base, "Base", b], [pesto, "PESTO", p]]) {
      select.replaceChildren(new Option("None · keep all 8", side));
      scores[side].forEach(([name, value], i) => {
        const id = side[0] + i;
        const option = new Option(id + " · " + printed(value), id);
        option.title = name;
        select.add(option);
      });
      if (/^[0-7]$/.test(choice)) select.value = side[0] + choice;
    }
  }

  function table(title, header, rows, cls = "") {
    return '<table class="' + cls + '"><caption>' + title + '</caption><thead><tr>' +
      header.map(h => '<th scope="col">' + h + '</th>').join("") + '</tr></thead><tbody>' +
      rows.map(([first, ...rest]) => '<tr><th scope="row">' + first + '</th>' +
        rest.map(v => '<td>' + v + '</td>').join("") + '</tr>').join("") + '</tbody></table>';
  }

  function graph(b, p, k) {
    const n = Math.min(b.length, p.length);
    const x = i => 47 + i * 54;
    const ticks = loss ? [3.45, 3.40, 3.35, 3.30, 3.25] : [48, 46, 44, 42, 40, 38];
    const y = v => 193 - 176 * (loss ? (v - 3.22) / 0.26 : (v - 36) / 13);
    const cy = v => y(v / scale * (loss ? 1 : 100));
    let svg = '<rect class="guide" x="' + (x(k-1)-15) + '" width="30" y="7" height="219" rx="4"/>';
    for (const tick of ticks) {
      svg += '<path class="grid" d="M47 ' + y(tick) + 'H425"/><text x="36" y="' +
        (y(tick)+4) + '" text-anchor="end">' + (loss ? tick.toFixed(2) : tick+"%") + '</text>';
    }
    ids.forEach(i => {
      svg += '<text x="' + x(i) + '" y="218" text-anchor="middle">' + (i<n ? i+1 : "–") + '</text>';
    });
    for (const [label, values] of [["base", b], ["pesto", p]]) {
      const points = values.slice(0, n).map((v, i) => x(i) + "," + cy(v));
      svg += '<g class="' + label + '"><polyline points="' + points.join(" ") + '"/>';
      values.slice(0, n).forEach((v, i) => {
        const r = i+1 === k ? 6 : 4;
        svg += label === "base" ?
          '<circle cx="' + x(i) + '" cy="' + cy(v) + '" r="' + r + '"/>' :
          '<rect x="' + (x(i)-r) + '" y="' + (cy(v)-r) + '" width="' + 2*r + '" height="' + 2*r + '"/>';
      });
      svg += '</g>';
    }
    for (let i=0; i<n; i++) {
      svg += '<rect class="hit" data-budget="' + (i+1) + '" x="' + (x(i)-26) + '" width="52" height="232"/>';
    }
    get("plot").innerHTML = svg;
    get("metric").innerHTML = "<strong>" + task + "</strong> " +
      (loss ? "Validation loss · lower is better" : "MATH accuracy · higher is better");
  }

  // Keep the row buttons alive so selecting a budget preserves keyboard focus.
  ids.forEach(i => {
    const button = document.createElement("button");
    button.addEventListener("click", () => { budget.value = i+1; render(); });
    get("bars").append(button);
  });
  function bars(gaps, k) {
    const max = Math.max(...gaps.map(Math.abs));
    get("gap-label").textContent = "PESTO advantage (" + unit() + ")";
    [...get("bars").children].forEach((btn, i) => {
      const value = gaps[i], available = value !== undefined;
      btn.disabled = !available;
      btn.setAttribute("aria-pressed", i + 1 === k);
      const width = available ? 50 * Math.abs(value) / max : 0;
      const label = available ? diff(value) : "Unavailable";
      const cls = value < 0 ? "base" : "pesto";
      btn.setAttribute("aria-label", "k = " + (i+1) + ", " + label + (available ? " " + unit() : ""));
      btn.innerHTML = '<span>k = ' + (i+1) + '</span><span class="track"><i class="' + cls +
        '" style="width:' + width + '%"></i></span><b>' + label + '</b>';
    });
  }

  function ledger(side, chosen) {
    const rows = scores[side].map(([name, v], i) => {
      const id = side[0] + i;
      const first = id === chosen ? '<mark>' + id + ' <span>out</span></mark>' : id;
      return [first, esc(name), printed(v)];
    });
    return table(task + " · " + side, ["ID", "Proposal", loss ? "Loss" : "Accuracy"], rows, "proposals");
  }

  function omissions(k) {
    if (k === 8) {
      get("omissions").textContent = "Eight tries require both full pools. Select a smaller budget to compare removals.";
      return;
    }
    const at = (b,p) => gap(curves[b][k-1], curves[p][k-1]);
    const singles = [ids.map(i => at("B"+i, "PESTO")), ids.map(i => at("Base", "P"+i))];
    const lo = Math.min(...singles.flat()), hi = Math.max(...singles.flat());
    const summary = singles.map((values, i) => {
      const sorted = [...values].sort((a,b) => a-b);
      return [i ? "PESTO" : "Base", diff(sorted[0]), diff(sorted[3]+sorted[4], scale*2), diff(sorted[7])];
    });
    // Stack coinciding dots, preserving all eight removals per strip.
    const strips = singles.map((values, i) => {
      const placed = [];
      const dots = values.map((v, j) => {
        const x = 14 + (v-lo) * 412 / (hi-lo || 1);
        let y = 55;
        while (placed.some(pt => Math.abs(x-pt.x)<9 && pt.y===y)) y -= 7;
        placed.push({x,y});
        return '<circle cx="' + x + '" cy="' + y + '" r="3.5"><title>' +
          (i?"P":"B") + j + " · " + diff(v) + '</title></circle>';
      }).join("");
      return '<div><b>Remove one from ' + (i?"PESTO":"Base") + '</b><svg aria-hidden="true" viewBox="0 0 440 65" class="' +
        (i?"pesto":"base") + '"><path d="M14 55H426" class="grid"/>' + dots +
        '</svg><div class="directions"><span>' + diff(lo) + '</span><span>' + diff(hi) + '</span></div></div>';
    }).join("");
    const matrix = ids.map(i => ["B"+i, ...ids.map(j => {
      const v = at("B"+i, "P"+j);
      return v < 0 ? "<mark>" + diff(v) + "</mark>" : diff(v);
    })]);
    const expanded = get("omissions").querySelector("details")?.open;
    get("omissions").innerHTML = '<p>Start from the full ' + task + ' pools at <strong>k = ' + k +
      '</strong>. Each dot shows the PESTO advantage (' + unit() + ') after one removal. Both strips use the same scale.</p>' +
      '<div class="duo strips">' + strips + '</div>' +
      table("One removal · gap ("+unit()+")", ["From", "Min", "Median", "Max"], summary) +
      '<details><summary>Each single removal</summary><div class="duo">' +
      singles.map((values, i) => table(i?"From PESTO":"From Base", ["Remove", "Gap ("+unit()+")"],
        values.map((v,j) => [(i?"P":"B")+j, diff(v)]))).join("") + '</div></details>' +
      '<p>Remove one proposal per side. Rows identify the Base removal, columns the PESTO removal. Negative gaps favor Base.</p>' +
      '<div class="matrix" role="region" aria-label="All 64 paired removals, scroll horizontally for more" tabindex="0">' +
      table(task+" · k = "+k+" · gap ("+unit()+")", ["ID", ...ids.map(j=>"P"+j)], matrix) + '</div>';
    if (expanded) get("omissions").querySelector("details").open = true;
  }

  function render() {
    const b = curves[base.value], p = curves[pesto.value];
    const n = Math.min(b.length, p.length);
    const previous = Number(budget.value);
    budget.max = n;
    const k = Math.min(previous, n);
    budget.value = k;
    get("count").textContent = "k = " + k;
    get("availability").textContent = n === 7 ? "k = 8 unavailable after removal" : "All eight budgets available";
    const gaps = b.slice(0, n).map((v,i) => gap(v,p[i]));
    graph(b, p, k);
    bars(gaps, k);
    const g = gaps[k-1], a = b[k-1], z = p[k-1];
    const leader = g < 0 ? "Base" : "PESTO";
    const lead = leader + (loss ? " loss is lower by " : " accuracy is higher by ") +
      diff(Math.abs(g)).slice(1) + (loss ? "" : " pp");
    const label = k===1 ? "Mean" : k===8 ? "Best" : "Expected best";
    get("result").innerHTML = '<strong class="' + (g < 0 ? "base" : "pesto") + '">' + lead +
      '</strong><span>' + label + ' at k = ' + k + ' &nbsp;·&nbsp; Base&nbsp;' + raw(a) + ' &nbsp;·&nbsp; PESTO&nbsp;' + raw(z) + '</span>';
    const groups = n => {
      const c = counts[n][k-1];
      return c + (c === 1 ? " group" : " groups") + " from " + n + " proposals";
    };
    let detail = b.length === p.length ? "Each adviser has " + groups(b.length) + "." :
      "Base has " + groups(b.length) + ". PESTO has " + groups(p.length) + ".";
    if (g < 0) detail += " PESTO wins 635 of 1,225 group pairs, but Base has the lower average loss.";
    if (!loss) detail += " Accuracy gaps use percentage points (pp).";
    const excluded = [base, pesto].filter(s => s.selectedIndex > 0)
      .map(s => s.value + " (" + s.selectedOptions[0].title + ")");
    get("explain").textContent = (excluded.length ? "Removed " + excluded.join(" and ") + ". " : "") + detail;
    get("scores").innerHTML = table(task + " · " + b.length + " Base and " + p.length + " PESTO proposals",
      ["k", "Base", "PESTO", "Gap ("+unit()+")"], gaps.map((v,i)=>[i+1, raw(b[i]), raw(p[i]), diff(v)]));
    get("ledger").innerHTML = ledger("Base", base.value) + ledger("PESTO", pesto.value);
    omissions(k);
    const url = new URL(location.href);
    url.search = new URLSearchParams({task, k});
    if (b.length===7) url.searchParams.set("b", base.value[1]);
    if (p.length===7) url.searchParams.set("p", pesto.value[1]);
    if (location.protocol !== "file:") history.replaceState(null, "", url);
  }

  get("plot").addEventListener("click", event => {
    if (event.target.dataset.budget) {
      budget.value = event.target.dataset.budget;
      render();
    }
  });
  [base,pesto].forEach(select => select.addEventListener("change", render));
  budget.addEventListener("input", render);
  tasks.forEach(radio => radio.addEventListener("change", () => { setTask(radio.value); render(); }));
  get("reset").addEventListener("click", () => { setTask(task); budget.value = 3; render(); });
  const params = new URLSearchParams(location.search);
  setTask(params.get("task"), params.get("b"), params.get("p"));
  budget.value = /^[1-8]$/.test(params.get("k")) ? params.get("k") : 3;
  render();
  get("tool").hidden = false;
})();
