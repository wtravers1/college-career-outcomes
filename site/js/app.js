// Does an Expensive College Pay Off? Interactive figures.
// Data comes from data/site_data.js (built by code/build_site_data.py).
// One school + major picker at the top updates all six figures.

(function () {
  "use strict";

  const D = window.SITE_DATA;

  // ---------- Colors and shared style (same palette as final_visuals.ipynb) ----------
  const SECTOR_COLORS = ["#1E88E5", "#D81B60", "#6F4E37"];
  const SECTOR_SYMBOLS = ["circle", "diamond", "triangle-up"];
  const BASE = "#B0B7BE";
  const NAVY = "#1F4E79";
  const MEDIAN = "#444444";
  const GRID = "#CCCCCC";
  const FONT = { family: '"DejaVu Sans", Verdana, Arial, sans-serif', size: 13, color: "#262626" };
  const CONFIG = {
    responsive: true,
    displaylogo: false,
    modeBarButtonsToRemove: ["lasso2d", "select2d", "autoScale2d", "toggleSpikelines"],
  };
  const INCOME_LABELS = ["$0–30k", "$30–48k", "$48–75k", "$75–110k", "$110k+"];

  // ---------- Unpack data ----------
  const schools = D.schools.map((r, i) => ({
    i, label: r[0], state: r[1], sector: r[2], core: r[3], net: r[4], sticker: r[5],
    earn10: r[6], sat: r[7], pell: r[8], admit: r[9], q: r[10],
  }));
  const majors = D.majors.map((r, i) => ({ i, short: r[0], full: r[1], national: r[2] }));
  const programs = D.programs.map((r) => ({ s: r[0], m: r[1], earn: r[2], debt: r[3] }));

  const bySchool = schools.map(() => []);
  const byMajor = majors.map(() => []);
  programs.forEach((p) => { bySchool[p.s].push(p); byMajor[p.m].push(p); });

  const core = schools.filter((s) => s.core && s.net != null && s.earn10 != null);
  const labelIndex = new Map(schools.map((s) => [s.label.toLowerCase(), s.i]));

  // ---------- Helpers ----------
  const money = (v) => "$" + Math.round(v).toLocaleString("en-US");
  const pct = (v) => Math.round(v * 100) + "%";
  const sorted = (a) => a.slice().sort((x, y) => x - y);
  function quantile(s, p) { // linear interpolation, same as numpy's default
    if (!s.length) return null;
    const idx = (s.length - 1) * p, lo = Math.floor(idx), hi = Math.ceil(idx);
    return s[lo] + (s[hi] - s[lo]) * (idx - lo);
  }
  function shareBelow(values, v) { // share of values strictly below v
    return values.filter((x) => x < v).length / values.length;
  }
  // Long titles get split onto two lines at the space closest to the middle
  function wrap(t, max) {
    if (t.length <= (max || 75)) return t;
    const mid = t.length / 2;
    let best = -1;
    for (let i = 0; i < t.length; i++) if (t[i] === " " && (best < 0 || Math.abs(i - mid) < Math.abs(best - mid))) best = i;
    return t.slice(0, best) + "<br>" + t.slice(best + 1);
  }
  let pendingTitle = "";
  function baseLayout(extra) {
    // Put the title ~28px above the plot area (y is a fraction of the plot height)
    const top = pendingTitle.length > 75 ? 115 : 75;
    const plotH = ((extra && extra.height) || 450) - top - 65;
    return Object.assign({
      font: FONT,
      paper_bgcolor: "white",
      plot_bgcolor: "white",
      title: { text: wrap(pendingTitle), x: 0.5, xanchor: "center", yref: "paper", y: 1 + 28 / plotH, yanchor: "bottom", font: { size: 19 } },
      margin: { l: 90, r: 30, t: top, b: 65 },
      hoverlabel: { bgcolor: "white", bordercolor: "#999", font: { family: FONT.family, size: 13 } },
    }, extra);
  }
  const axis = (extra) => {
    if (extra && extra.title && extra.title.text) extra.title.font = { size: 15 };
    return axisBase(extra);
  };
  const axisBase = (extra) => Object.assign({
    showgrid: false, zeroline: false, showline: true, linecolor: "#262626", linewidth: 1.5, ticks: "",
    automargin: true, title: { font: { size: 15 } },
  }, extra);
  // Tagged template: title-case the wording but keep school/major names exactly as in the data
  const tc = (strs, ...vals) => strs.map((t, i) => titleCase(t) + (i < vals.length ? vals[i] : "")).join("");
  const setTitle = (id, text) => { pendingTitle = text; };
  // "Title Case" for chart titles, matching the notebook figures
  const titleCase = (t) => t.replace(/(^|[\s(\-])([a-z])(?=[a-z])/g, (m, pre, c) => pre + c.toUpperCase());

  // ---------- State ----------
  const state = { school: null, major: null };

  // ======================================================================
  // Figure 1: net price vs. 10-year earnings, all schools, colored by sector
  // ======================================================================
  function drawFig1() {
    const sel = schools[state.school];
    const traces = D.sectors.map((name, k) => {
      const pts = core.filter((s) => s.sector === k);
      return {
        type: "scattergl", mode: "markers", name: `${name} (n=${pts.length.toLocaleString()})`,
        x: pts.map((s) => s.net), y: pts.map((s) => s.earn10), text: pts.map((s) => s.label),
        marker: { color: SECTOR_COLORS[k], symbol: SECTOR_SYMBOLS[k], size: 7, opacity: 0.55, line: { color: "white", width: 0.5 } },
        hovertemplate: "<b>%{text}</b><br>Net price: %{x:$,.0f}<br>Median earnings: %{y:$,.0f}<extra>" + name + "</extra>",
      };
    });

    const annotations = [];
    const refs = { "Massachusetts Institute of Technology": "MIT", "Harvard University": "Harvard", "University of Virginia-Main Campus": "UVA" };
    Object.entries(refs).forEach(([name, short]) => {
      const s = schools[labelIndex.get(name.toLowerCase())];
      if (s && s.i !== state.school) {
        annotations.push({ x: s.net, y: s.earn10, text: short, showarrow: false, xanchor: "left", yanchor: "bottom", xshift: 5, yshift: 3, font: { color: "#666", size: 12 } });
      }
    });

    if (sel.core && sel.net != null && sel.earn10 != null) {
      traces.push({
        type: "scatter", mode: "markers", name: sel.label, x: [sel.net], y: [sel.earn10],
        marker: { symbol: "star", size: 24, color: "black", line: { color: "white", width: 1.5 } },
        hovertemplate: `<b>${sel.label}</b><br>Net price: %{x:$,.0f}<br>Median earnings: %{y:$,.0f}<extra></extra>`,
      });
      annotations.push({
        x: sel.net, y: sel.earn10, text: `<b>${sel.label}</b><br>${money(sel.net)} net price, ${money(sel.earn10)} earnings`,
        showarrow: true, arrowhead: 0, arrowcolor: "black", ax: sel.net > 42000 ? -90 : 90, ay: sel.earn10 > 120000 ? 50 : -60,
        bgcolor: "rgba(255,255,255,0.9)", font: { size: 13 }, align: "left",
      });
    }

    const r = D.fits.net_price.r.toFixed(2);
    setTitle("fig1-title", tc`Paying more for college is only loosely tied to earning more (r = ${r})`);
    Plotly.react("chart1", traces, baseLayout({
      height: 560,
      xaxis: axis({ title: { text: "Average Net Price Per Year (After Grants)" }, tickprefix: "$", tickformat: ",", range: [0, 70000] }),
      yaxis: axis({ title: { text: "Median Earnings 10 Years After Enrolling" }, tickprefix: "$", tickformat: ",", range: [15000, 175000], showgrid: true, gridcolor: GRID }),
      legend: { title: { text: "Sector", font: { size: 15 } }, x: 0.99, xanchor: "right", y: 0.99, font: { size: 14 }, itemsizing: "constant", bgcolor: "rgba(255,255,255,0.8)" },
      annotations,
    }), CONFIG);
  }

  // ======================================================================
  // Figure 2: what you'd actually pay, net price by family income bracket
  // ======================================================================
  function drawFig2() {
    const sel = schools[state.school];
    const sectorName = sel.sector != null ? D.sectors[sel.sector] : null;
    const traces = [];
    const shapes = [];
    const annotations = [];
    const hasQ = sel.q && sel.q.some((v) => v != null);

    if (sectorName) {
      traces.push({
        type: "scatter", mode: "lines+markers", name: `Median ${sectorName.toLowerCase()} school`,
        x: INCOME_LABELS, y: D.sectorQuintiles[sectorName],
        line: { color: MEDIAN, dash: "dash", width: 2 }, marker: { size: 8, color: MEDIAN },
        hovertemplate: `Median ${sectorName.toLowerCase()} school<br>Family income %{x}: %{y:$,.0f} a year<extra></extra>`,
      });
    }
    if (hasQ) {
      traces.push({
        type: "scatter", mode: "lines+markers+text", name: sel.label,
        x: INCOME_LABELS, y: sel.q, text: sel.q.map((v) => (v == null ? "" : money(v))), textposition: "top left",
        textfont: { color: NAVY, size: 13 },
        line: { color: NAVY, width: 3.5 }, marker: { size: 11, color: NAVY, line: { color: "white", width: 1.5 } },
        hovertemplate: `<b>${sel.label}</b><br>Family income %{x}: %{y:$,.0f} a year<extra></extra>`,
      });
    } else {
      annotations.push({ xref: "paper", yref: "paper", x: 0.5, y: 0.95, showarrow: false, text: `No income-bracket price data reported for ${sel.label}`, font: { size: 14, color: "#b3261e" } });
    }
    const allY = [].concat(hasQ ? sel.q : [], sectorName ? D.sectorQuintiles[sectorName] : []).filter((v) => v != null);
    if (sel.sticker != null) {
      allY.push(sel.sticker);
      shapes.push({ type: "line", xref: "paper", x0: 0, x1: 1, y0: sel.sticker, y1: sel.sticker, line: { color: "black", width: 1.5, dash: "dot" } });
      annotations.push({ xref: "paper", x: 0, y: sel.sticker, xanchor: "left", yanchor: "bottom", showarrow: false, text: `Sticker price: ${money(sel.sticker)}`, font: { size: 12 } });
    }

    if (hasQ && sel.q[0] != null && sel.q[4] != null) {
      setTitle("fig2-title", tc`At ${sel.label}, a family earning under $30k pays ${money(sel.q[0])} a year; one earning over $110k pays ${money(sel.q[4])}`);
    } else {
      setTitle("fig2-title", tc`What families actually pay depends on income, not the sticker price`);
    }

    Plotly.react("chart2", traces, baseLayout({
      height: 440,
      xaxis: axis({ title: { text: "Family Income" }, type: "category" }),
      yaxis: axis({ title: { text: "Average Net Price Per Year" }, tickprefix: "$", tickformat: ",", range: [0, Math.max(...allY, 10000) * 1.12], showgrid: true, gridcolor: GRID }),
      legend: { x: 0.01, y: 0.82, font: { size: 14 }, bgcolor: "rgba(255,255,255,0.8)" },
      shapes, annotations,
    }), CONFIG);
  }

  // ======================================================================
  // Figure 3: small multiples, four school traits vs. earnings
  // ======================================================================
  function drawFig3() {
    const sel = schools[state.school];
    setTitle("fig3-title", tc`Who gets in predicts earnings better than what you pay`);
    const panels = [
      { key: "net_price", field: "net", title: "Net Price", fmt: { tickprefix: "$", tickformat: "~s" }, hx: "%{x:$,.0f}" },
      { key: "sticker", field: "sticker", title: "Sticker Price", fmt: { tickprefix: "$", tickformat: "~s" }, hx: "%{x:$,.0f}" },
      { key: "sat", field: "sat", title: "Average SAT Score", fmt: { tickformat: "d" }, hx: "%{x:.0f}" },
      { key: "pell", field: "pell", title: "Share Of Low-Income (Pell) Students", fmt: { tickformat: ".0%" }, hx: "%{x:.0%}" },
    ];
    const dom = [[[0, 0.46], [0.58, 0.95]], [[0.54, 1], [0.58, 0.95]], [[0, 0.46], [0, 0.37]], [[0.54, 1], [0, 0.37]]];
    const traces = [];
    const layout = baseLayout({ height: 720, showlegend: false, annotations: [] });

    panels.forEach((p, k) => {
      const ax = k === 0 ? "" : String(k + 1);
      const pts = core.filter((s) => s[p.field] != null);
      const fit = D.fits[p.key];
      traces.push({
        type: "scattergl", mode: "markers", xaxis: "x" + ax, yaxis: "y" + ax,
        x: pts.map((s) => s[p.field]), y: pts.map((s) => s.earn10), text: pts.map((s) => s.label),
        marker: { color: BASE, size: 5, opacity: 0.6 },
        hovertemplate: `<b>%{text}</b><br>${p.title}: ${p.hx}<br>Earnings: %{y:$,.0f}<extra></extra>`,
      });
      traces.push({
        type: "scatter", mode: "lines", xaxis: "x" + ax, yaxis: "y" + ax, hoverinfo: "skip",
        x: [fit.xmin, fit.xmax], y: [fit.intercept + fit.slope * fit.xmin, fit.intercept + fit.slope * fit.xmax],
        line: { color: MEDIAN, width: 2 },
      });
      if (sel.core && sel[p.field] != null && sel.earn10 != null) {
        traces.push({
          type: "scatter", mode: "markers", xaxis: "x" + ax, yaxis: "y" + ax, x: [sel[p.field]], y: [sel.earn10],
          marker: { symbol: "star", size: 18, color: "black", line: { color: "white", width: 1.2 } },
          hovertemplate: `<b>${sel.label}</b><br>${p.title}: ${p.hx}<br>Earnings: %{y:$,.0f}<extra></extra>`,
        });
      }
      layout["xaxis" + ax] = axis(Object.assign({ domain: dom[k][0], anchor: "y" + ax }, p.fmt));
      layout["yaxis" + ax] = axis({
        domain: dom[k][1], anchor: "x" + ax, range: [15000, 175000], tickvals: [50000, 100000, 150000], ticktext: ["$50k", "$100k", "$150k"],
        showgrid: true, gridcolor: GRID, showticklabels: k % 2 === 0,
        title: k % 2 === 0 ? { text: "Earnings 10 Yrs After Enrolling", font: { size: 12 } } : undefined,
      });
      layout.annotations.push({
        xref: "paper", yref: "paper", x: (dom[k][0][0] + dom[k][0][1]) / 2, y: dom[k][1][1] + 0.01,
        xanchor: "center", yanchor: "bottom", showarrow: false,
        text: `${p.title} (r = ${fit.r.toFixed(2)})`, font: { size: 15 },
      });
    });

    Plotly.react("chart3", traces, layout, CONFIG);
  }

  // ======================================================================
  // Figure 4: box plot of earnings by major (common majors + your major)
  // ======================================================================
  function drawFig4() {
    const selMajor = majors[state.major];
    let list = majors.filter((m) => byMajor[m.i].length >= 300);
    const inCommon = list.some((m) => m.i === selMajor.i);
    if (!inCommon && byMajor[selMajor.i].length >= 3) list.push(selMajor);

    const stats = list.map((m) => {
      const v = sorted(byMajor[m.i].map((p) => p.earn));
      return { m, n: v.length, p10: quantile(v, 0.1), q1: quantile(v, 0.25), med: quantile(v, 0.5), q3: quantile(v, 0.75), p90: quantile(v, 0.9) };
    }).sort((a, b) => a.med - b.med);

    const label = (st) => {
      const t = `${st.m.short} (n=${st.n.toLocaleString()})`;
      return st.m.i === selMajor.i ? `<b>${t}</b>` : t;
    };
    const box = (rows, fill, name) => ({
      type: "box", orientation: "h", name, y: rows.map(label),
      q1: rows.map((s) => s.q1), median: rows.map((s) => s.med), q3: rows.map((s) => s.q3),
      lowerfence: rows.map((s) => s.q1), upperfence: rows.map((s) => s.q3),
      fillcolor: fill, line: { color: fill, width: 0 }, width: 0.6, hoverinfo: "skip",
    });
    const others = stats.filter((s) => s.m.i !== selMajor.i);
    const mine = stats.filter((s) => s.m.i === selMajor.i);
    const traces = [box(others, BASE, "Other majors")];
    if (mine.length) traces.push(box(mine, NAVY, selMajor.short));

    // Whiskers (10th to 90th percentile) and caps, drawn as plain lines like matplotlib
    const wx = [], wy = [];
    stats.forEach((st) => { wx.push(st.p10, st.q1, null, st.q3, st.p90, null); wy.push(label(st), label(st), null, label(st), label(st), null); });
    traces.push({ type: "scatter", mode: "lines", x: wx, y: wy, line: { color: "dimgray", width: 1.3 }, hoverinfo: "skip" });
    traces.push({ type: "scatter", mode: "markers", hoverinfo: "skip",
      x: stats.flatMap((st) => [st.p10, st.p90]), y: stats.flatMap((st) => [label(st), label(st)]),
      marker: { symbol: "line-ns", size: 10, line: { color: "dimgray", width: 1.3 } } });
    // Median lines: dark gray, white on the highlighted major
    traces.push({ type: "scatter", mode: "markers", hoverinfo: "skip", x: stats.map((st) => st.med), y: stats.map(label),
      marker: { symbol: "line-ns", size: 19, line: { color: stats.map((st) => (st.m.i === selMajor.i ? "white" : MEDIAN)), width: 3 } } });

    // Hover target: one invisible point per major with all five numbers
    traces.push({
      type: "scatter", mode: "markers", y: stats.map(label), x: stats.map((s) => s.med),
      marker: { size: 18, color: "rgba(0,0,0,0)" }, customdata: stats.map((s) => [s.p10, s.q1, s.q3, s.p90]),
      hovertemplate: "<b>%{y}</b><br>90th percentile: %{customdata[3]:$,.0f}<br>75th: %{customdata[2]:$,.0f}<br>Median school: %{x:$,.0f}<br>25th: %{customdata[1]:$,.0f}<br>10th: %{customdata[0]:$,.0f}<extra></extra>",
    });

    const annotations = [];
    const mineProg = bySchool[state.school].find((p) => p.m === selMajor.i);
    if (mine.length && mineProg) {
      traces.push({
        type: "scatter", mode: "markers", y: [label(mine[0])], x: [mineProg.earn],
        marker: { symbol: "star", size: 20, color: "black", line: { color: "white", width: 1.5 } },
        hovertemplate: `<b>${schools[state.school].label}</b><br>${selMajor.short}: %{x:$,.0f}<extra></extra>`,
      });
      annotations.push({ x: mineProg.earn, y: label(mine[0]), text: `<b>${schools[state.school].label}: ${money(mineProg.earn)}</b>`,
        showarrow: false, xanchor: "left", yanchor: "top", xshift: 12, yshift: -4, font: { size: 14 } });
    }

    const rank = stats.length - stats.findIndex((s) => s.m.i === selMajor.i);
    if (mine.length) {
      setTitle("fig4-title", tc`Your major sets the range, your school sets where you land`);
    } else {
      setTitle("fig4-title", tc`Your major sets the range, your school sets where you land`);
    }
    // Gray "how to read" box, same as the notebook version
    annotations.push({ xref: "paper", yref: "paper", x: 0.98, y: 0.03, xanchor: "right", yanchor: "bottom", showarrow: false, align: "right",
      text: "Each box covers the middle 50% of<br>schools offering that major. The<br>line inside is the median school.<br>Whiskers run from the 10th to the<br>90th percentile of schools.",
      bgcolor: "#E5E5E5", bordercolor: "#999999", borderwidth: 1, borderpad: 8, font: { size: 13 } });

    Plotly.react("chart4", traces, baseLayout({
      height: 160 + stats.length * 30,
      showlegend: false, boxmode: "overlay",
      xaxis: axis({ title: { text: "Median Earnings 5 Years After Graduating (One Value Per School)" }, tickprefix: "$", tickformat: ",", range: [20000, 180000], dtick: 20000, showgrid: true, gridcolor: GRID }),
      yaxis: axis({ type: "category", categoryorder: "array", categoryarray: stats.map(label), ticks: "", showline: false }),
      annotations,
    }), CONFIG);
  }

  // ======================================================================
  // Figure 5: histogram of your major's earnings across schools
  // ======================================================================
  function drawFig5() {
    const selMajor = majors[state.major];
    const sel = schools[state.school];
    const progs = byMajor[selMajor.i];
    const vals = progs.map((p) => p.earn);
    const mineProg = progs.find((p) => p.s === state.school);
    const exVal = mineProg ? mineProg.earn : null;

    const lo = Math.floor(Math.min(...vals) / 5000) * 5000;
    const hi = Math.max(...vals) + 5000;
    const edges = [];
    for (let e = lo; e < hi; e += 5000) edges.push(e);
    const below = edges.map(() => 0), above = edges.map(() => 0);
    progs.forEach((p) => {
      if (p.s === state.school) return;
      const b = Math.min(Math.floor((p.earn - lo) / 5000), edges.length - 1);
      if (exVal != null && p.earn < exVal) below[b]++; else above[b]++;
    });
    const centers = edges.map((e) => e + 2500);
    const ranges = edges.map((e) => `${money(e)}–${money(e + 5000)}`);
    const nBelow = below.reduce((a, b) => a + b, 0), nAbove = above.reduce((a, b) => a + b, 0);

    const traces = [];
    if (exVal != null) {
      traces.push({ type: "bar", name: `Schools earning less (${nBelow})`, x: centers, y: below, customdata: ranges,
        marker: { color: "#1E88E5", line: { color: "white", width: 1 } }, width: 5000,
        hovertemplate: "%{customdata}<br>%{y} schools earning less<extra></extra>" });
    }
    traces.push({ type: "bar", name: exVal != null ? `Schools earning the same or more (${nAbove})` : `Schools (${progs.length})`,
      x: centers, y: above, customdata: ranges, marker: { color: BASE, line: { color: "white", width: 1 } }, width: 5000,
      hovertemplate: "%{customdata}<br>%{y} schools<extra></extra>" });

    const shapes = [];
    if (selMajor.national != null) {
      shapes.push({ type: "line", x0: selMajor.national, x1: selMajor.national, yref: "paper", y0: 0, y1: 1,
        line: { color: MEDIAN, dash: "dash", width: 1.5 }, name: `National median (${money(selMajor.national)})`, showlegend: true });
    }
    if (exVal != null) {
      shapes.push({ type: "line", x0: exVal, x1: exVal, yref: "paper", y0: 0, y1: 1,
        line: { color: "black", width: 2.5 }, name: `${sel.label} (${money(exVal)})`, showlegend: true });
    }

    if (exVal != null && progs.length > 1) {
      const share = nBelow / (progs.length - 1);
      setTitle("fig5-title", tc`${sel.label} ${selMajor.short} graduates out-earn those at ${pct(share)} of schools (n=${progs.length})`);
    } else {
      setTitle("fig5-title", tc`${selMajor.short}: median earnings across ${progs.length} schools` + (exVal == null ? ` (${sel.label} does not report this major)` : ""));
    }

    Plotly.react("chart5", traces, baseLayout({
      height: 460, barmode: "stack", bargap: 0,
      xaxis: axis({ title: { text: `Median Earnings Of ${selMajor.short} Graduates, 5 Years After Graduating` }, tickprefix: "$", tickformat: "," }),
      yaxis: axis({ title: { text: "Number Of Schools" }, showgrid: true, gridcolor: GRID, rangemode: "tozero" }),
      legend: { x: 0.99, xanchor: "right", y: 0.99, font: { size: 14 }, bgcolor: "rgba(255,255,255,0.85)" },
      shapes,
    }), CONFIG);
  }

  // ======================================================================
  // Figure 6: debt vs. earnings for every program in your major
  // ======================================================================
  function drawFig6() {
    const selMajor = majors[state.major];
    const sel = schools[state.school];
    const progs = byMajor[selMajor.i].filter((p) => p.debt != null && p.earn != null);
    const traces = [];
    const annotations = [];

    if (!progs.length) {
      setTitle("fig6-title", tc`No debt data reported for ${selMajor.short} programs`);
      Plotly.react("chart6", [], baseLayout({ height: 200, xaxis: { visible: false }, yaxis: { visible: false } }), CONFIG);
      return;
    }

    const maxDebt = Math.max(...progs.map((p) => p.debt));
    const maxEarn = Math.max(...progs.map((p) => p.earn));

    D.sectors.forEach((name, k) => {
      const pts = progs.filter((p) => schools[p.s].sector === k);
      if (!pts.length) return;
      traces.push({
        type: "scatter", mode: "markers", name: `${name} (n=${pts.length})`,
        x: pts.map((p) => p.debt), y: pts.map((p) => p.earn), text: pts.map((p) => schools[p.s].label),
        customdata: pts.map((p) => p.debt / p.earn),
        marker: { color: SECTOR_COLORS[k], symbol: SECTOR_SYMBOLS[k], size: 8, opacity: 0.6, line: { color: "white", width: 0.5 } },
        hovertemplate: "<b>%{text}</b><br>Debt at graduation: %{x:$,.0f}<br>Earnings 5 yrs later: %{y:$,.0f}<br>Debt / earnings: %{customdata:.2f}<extra>" + name + "</extra>",
      });
    });

    const mine = progs.find((p) => p.s === state.school);
    const ratios = sorted(progs.map((p) => p.debt / p.earn));
    const medRatio = quantile(ratios, 0.5);
    if (mine) {
      traces.push({
        type: "scatter", mode: "markers", name: sel.label, x: [mine.debt], y: [mine.earn],
        marker: { symbol: "star", size: 24, color: "black", line: { color: "white", width: 1.5 } },
        hovertemplate: `<b>${sel.label}</b><br>Debt at graduation: %{x:$,.0f}<br>Earnings 5 yrs later: %{y:$,.0f}<extra></extra>`,
      });
      annotations.push({ x: mine.debt, y: mine.earn, text: `<b>${sel.label}</b><br>${money(mine.debt)} debt, ${money(mine.earn)} earnings`,
        showarrow: true, arrowhead: 0, ax: mine.debt > maxDebt * 0.6 ? -90 : 90, ay: mine.earn > maxEarn * 0.75 ? 45 : -55,
        bgcolor: "rgba(255,255,255,0.9)", align: "left", font: { size: 13 } });
      setTitle("fig6-title", tc`${sel.label} ${selMajor.short} graduates owe ${pct(mine.debt / mine.earn)} of a year's earnings (median school: ${pct(medRatio)})`);
    } else {
      setTitle("fig6-title", tc`${selMajor.short} graduates' debt is ${pct(medRatio)} of a year's earnings at the median school` +
        ` (${sel.label} not reported)`);
    }

    Plotly.react("chart6", traces, baseLayout({
      height: 540,
      xaxis: axis({ title: { text: "Median Federal Loan Debt At Graduation" }, tickprefix: "$", tickformat: "," }),
      yaxis: axis({ title: { text: "Median Earnings 5 Years After Graduating" }, tickprefix: "$", tickformat: ",", showgrid: true, gridcolor: GRID }),
      legend: { title: { text: "Sector", font: { size: 15 } }, x: 0.99, xanchor: "right", y: 0.99, font: { size: 14 }, itemsizing: "constant", bgcolor: "rgba(255,255,255,0.85)" },
      annotations,
    }), CONFIG);
  }

  // ======================================================================
  // Snapshot cards
  // ======================================================================
  function drawSnapshot() {
    const sel = schools[state.school];
    const selMajor = majors[state.major];
    const prog = bySchool[state.school].find((p) => p.m === selMajor.i);
    let text = `Right now the figures are showing <b>${sel.label}</b> and <b>${selMajor.short}</b>.`;
    if (sel.net != null && sel.earn10 != null) text += ` ${sel.label} has an average net price of ${money(sel.net)} a year and median earnings of ${money(sel.earn10)} ten years after enrolling.`;
    if (prog) text += ` ${selMajor.short} graduates there earn a median of ${money(prog.earn)} five years after graduating` + (selMajor.national ? ` (the national median for the major is ${money(selMajor.national)}).` : ".");
    document.getElementById("snapshot").innerHTML = text;
  }

  function drawAll() {
    drawSnapshot(); drawFig1(); drawFig2(); drawFig3(); drawFig4(); drawFig5(); drawFig6();
    const params = new URLSearchParams({ school: schools[state.school].label, major: majors[state.major].full });
    history.replaceState(null, "", "#" + params.toString());
  }

  // ======================================================================
  // Picker
  // ======================================================================
  const stateSelect = document.getElementById("state-select");
  const schoolSelect = document.getElementById("school-select");
  const majorSelect = document.getElementById("major-select");
  const msg = document.getElementById("picker-msg");

  const states = Array.from(new Set(schools.map((s) => s.state))).sort();
  stateSelect.innerHTML = `<option value="">All</option>` + states.map((st) => `<option>${st}</option>`).join("");

  function fillSchools() {
    const st = stateSelect.value;
    const list = schools.filter((s) => !st || s.state === st);
    schoolSelect.innerHTML = list.map((s) => `<option value="${s.i}">${s.label}</option>`).join("");
    if (list.some((s) => s.i === state.school)) schoolSelect.value = state.school;
  }

  function fillMajors(preferred) {
    const offered = bySchool[state.school].map((p) => majors[p.m]);
    const list = (offered.length ? offered : majors).slice().sort((a, b) => a.short.localeCompare(b.short));
    majorSelect.innerHTML = list.map((m) => `<option value="${m.i}">${m.short}</option>`).join("");
    let pick = list.find((m) => m.i === preferred);
    if (!pick) pick = list.slice().sort((a, b) => byMajor[b.i].length - byMajor[a.i].length)[0];
    majorSelect.value = pick.i;
    state.major = pick.i;
    msg.textContent = offered.length ? "" : "No major data for this school, so every major is listed.";
  }

  function pickSchool(i, preferredMajor) {
    state.school = i;
    fillSchools();
    fillMajors(preferredMajor != null ? preferredMajor : state.major);
    if (!schools[i].core) msg.textContent = (msg.textContent + " This school is missing price or earnings data, so it won't show up in Figures 1-3.").trim();
    drawAll();
  }

  stateSelect.addEventListener("change", () => {
    fillSchools();
    // If the current school isn't in this state, switch to the first school in the state
    if (Number(schoolSelect.value) !== state.school) pickSchool(Number(schoolSelect.value));
  });
  schoolSelect.addEventListener("change", () => pickSchool(Number(schoolSelect.value)));
  majorSelect.addEventListener("change", () => { state.major = Number(majorSelect.value); drawAll(); });

  // Start from the URL (#school=...&major=...) or William & Mary Economics
  const params = new URLSearchParams(location.hash.slice(1));
  let startSchool = labelIndex.get((params.get("school") || "William & Mary").toLowerCase());
  if (startSchool == null) startSchool = labelIndex.get("william & mary");
  const startMajor = majors.find((m) => m.full === (params.get("major") || "Economics"));
  state.major = startMajor ? startMajor.i : 0;
  pickSchool(startSchool, state.major);
})();
