// Does an Expensive College Pay Off?
// Draws the six interactive figures with Plotly and redraws them when the user picks a school or major.
// The data (and all of the statistics) come from data/site_data.js, made by code/build_site_data.py.

// Colors (same as final_visuals.ipynb)
const sectors = ["Public", "Private nonprofit", "Private for-profit"];
const sectorColors = { "Public": "#1E88E5", "Private nonprofit": "#D81B60", "Private for-profit": "#6F4E37" };
const sectorMarkers = { "Public": "circle", "Private nonprofit": "diamond", "Private for-profit": "triangle-up" };
const gray = "#B0B7BE";
const navy = "#1F4E79";
const darkGray = "#444444";

const incomeLabels = ["$0–30k", "$30–48k", "$48–75k", "$75–110k", "$110k+"];
const config = { responsive: true, displaylogo: false };
const star = { symbol: "star", size: 22, color: "black", line: { color: "white", width: 1.5 } };

let selectedSchool = "William & Mary";
let selectedMajor = "Economics";


// ---------- Helper functions ----------

function money(value) {
  return "$" + Math.round(value).toLocaleString("en-US");
}

function percent(value) {
  return Math.round(value * 100) + "%";
}

function getSchool(name) {
  return DATA.schools.find(s => s.name === name);
}

function getMajor(name) {
  return DATA.majors.find(m => m.name === name);
}

// Long titles get split onto two lines at a space near the middle
function wrapTitle(title) {
  if (title.length <= 75) return title;
  let splitAt = title.indexOf(" ", title.length / 2);
  return title.slice(0, splitAt) + "<br>" + title.slice(splitAt + 1);
}

// Layout shared by every figure
function makeLayout(title, height) {
  let top = title.length > 75 ? 115 : 75;
  return {
    height: height,
    font: { family: '"DejaVu Sans", Verdana, Arial, sans-serif', size: 13, color: "#262626" },
    // y is a fraction of the plot height, so this puts the title about 28px above the plot
    title: { text: wrapTitle(title), font: { size: 19 }, yref: "paper", yanchor: "bottom", y: 1 + 28 / (height - top - 65) },
    margin: { l: 90, r: 30, t: top, b: 65 },
    hoverlabel: { bgcolor: "white" },
  };
}

// Axis with a black line, no tick marks, and optional extra settings
function makeAxis(title, extra) {
  let axis = { title: { text: title, font: { size: 15 } }, showline: true, linecolor: "#262626", linewidth: 1.5,
               ticks: "", zeroline: false, automargin: true, showgrid: false, gridcolor: "#CCCCCC" };
  return Object.assign(axis, extra);
}
const dollars = { tickprefix: "$", tickformat: "," };


// Figure 1: net price vs. earnings for every school
function drawFigure1() {
  let school = getSchool(selectedSchool);
  let traces = [];

  // one layer per sector so each gets its own color and marker
  for (let sector of sectors) {
    let group = DATA.schools.filter(s => s.has_core && s.sector === sector);
    traces.push({
      type: "scatter", mode: "markers", name: sector + " (n=" + group.length + ")",
      x: group.map(s => s.net_price), y: group.map(s => s.earnings), text: group.map(s => s.name),
      marker: { color: sectorColors[sector], symbol: sectorMarkers[sector], size: 7, opacity: 0.55 },
      hovertemplate: "<b>%{text}</b><br>Net price: %{x:$,.0f}<br>Earnings: %{y:$,.0f}<extra></extra>",
    });
  }
  traces.push({ type: "scatter", mode: "markers", name: selectedSchool, x: [school.net_price], y: [school.earnings], marker: star });

  // label a few well known schools, plus the selected school
  let annotations = [];
  for (let [name, label] of [["Massachusetts Institute of Technology", "MIT"], ["Harvard University", "Harvard"], ["University of Virginia-Main Campus", "UVA"]]) {
    let s = getSchool(name);
    annotations.push({ x: s.net_price, y: s.earnings, text: label, showarrow: false, xanchor: "left", xshift: 6, font: { color: "#666" } });
  }
  annotations.push({
    x: school.net_price, y: school.earnings, ax: 90, ay: -60, arrowhead: 0, align: "left", bgcolor: "white",
    text: "<b>" + selectedSchool + "</b><br>" + money(school.net_price) + " net price, " + money(school.earnings) + " earnings",
  });

  let layout = makeLayout("Paying More For College Is Only Loosely Tied To Earning More (r = " + DATA.fits.net_price.r.toFixed(2) + ")", 560);
  layout.xaxis = makeAxis("Average Net Price Per Year (After Grants)", { ...dollars, range: [0, 70000] });
  layout.yaxis = makeAxis("Median Earnings 10 Years After Enrolling", { ...dollars, range: [15000, 175000], showgrid: true });
  layout.legend = { title: { text: "Sector" }, x: 0.99, xanchor: "right", y: 0.99 };
  layout.annotations = annotations;
  Plotly.react("chart1", traces, layout, config);
}


// Figure 2: net price by family income
function drawFigure2() {
  let school = getSchool(selectedSchool);
  let prices = school.net_by_income;

  let traces = [
    {
      type: "scatter", mode: "lines+markers", name: "Median " + school.sector.toLowerCase() + " school",
      x: incomeLabels, y: DATA.sector_medians[school.sector], line: { color: darkGray, dash: "dash" },
    },
    {
      type: "scatter", mode: "lines+markers+text", name: selectedSchool, x: incomeLabels, y: prices,
      text: prices.map(p => (p === null ? "" : money(p))), textposition: "top left", textfont: { color: navy },
      line: { color: navy, width: 3.5 }, marker: { size: 10 },
    },
  ];

  let title = "What Families Actually Pay Depends On Income, Not The Sticker Price";
  if (prices[0] !== null && prices[4] !== null) {
    title = "At " + selectedSchool + ", a Family Earning Under $30k Pays " + money(prices[0]) + " a Year; One Earning Over $110k Pays " + money(prices[4]);
  }
  let layout = makeLayout(title, 440);
  layout.xaxis = makeAxis("Family Income");
  layout.yaxis = makeAxis("Average Net Price Per Year", { ...dollars, rangemode: "tozero", showgrid: true });
  layout.legend = { x: 0.01, y: 0.85 };

  // dotted line for the sticker price
  if (school.sticker !== null) {
    layout.shapes = [{ type: "line", xref: "paper", x0: 0, x1: 1, y0: school.sticker, y1: school.sticker, line: { dash: "dot" } }];
    layout.annotations = [{ xref: "paper", x: 0, y: school.sticker, xanchor: "left", yanchor: "bottom", showarrow: false, text: "Sticker price: " + money(school.sticker) }];
  }
  Plotly.react("chart2", traces, layout, config);
}


// Figure 3: four school characteristics vs. earnings
function drawFigure3() {
  let school = getSchool(selectedSchool);
  let panels = [
    { field: "net_price", title: "Net Price", format: { tickprefix: "$", tickformat: "~s" } },
    { field: "sticker", title: "Sticker Price", format: { tickprefix: "$", tickformat: "~s" } },
    { field: "sat", title: "Average SAT Score", format: {} },
    { field: "pell", title: "Share Of Low-Income (Pell) Students", format: { tickformat: ".0%" } },
  ];
  // where each panel goes on the page (0 to 1): left/right and top/bottom
  let xSpots = [[0, 0.46], [0.54, 1], [0, 0.46], [0.54, 1]];
  let ySpots = [[0.58, 0.95], [0.58, 0.95], [0, 0.37], [0, 0.37]];

  let traces = [];
  let layout = makeLayout("Who Gets In Predicts Earnings Better Than What You Pay", 720);
  layout.showlegend = false;
  layout.annotations = [];

  for (let i = 0; i < 4; i++) {
    let p = panels[i];
    let n = i === 0 ? "" : i + 1;
    let points = DATA.schools.filter(s => s.has_core && s[p.field] !== null);
    let fit = DATA.fits[p.field];

    traces.push({
      type: "scatter", mode: "markers", xaxis: "x" + n, yaxis: "y" + n,
      x: points.map(s => s[p.field]), y: points.map(s => s.earnings), text: points.map(s => s.name),
      marker: { color: gray, size: 5, opacity: 0.6 }, hovertemplate: "<b>%{text}</b><extra></extra>",
    });
    traces.push({ type: "scatter", mode: "lines", xaxis: "x" + n, yaxis: "y" + n, x: fit.line_x, y: fit.line_y, line: { color: darkGray }, hoverinfo: "skip" });
    if (school[p.field] !== null) {
      traces.push({ type: "scatter", mode: "markers", xaxis: "x" + n, yaxis: "y" + n, x: [school[p.field]], y: [school.earnings], marker: star });
    }

    layout["xaxis" + n] = makeAxis("", { ...p.format, domain: xSpots[i], anchor: "y" + n });
    // same earnings scale on all four panels
    layout["yaxis" + n] = makeAxis(i % 2 === 0 ? "Earnings 10 Yrs After Enrolling" : "", {
      domain: ySpots[i], anchor: "x" + n, range: [15000, 175000], showgrid: true,
      tickvals: [50000, 100000, 150000], ticktext: ["$50k", "$100k", "$150k"],
    });
    layout.annotations.push({
      xref: "paper", yref: "paper", x: (xSpots[i][0] + xSpots[i][1]) / 2, y: ySpots[i][1] + 0.01, xanchor: "center", yanchor: "bottom",
      showarrow: false, font: { size: 15 }, text: p.title + " (r = " + fit.r.toFixed(2) + ")",
    });
  }
  Plotly.react("chart3", traces, layout, config);
}


// Figure 4: box plot of earnings by major
function drawFigure4() {
  // majors offered at 300+ schools, plus the selected major, lowest median at the bottom
  let majors = DATA.majors.filter(m => m.common || m.name === selectedMajor);
  majors.sort((a, b) => a.median - b.median);
  let labels = majors.map(m => (m.name === selectedMajor ? "<b>" + m.name + " (n=" + m.n + ")</b>" : m.name + " (n=" + m.n + ")"));

  // one box per major; whiskers go from the 10th to the 90th percentile
  let traces = majors.map((m, i) => ({
    type: "box", orientation: "h", y: [labels[i]],
    q1: [m.q1], median: [m.median], q3: [m.q3], lowerfence: [m.p10], upperfence: [m.p90],
    fillcolor: m.name === selectedMajor ? navy : gray, line: { color: m.name === selectedMajor ? "black" : "#555", width: 1.2 },
  }));

  let program = DATA.programs.find(p => p.school === selectedSchool && p.major === selectedMajor);
  let row = labels[majors.findIndex(m => m.name === selectedMajor)];
  traces.push({ type: "scatter", mode: "markers", x: [program.earnings], y: [row], marker: star, hovertemplate: selectedSchool + ": %{x:$,.0f}<extra></extra>" });

  let layout = makeLayout("Your Major Sets The Range, Your School Sets Where You Land", 160 + majors.length * 30);
  layout.showlegend = false;
  layout.xaxis = makeAxis("Median Earnings 5 Years After Graduating (One Value Per School)", { ...dollars, range: [20000, 180000], showgrid: true });
  layout.yaxis = { categoryorder: "array", categoryarray: labels, automargin: true };
  layout.annotations = [
    { x: program.earnings, y: row, text: "<b>" + selectedSchool + ": " + money(program.earnings) + "</b>", showarrow: false, xanchor: "left", yanchor: "top", xshift: 12, bgcolor: "white" },
    {
      xref: "paper", yref: "paper", x: 0.98, y: 0.03, xanchor: "right", yanchor: "bottom", showarrow: false, align: "right",
      bgcolor: "#E5E5E5", bordercolor: "#999", borderpad: 8,
      text: "Each box covers the middle 50% of<br>schools offering that major. The<br>line inside is the median school.<br>Whiskers run from the 10th to the<br>90th percentile of schools.",
    },
  ];
  Plotly.react("chart4", traces, layout, config);
}


// Figure 5: histogram of the selected major across schools
function drawFigure5() {
  let major = getMajor(selectedMajor);
  let others = DATA.programs.filter(p => p.major === selectedMajor && p.school !== selectedSchool).map(p => p.earnings);
  let mine = DATA.programs.find(p => p.school === selectedSchool && p.major === selectedMajor).earnings;
  let less = others.filter(e => e < mine);
  let more = others.filter(e => e >= mine);
  let bins = { size: 5000, start: Math.floor(Math.min(...others, mine) / 5000) * 5000 };

  // Plotly counts the schools in each $5,000 bin; the two groups are stacked
  let traces = [
    { type: "histogram", x: less, xbins: bins, name: "Schools earning less (" + less.length + ")", marker: { color: "#1E88E5", line: { color: "white", width: 1 } } },
    { type: "histogram", x: more, xbins: bins, name: "Schools earning the same or more (" + more.length + ")", marker: { color: gray, line: { color: "white", width: 1 } } },
  ];

  let share = others.length > 0 ? percent(less.length / others.length) : "0%";
  let layout = makeLayout(selectedSchool + " " + selectedMajor + " Graduates Out-Earn Those At " + share + " Of Schools (n=" + (others.length + 1) + ")", 460);
  layout.barmode = "stack";
  layout.xaxis = makeAxis("Median Earnings Of " + selectedMajor + " Graduates, 5 Years After Graduating", dollars);
  layout.yaxis = makeAxis("Number Of Schools", { showgrid: true });
  layout.legend = { x: 0.99, xanchor: "right", y: 0.99, bgcolor: "rgba(255,255,255,0.8)" };
  // vertical lines for the national median and the selected school
  layout.shapes = [
    { type: "line", x0: major.national_median, x1: major.national_median, yref: "paper", y0: 0, y1: 1, line: { color: darkGray, dash: "dash" },
      showlegend: true, name: "National median (" + money(major.national_median) + ")" },
    { type: "line", x0: mine, x1: mine, yref: "paper", y0: 0, y1: 1, line: { color: "black", width: 2.5 },
      showlegend: true, name: selectedSchool + " (" + money(mine) + ")" },
  ];
  Plotly.react("chart5", traces, layout, config);
}


// Figure 6: debt vs. earnings for the selected major
function drawFigure6() {
  let major = getMajor(selectedMajor);
  let programs = DATA.programs.filter(p => p.major === selectedMajor && p.debt !== null);
  let mine = programs.find(p => p.school === selectedSchool);
  let traces = [];

  for (let sector of sectors) {
    let group = programs.filter(p => p.sector === sector);
    traces.push({
      type: "scatter", mode: "markers", name: sector + " (n=" + group.length + ")",
      x: group.map(p => p.debt), y: group.map(p => p.earnings), text: group.map(p => p.school),
      marker: { color: sectorColors[sector], symbol: sectorMarkers[sector], size: 8, opacity: 0.6 },
      hovertemplate: "<b>%{text}</b><br>Debt: %{x:$,.0f}<br>Earnings: %{y:$,.0f}<extra></extra>",
    });
  }

  let title = "No Debt Data Reported For " + selectedMajor + " Programs";
  if (mine) {
    traces.push({ type: "scatter", mode: "markers", name: selectedSchool, x: [mine.debt], y: [mine.earnings], marker: star });
    title = selectedSchool + " " + selectedMajor + " Graduates Owe " + percent(mine.debt / mine.earnings) +
            " Of a Year's Earnings (Median School: " + percent(major.median_debt_ratio) + ")";
  } else if (programs.length > 0) {
    title = selectedMajor + " Graduates' Debt Is " + percent(major.median_debt_ratio) + " Of a Year's Earnings At The Median School";
  }

  let layout = makeLayout(title, 540);
  layout.xaxis = makeAxis("Median Federal Loan Debt At Graduation", dollars);
  layout.yaxis = makeAxis("Median Earnings 5 Years After Graduating", { ...dollars, showgrid: true });
  layout.legend = { title: { text: "Sector" }, x: 0.99, xanchor: "right", y: 0.99 };
  Plotly.react("chart6", traces, layout, config);
}


// The picker: state, school, and major dropdowns
const stateSelect = document.getElementById("state-select");
const schoolSelect = document.getElementById("school-select");
const majorSelect = document.getElementById("major-select");

// adds one <option> per item to a dropdown
function fillDropdown(dropdown, items) {
  dropdown.innerHTML = "";
  for (let item of items) {
    dropdown.add(new Option(item, item));
  }
}

let pickerSchools = DATA.schools.filter(s => s.in_picker);
fillDropdown(stateSelect, ["All"].concat([...new Set(pickerSchools.map(s => s.state))].sort()));

function drawEverything() {
  // schools in the chosen state (or all schools)
  let schools = pickerSchools.filter(s => stateSelect.value === "All" || s.state === stateSelect.value);
  if (!schools.some(s => s.name === selectedSchool)) selectedSchool = schools[0].name;
  fillDropdown(schoolSelect, schools.map(s => s.name));
  schoolSelect.value = selectedSchool;

  // majors offered at the selected school (keep the current major if the school has it)
  let majors = DATA.programs.filter(p => p.school === selectedSchool).map(p => p.major).sort();
  if (!majors.includes(selectedMajor)) selectedMajor = majors[0];
  fillDropdown(majorSelect, majors);
  majorSelect.value = selectedMajor;

  drawFigure1();
  drawFigure2();
  drawFigure3();
  drawFigure4();
  drawFigure5();
  drawFigure6();
}

stateSelect.addEventListener("change", drawEverything);
schoolSelect.addEventListener("change", () => { selectedSchool = schoolSelect.value; drawEverything(); });
majorSelect.addEventListener("change", () => { selectedMajor = majorSelect.value; drawEverything(); });

drawEverything();
