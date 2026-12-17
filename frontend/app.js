/* The UI uses DOM nodes and textContent so API data is never parsed as markup. */
const MONTHS = ["Jan", "Feb", "Mar", "Apr", "May", "Jun", "Jul", "Aug", "Sep", "Oct", "Nov", "Dec"];
const SCENARIOS = [
  { label: "S1 · Summer clear", start: "Islamabad", goal: "Gilgit", month: 7, weather: "none", vehicle: "sedan" },
  { label: "S2 · Winter clear", start: "Islamabad", goal: "Gilgit", month: 1, weather: "none", vehicle: "sedan" },
  { label: "S3 · Rain + sedan", start: "Islamabad", goal: "Gilgit", month: 7, weather: "moderate", vehicle: "sedan" },
  { label: "S4 · Rain + 4×4", start: "Islamabad", goal: "Gilgit", month: 7, weather: "moderate", vehicle: "4x4" },
  { label: "S5 · Heavy rain", start: "Islamabad", goal: "Gilgit", month: 7, weather: "heavy", vehicle: "sedan" },
  { label: "S6 · Skardu winter", start: "Islamabad", goal: "Skardu", month: 12, weather: "moderate", vehicle: "4x4" },
  { label: "S7 · Shandur summer", start: "Islamabad", goal: "Gilgit", via: "Shandur Pass", month: 7, weather: "none", vehicle: "sedan" },
];
const RISK_ORDER = { low: 0, medium: 1, high: 2, closed: 3 };
const SVG_NS = "http://www.w3.org/2000/svg";
const elements = {
  form: document.getElementById("trip-form"),
  start: document.getElementById("start-city"),
  goal: document.getElementById("goal-city"),
  via: document.getElementById("via-city"),
  month: document.getElementById("month-select"),
  submit: document.getElementById("submit-button"),
  alert: document.getElementById("api-alert"),
  alertMessage: document.getElementById("api-alert-message"),
  results: document.getElementById("results-region"),
  emptySummary: document.getElementById("empty-summary"),
  routeSummary: document.getElementById("route-summary"),
  routeSteps: document.getElementById("route-steps"),
  noRoute: document.getElementById("no-route-message"),
  statsGrid: document.getElementById("stats-grid"),
  riskBadge: document.getElementById("worst-risk-badge"),
  map: document.getElementById("network-map"),
  mapFrame: document.getElementById("map-frame"),
  mapTooltip: document.getElementById("map-tooltip"),
  explanations: document.getElementById("explanations"),
  algorithmRows: document.getElementById("algorithm-rows"),
  rulesList: document.getElementById("rules-list"),
  scenarioChips: document.getElementById("scenario-chips"),
  regionIndex: document.getElementById("region-index"),
  themeToggle: document.getElementById("theme-toggle"),
};

let meta = null;
let currentPlan = null;
let requestInProgress = false;

function makeElement(tag, className, text) {
  const node = document.createElement(tag);
  if (className) node.className = className;
  if (text !== undefined) node.textContent = text;
  return node;
}

function makeSvg(tag, attributes) {
  const node = document.createElementNS(SVG_NS, tag);
  Object.entries(attributes).forEach(([name, value]) => node.setAttribute(name, String(value)));
  return node;
}

function showError(message) {
  elements.alertMessage.textContent = message;
  elements.alert.hidden = false;
}

function clearError() {
  elements.alert.hidden = true;
  elements.alertMessage.textContent = "";
}

function setLoading(loading) {
  requestInProgress = loading;
  elements.submit.disabled = loading || !meta;
  elements.submit.classList.toggle("is-loading", loading);
  elements.submit.querySelector(".button-label").textContent = loading ? "Finding route…" : "Find safest route";
  elements.results.setAttribute("aria-busy", String(loading));
}

function addOptions(select, cities, selectedName, includeNoPreference = false) {
  select.replaceChildren();
  if (includeNoPreference) {
    const option = document.createElement("option");
    option.value = "";
    option.textContent = "No preferred waypoint";
    select.append(option);
  }
  const groupedCities = new Map();
  cities.forEach((city) => {
    const groupName = city.group || "Destinations";
    if (!groupedCities.has(groupName)) groupedCities.set(groupName, []);
    groupedCities.get(groupName).push(city);
  });
  groupedCities.forEach((groupCities, groupName) => {
    const group = document.createElement("optgroup");
    group.label = groupName;
    groupCities.forEach((city) => {
      const option = document.createElement("option");
      option.value = city.name;
      option.textContent = city.name;
      group.append(option);
    });
    select.append(group);
  });
  select.value = selectedName || "";
  select.disabled = false;
}

function renderScenarios() {
  SCENARIOS.forEach((scenario) => {
    const button = makeElement("button", "scenario-chip", scenario.label);
    button.type = "button";
    button.addEventListener("click", () => {
      elements.start.value = scenario.start;
      elements.goal.value = scenario.goal;
      elements.via.value = scenario.via || "";
      elements.month.value = String(scenario.month);
      document.querySelector(`input[name="weather"][value="${scenario.weather}"]`).checked = true;
      document.querySelector(`input[name="vehicle"][value="${scenario.vehicle}"]`).checked = true;
      submitPlan();
    });
    elements.scenarioChips.append(button);
  });
}

function refreshWaypointOptions() {
  if (!meta) return;
  const currentWaypoint = elements.via.value;
  const candidates = meta.cities.filter((city) =>
    city.name !== elements.start.value && city.name !== elements.goal.value
  );
  const selectedWaypoint = candidates.some((city) => city.name === currentWaypoint) ? currentWaypoint : "";
  addOptions(elements.via, candidates, selectedWaypoint, true);
}

function renderRules() {
  elements.rulesList.replaceChildren();
  meta.rules.forEach((rule) => {
    const row = makeElement("div", "rule-item");
    row.append(makeElement("span", "rule-name", rule.name));
    row.append(makeElement("span", "rule-description", rule.description));
    row.append(makeRiskBadge(rule.level, rule.level.toUpperCase()));
    elements.rulesList.append(row);
  });
}

function renderRegionIndex() {
  const regionOrder = [
    "Western approach",
    "Chitral & Shandur",
    "Karakoram corridor",
    "Gilgit & Hunza",
    "Baltistan",
  ];
  const counts = new Map();
  meta.cities.forEach((city) => counts.set(city.group, (counts.get(city.group) || 0) + 1));
  elements.regionIndex.replaceChildren();
  elements.regionIndex.append(makeElement("span", "region-index-title", "Regions in this network"));
  regionOrder.forEach((region) => {
    const count = counts.get(region);
    if (!count) return;
    const tag = makeElement("span", "region-tag");
    tag.append(makeElement("strong", "", region));
    tag.append(makeElement("span", "region-count", String(count)));
    elements.regionIndex.append(tag);
  });
}

function makeRiskBadge(risk, label) {
  const badge = makeElement("span", `risk-badge risk-${risk}`, label || risk);
  return badge;
}

function readForm() {
  return {
    start: elements.start.value,
    goal: elements.goal.value,
    via: elements.via.value || null,
    month: Number(elements.month.value),
    weather: document.querySelector('input[name="weather"]:checked').value,
    vehicle: document.querySelector('input[name="vehicle"]:checked').value,
  };
}

async function submitPlan() {
  if (requestInProgress || !meta) return;
  clearError();
  setLoading(true);
  try {
    const response = await fetch("/api/plan", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify(readForm()),
    });
    const data = await response.json();
    if (!response.ok) throw new Error(data.error || "The route could not be planned.");
    currentPlan = data;
    renderPlan(data);
  } catch (error) {
    showError(error instanceof Error ? error.message : "The route could not be planned.");
  } finally {
    setLoading(false);
  }
}

function renderPlan(plan) {
  elements.emptySummary.hidden = true;
  elements.routeSummary.hidden = false;
  elements.routeSteps.replaceChildren();
  elements.noRoute.hidden = Boolean(plan.recommended);
  elements.statsGrid.hidden = !plan.recommended;

  if (plan.recommended) {
    plan.recommended.path.forEach((city, index) => {
      if (index > 0) {
        const chevron = makeSvg("svg", { viewBox: "0 0 16 16", class: "route-chevron", "aria-hidden": "true" });
        chevron.append(makeSvg("path", { d: "m6 3 5 5-5 5", fill: "none", stroke: "currentColor", "stroke-width": "1.6", "stroke-linecap": "round", "stroke-linejoin": "round" }));
        elements.routeSteps.append(chevron);
      }
      elements.routeSteps.append(makeElement("span", "route-city", city));
    });
    document.getElementById("stat-distance").textContent = String(plan.recommended.real_km);
    document.getElementById("stat-cost").textContent = String(plan.recommended.cost);
    document.getElementById("stat-expanded").textContent = String(plan.recommended.expanded);
    const pathEdges = new Set(plan.segments.filter((segment) => segment.on_route).map(edgeKey));
    const routeRisks = plan.segments.filter((segment) => pathEdges.has(edgeKey(segment))).map((segment) => segment.risk);
    const worstRisk = routeRisks.reduce((worst, risk) => RISK_ORDER[risk] > RISK_ORDER[worst] ? risk : worst, "low");
    elements.riskBadge.className = `risk-badge risk-${worstRisk}`;
    elements.riskBadge.textContent = `Route risk · ${worstRisk}`;
  } else {
    elements.riskBadge.className = "risk-badge risk-closed";
    elements.riskBadge.textContent = "No open route";
  }

  renderExplanations(plan.segments);
  renderAlgorithms(plan.algorithms);
  renderMap(plan);
}

function edgeKey(segment) {
  return [segment.a, segment.b].sort().join("|");
}

function renderExplanations(segments) {
  elements.explanations.replaceChildren();
  const risky = segments.filter((segment) => segment.risk !== "low");
  if (!risky.length) {
    elements.explanations.append(makeElement("p", "muted-copy", "All roads are low risk under these conditions; no risk rules fired."));
    return;
  }
  risky.forEach((segment) => {
    const item = makeElement("article", "explanation-item");
    item.append(makeRiskBadge(segment.risk, segment.risk.toUpperCase()));
    item.append(makeElement("p", "", segment.explanation));
    elements.explanations.append(item);
  });
}

function renderAlgorithms(algorithms) {
  elements.algorithmRows.replaceChildren();
  algorithms.forEach((algorithm) => {
    const row = makeElement("tr", algorithm.name === "A*" ? "astar-row" : "");
    const nameCell = makeElement("td", "", algorithm.name);
    const routeCell = makeElement("td", "route-cell", algorithm.path ? algorithm.path.join(" → ") : "No route");
    const distanceCell = makeElement("td", "number-cell", algorithm.real_km === null ? "—" : String(algorithm.real_km));
    const costCell = makeElement("td", "number-cell", algorithm.cost === null ? "—" : String(algorithm.cost));
    const expandedCell = makeElement("td", "number-cell", String(algorithm.expanded));
    const resultCell = document.createElement("td");
    resultCell.append(makeElement("span", `optimal-badge${algorithm.optimal ? "" : " not-optimal"}`, algorithm.optimal ? "Optimal" : "Not optimal"));
    row.append(nameCell, routeCell, distanceCell, costCell, expandedCell, resultCell);
    elements.algorithmRows.append(row);
  });
}

function coordinatesForCities(cities) {
  const width = 960;
  const height = 520;
  const padding = { x: 78, y: 58 };
  const longitudes = cities.map((city) => city.lon);
  const latitudes = cities.map((city) => city.lat);
  const minLon = Math.min(...longitudes);
  const maxLon = Math.max(...longitudes);
  const minLat = Math.min(...latitudes);
  const maxLat = Math.max(...latitudes);
  const lonSpan = maxLon - minLon || 1;
  const latSpan = maxLat - minLat || 1;
  const scale = Math.min((width - padding.x * 2) / lonSpan, (height - padding.y * 2) / latSpan);
  const drawnWidth = lonSpan * scale;
  const drawnHeight = latSpan * scale;
  const left = (width - drawnWidth) / 2;
  const top = (height - drawnHeight) / 2;
  const points = new Map();
  cities.forEach((city) => {
    points.set(city.name, {
      x: left + (city.lon - minLon) * scale,
      y: height - top - (city.lat - minLat) * scale,
    });
  });
  return points;
}

function mapDescriptionForSegment(segment) {
  const ruleText = segment.rules.length ? `Rules: ${segment.rules.join(", ")}.` : "No risk rules fired.";
  return `${segment.a} — ${segment.b}, ${segment.distance_km} km. Risk: ${segment.risk}. ${ruleText} ${segment.explanation}`;
}

function attachMapTooltip(node, text, point) {
  node.addEventListener("mouseenter", () => showMapTooltip(text));
  node.addEventListener("focus", () => showMapTooltip(text));
  node.addEventListener("mouseleave", hideMapTooltip);
  node.addEventListener("blur", hideMapTooltip);
  node.addEventListener("keydown", (event) => {
    if (event.key === "Escape") hideMapTooltip();
  });
  if (point) node.dataset.mapPoint = `${point.x},${point.y}`;
}

function showMapTooltip(text) {
  elements.mapTooltip.textContent = text;
  elements.mapTooltip.hidden = false;
}

function hideMapTooltip() {
  elements.mapTooltip.hidden = true;
}

function pickLabelPosition(point, name, placed) {
  const textWidth = Math.max(22, name.length * 7.2);
  const offsets = [
    [11, -9], [11, 16], [-11, -9], [-11, 16], [0, -18], [0, 25],
    [18, -25], [18, 31], [-18, -25], [-18, 31], [0, -36], [0, 43],
    [29, -9], [-29, -9], [29, 16], [-29, 16],
  ];
  for (const [dx, dy] of offsets) {
    const x = point.x + dx;
    const y = point.y + dy;
    const anchor = dx < 0 ? "end" : dx === 0 ? "middle" : "start";
    const left = anchor === "end" ? x - textWidth : anchor === "middle" ? x - textWidth / 2 : x;
    const box = { left: left - 3, right: left + textWidth + 3, top: y - 13, bottom: y + 4 };
    if (box.left < 4 || box.right > 956 || box.top < 4 || box.bottom > 516) continue;
    const collision = placed.some((other) =>
      box.left < other.right + 5 && box.right + 5 > other.left &&
      box.top < other.bottom + 4 && box.bottom + 4 > other.top
    );
    if (!collision) {
      placed.push(box);
      return { x, y, anchor };
    }
  }
  return null;
}

function renderMap(plan) {
  const cities = meta.cities;
  const points = coordinatesForCities(cities);
  const segmentRisks = new Map(plan ? plan.segments.map((segment) => [edgeKey(segment), segment]) : []);
  const routeEdges = new Set(plan ? plan.segments.filter((segment) => segment.on_route).map(edgeKey) : []);
  const start = plan ? plan.start : "";
  const goal = plan ? plan.goal : "";
  const layerRoads = makeSvg("g", { "aria-label": "Roads" });
  const layerRoute = makeSvg("g", { "aria-label": "Recommended route" });
  const layerCities = makeSvg("g", { "aria-label": "Cities" });

  meta.segments.forEach((road) => {
    const status = segmentRisks.get(edgeKey(road));
    const risk = status ? status.risk : "unassessed";
    const first = points.get(road.a);
    const second = points.get(road.b);
    const line = makeSvg("line", {
      x1: first.x, y1: first.y, x2: second.x, y2: second.y,
      class: `map-road risk-${risk}`, tabindex: "0", role: "img",
      "aria-label": status ? mapDescriptionForSegment(status) : `${road.a} to ${road.b}, ${road.distance_km} km, risk not assessed yet`,
    });
    const title = makeSvg("title", {});
    const source = road.source ? ` Data note: ${road.source}.` : "";
    title.textContent = status
      ? `${mapDescriptionForSegment(status)} Data note: ${status.source || road.source || "prototype estimate; not field-verified"}.`
      : `${road.a} — ${road.b}, ${road.distance_km} km. Risk not assessed yet.${source}`;
    line.append(title);
    attachMapTooltip(line, title.textContent);
    layerRoads.append(line);
  });

  if (plan && plan.recommended) {
    plan.recommended.path.slice(0, -1).forEach((city, index) => {
      const next = plan.recommended.path[index + 1];
      if (!routeEdges.has([city, next].sort().join("|"))) return;
      const first = points.get(city);
      const second = points.get(next);
      layerRoute.append(makeSvg("line", { x1: first.x, y1: first.y, x2: second.x, y2: second.y, class: "map-route" }));
    });
  }

  const placedLabels = [];
  const routeCities = new Set(plan && plan.recommended ? plan.recommended.path : []);
  const labelOrder = [...cities].sort((first, second) => {
    const firstPriority = first.name === start || first.name === goal ? 2 : routeCities.has(first.name) ? 1 : 0;
    const secondPriority = second.name === start || second.name === goal ? 2 : routeCities.has(second.name) ? 1 : 0;
    return secondPriority - firstPriority;
  });
  labelOrder.forEach((city) => {
    const point = points.get(city.name);
    const isStart = city.name === start;
    const isGoal = city.name === goal;
    const group = makeSvg("g", {
      class: "map-city-group", tabindex: "0", role: "img",
      "aria-label": `${city.name}${isStart ? ", start city" : ""}${isGoal ? ", destination" : ""}. Latitude ${city.lat}, longitude ${city.lon}.`,
    });
    const title = makeSvg("title", {});
    title.textContent = `${city.name}${isStart ? " · Start" : ""}${isGoal ? " · Destination" : ""} (${city.lat}, ${city.lon})`;
    group.append(title);
    if (isStart || isGoal) group.append(makeSvg("circle", { cx: point.x, cy: point.y, r: 12, class: "map-city-halo" }));
    group.append(makeSvg("circle", { cx: point.x, cy: point.y, r: isStart || isGoal ? 5 : 3.5, class: `map-city-dot${isStart || isGoal ? " is-start" : ""}${isGoal ? " is-goal" : ""}` }));
    const labelPosition = pickLabelPosition(point, city.name, placedLabels);
    if (labelPosition) {
      const label = makeSvg("text", {
        x: labelPosition.x, y: labelPosition.y,
        class: `map-city-label${isStart || isGoal ? " is-endpoint" : ""}`,
        "text-anchor": labelPosition.anchor,
      });
      label.textContent = `${city.name}${isStart ? " · Start" : ""}${isGoal ? " · Destination" : ""}`;
      group.append(label);
    }
    attachMapTooltip(group, title.textContent, point);
    layerCities.append(group);
  });

  elements.map.replaceChildren(layerRoads, layerRoute, layerCities);
  elements.map.setAttribute("aria-label", plan ? `Road risk map for ${start} to ${goal}` : "Road network. Plan a trip to assess road risks.");
}

function setTheme() {
  let savedTheme = null;
  try {
    savedTheme = localStorage.getItem("mountain-route-theme");
  } catch (error) {
    // Theme storage is optional; the operating-system preference still applies.
  }
  if (savedTheme === "light" || savedTheme === "dark") {
    document.documentElement.dataset.theme = savedTheme;
  }
  const activeTheme = document.documentElement.dataset.theme ||
    (window.matchMedia("(prefers-color-scheme: dark)").matches ? "dark" : "light");
  elements.themeToggle.setAttribute("aria-label", `Switch to ${activeTheme === "dark" ? "light" : "dark"} theme`);
}

function toggleTheme() {
  const current = document.documentElement.dataset.theme ||
    (window.matchMedia("(prefers-color-scheme: dark)").matches ? "dark" : "light");
  const next = current === "dark" ? "light" : "dark";
  document.documentElement.dataset.theme = next;
  elements.themeToggle.setAttribute("aria-label", `Switch to ${next === "dark" ? "light" : "dark"} theme`);
  try {
    localStorage.setItem("mountain-route-theme", next);
  } catch (error) {
    // Keep the selected theme for this page even when storage is unavailable.
  }
}

async function loadMeta() {
  try {
    const response = await fetch("/api/meta");
    const data = await response.json();
    if (!response.ok) throw new Error(data.error || "Route data could not be loaded.");
    meta = data;
    addOptions(elements.start, data.cities, "Islamabad");
    addOptions(elements.goal, data.cities, "Gilgit");
    refreshWaypointOptions();
    elements.submit.disabled = false;
    renderRules();
    renderRegionIndex();
    renderScenarios();
    renderMap(null);
  } catch (error) {
    showError(error instanceof Error ? error.message : "Route data could not be loaded.");
    elements.start.disabled = true;
    elements.goal.disabled = true;
    elements.submit.disabled = true;
  }
}

elements.form.addEventListener("submit", (event) => {
  event.preventDefault();
  submitPlan();
});
elements.start.addEventListener("change", refreshWaypointOptions);
elements.goal.addEventListener("change", refreshWaypointOptions);
document.getElementById("alert-dismiss").addEventListener("click", clearError);
elements.themeToggle.addEventListener("click", toggleTheme);
setTheme();
loadMeta();
