// Browser side of the practice Financial App.
let token = sessionStorage.getItem("token");
let me = null;
let selected = "BBCA";
let rangeDays = 30;
const history = {}; // symbol -> [{day, price}]
const COLORS = { BBCA: "#0b5cad", BBRI: "#00529c", TLKM: "#e11d48" };

const $ = (sel) => document.querySelector(sel);
const form = (el) => Object.fromEntries(new FormData(el));
const idr = (n) => "IDR " + Number(n).toLocaleString("en-US");
const el = (tag, cls, text) => {
  const e = document.createElement(tag);
  if (cls) e.className = cls;
  if (text != null) e.textContent = text;
  return e;
};

async function api(method, path, body) {
  const res = await fetch(path, {
    method,
    headers: { "Content-Type": "application/json", ...(token && { Authorization: "Bearer " + token }) },
    body: body && JSON.stringify(body),
  });
  return { status: res.status, body: await res.json() };
}

// Shows what the server said when something fails, exactly as it was sent.
function notice(title, text) {
  $("#notice-title").textContent = title;
  $("#notice-text").textContent = text;
  $("#notice").hidden = false;
}
$("#notice-close").onclick = () => ($("#notice").hidden = true);

function change(rows) {
  if (!rows || rows.length < 2) return { diff: 0, pct: 0 };
  const prev = rows.at(-2).price, last = rows.at(-1).price;
  return { diff: last - prev, pct: ((last - prev) / prev) * 100 };
}
const changeText = (c) => `${c.diff >= 0 ? "+" : ""}${c.diff.toLocaleString("en-US")} (${c.pct >= 0 ? "+" : ""}${c.pct.toFixed(2)}%)`;

function logo(symbol) {
  const b = el("span", "lg", symbol.slice(0, 4));
  b.style.background = COLORS[symbol] || "#475569";
  return b;
}

function sparkline(rows, up) {
  const ns = "http://www.w3.org/2000/svg";
  const svg = document.createElementNS(ns, "svg");
  svg.setAttribute("viewBox", "0 0 70 28");
  svg.setAttribute("class", "spark");
  svg.setAttribute("aria-hidden", "true");
  const pts = rows.slice(-14).map((r) => r.price);
  const lo = Math.min(...pts), hi = Math.max(...pts) || 1;
  const d = pts.map((p, i) => `${(i / (pts.length - 1)) * 70},${26 - ((p - lo) / (hi - lo || 1)) * 24}`).join(" ");
  const line = document.createElementNS(ns, "polyline");
  line.setAttribute("points", d);
  line.setAttribute("fill", "none");
  line.setAttribute("stroke", up ? "var(--up)" : "var(--down)");
  line.setAttribute("stroke-width", "1.8");
  svg.append(line);
  return svg;
}

function stockRow(p, extra) {
  const rows = history[p.symbol] || [];
  const c = change(rows);
  const li = el("li", "row" + (p.symbol === selected ? " on" : ""));
  li.tabIndex = 0;
  li.onclick = () => select(p.symbol);
  li.onkeydown = (e) => e.key === "Enter" && select(p.symbol);
  const name = el("div");
  name.append(el("span", "sym", p.symbol), el("span", "nm", p.name));
  const px = el("div", "px", idr(p.price).replace("IDR ", ""));
  px.append(el("small", c.diff >= 0 ? "up" : "down", `${c.pct >= 0 ? "+" : ""}${c.pct.toFixed(2)}%`));
  li.append(logo(p.symbol), name, sparkline(rows, c.diff >= 0), px);
  if (extra) li.append(extra);
  return li;
}

let prices = [];
async function loadMarket() {
  const r = await api("GET", "/api/prices");
  prices = r.body.prices;
  await Promise.all(prices.map(async (p) => {
    const h = await api("GET", "/api/history?symbol=" + p.symbol);
    if (h.status === 200) history[p.symbol] = h.body.rows;
  }));
  $("#market").replaceChildren(...prices.map((p) => stockRow(p)));
}

async function select(symbol) {
  const r = await api("GET", "/api/price?symbol=" + encodeURIComponent(symbol));
  if (r.status !== 200) return notice(`Couldn’t load ${symbol.toUpperCase()} (error ${r.status})`, r.body.message);
  $("#notice").hidden = true;
  selected = r.body.symbol;
  const rows = history[selected] || [];
  const c = change(rows);
  $("#d-logo").replaceWith(Object.assign(logo(selected), { id: "d-logo", className: "badge-logo" }));
  $("#d-symbol").textContent = selected;
  $("#d-name").textContent = r.body.name;
  $("#d-price").textContent = idr(r.body.price);
  $("#d-change").textContent = changeText(c) + " today";
  $("#d-change").className = "chip " + (c.diff >= 0 ? "up" : "down");
  $("#d-hover").textContent = "Last update " + r.body.updated;
  $("#d-watch").hidden = !me;
  drawChart();
  document.querySelectorAll(".row").forEach((li) => li.classList.toggle("on", li.querySelector(".sym")?.textContent === selected));
}

function drawChart() {
  const svg = $("#chart");
  const rows = (history[selected] || []).slice(-rangeDays);
  if (rows.length < 2) return svg.replaceChildren();
  const W = 800, H = 260, pad = 12;
  const ps = rows.map((r) => r.price);
  const lo = Math.min(...ps), hi = Math.max(...ps);
  const x = (i) => (i / (rows.length - 1)) * W;
  const y = (p) => pad + (1 - (p - lo) / (hi - lo || 1)) * (H - pad * 2);
  const up = ps.at(-1) >= ps[0];
  const color = up ? "#16a34a" : "#dc2626";
  const path = rows.map((r, i) => `${i ? "L" : "M"}${x(i)},${y(r.price)}`).join("");
  svg.innerHTML = `
    <defs><linearGradient id="fill" x1="0" x2="0" y1="0" y2="1">
      <stop offset="0" stop-color="${color}" stop-opacity=".22"/><stop offset="1" stop-color="${color}" stop-opacity="0"/>
    </linearGradient></defs>
    ${[0.25, 0.5, 0.75].map((f) => `<line class="grid" x1="0" x2="${W}" y1="${H * f}" y2="${H * f}"/>`).join("")}
    <path d="${path}L${W},${H}L0,${H}Z" fill="url(#fill)"/>
    <path class="line" d="${path}" stroke="${color}"/>
    <line class="cross" id="cross" y1="0" y2="${H}" visibility="hidden"/>
    <circle id="dot" r="5" fill="${color}" stroke="#fff" stroke-width="2" visibility="hidden"/>`;
  svg.onmousemove = (e) => {
    const box = svg.getBoundingClientRect();
    const i = Math.round(((e.clientX - box.left) / box.width) * (rows.length - 1));
    const r = rows[Math.max(0, Math.min(rows.length - 1, i))];
    const cx = x(rows.indexOf(r));
    $("#cross").setAttribute("x1", cx); $("#cross").setAttribute("x2", cx);
    $("#dot").setAttribute("cx", cx); $("#dot").setAttribute("cy", y(r.price));
    $("#cross").setAttribute("visibility", "visible"); $("#dot").setAttribute("visibility", "visible");
    $("#d-hover").textContent = `${r.day} · ${idr(r.price)}`;
  };
  svg.onmouseleave = () => {
    $("#cross").setAttribute("visibility", "hidden"); $("#dot").setAttribute("visibility", "hidden");
    const p = prices.find((q) => q.symbol === selected);
    $("#d-hover").textContent = "Last update " + (p ? p.updated : "—");
  };
}

document.querySelectorAll("#ranges button").forEach((b) => (b.onclick = () => {
  rangeDays = Number(b.dataset.days);
  document.querySelectorAll("#ranges button").forEach((o) => o.classList.toggle("on", o === b));
  drawChart();
}));

async function loadWatchlist() {
  if (!me) return;
  const r = await api("GET", "/api/watchlist");
  const items = r.body.items || [];
  $("#watch-empty").hidden = items.length > 0;
  $("#watchlist").replaceChildren(...items.map((i) => {
    const rm = el("button", "icon-btn rm", "×");
    rm.type = "button";
    rm.setAttribute("aria-label", "Remove " + i.symbol);
    rm.onclick = async (e) => {
      e.stopPropagation();
      await api("POST", "/api/watchlist/remove", { id: i.id });
      loadWatchlist();
    };
    return stockRow({ ...i, updated: "" }, rm);
  }));
}

function clearPrivate() {
  $("#report-out").replaceChildren();
  $("#settings-out").textContent = "";
  $("#watchlist").replaceChildren();
}

function render() {
  $("#open-sign-in").hidden = !!me;
  $("#who").hidden = !me;
  if (me) {
    $("#who-name").textContent = me.username;
    $("#who-role").textContent = me.role;
    $("#who .avatar").dataset.i = me.username[0].toUpperCase();
  }
  document.querySelectorAll("[data-signed-in]").forEach((s) => (s.hidden = !me));
  // Only admins see the settings box.
  document.querySelectorAll("[data-admin]").forEach((s) => (s.hidden = !me || me.role !== "admin"));
  $("#d-watch").hidden = !me;
}

async function refreshMe() {
  const r = token ? await api("GET", "/api/me") : { status: 401 };
  me = r.status === 200 ? r.body : null;
  if (!me) { token = null; sessionStorage.removeItem("token"); }
  clearPrivate();
  render();
  loadWatchlist();
}

// Sign in / out
const dlg = $("#sign-in-dialog");
$("#open-sign-in").onclick = () => { $("#sign-in-error").textContent = ""; dlg.showModal(); };
$("#sign-in-cancel").onclick = () => dlg.close();
$("#sign-in").onsubmit = async (e) => {
  e.preventDefault();
  const r = await api("POST", "/api/sign-in", form(e.target));
  if (r.status !== 200) return ($("#sign-in-error").textContent = r.body.message);
  token = r.body.token;
  sessionStorage.setItem("token", token);
  dlg.close();
  refreshMe();
};
$("#sign-out").onclick = async () => {
  await api("POST", "/api/sign-out");
  token = null;
  sessionStorage.removeItem("token");
  refreshMe();
};

$("#lookup").onsubmit = (e) => {
  e.preventDefault();
  const s = form(e.target).symbol.trim();
  if (s) select(s);
};

async function addToWatchlist(symbol) {
  const r = await api("POST", "/api/watchlist", { symbol });
  if (r.status >= 400) notice("Couldn’t add to watchlist", r.body.message);
  loadWatchlist();
}
$("#watch-add").onsubmit = (e) => {
  e.preventDefault();
  addToWatchlist(form(e.target).symbol);
  e.target.reset();
};
$("#d-watch").onclick = () => addToWatchlist(selected);

$("#report").onsubmit = async (e) => {
  e.preventDefault();
  const r = await api("GET", "/api/report?" + new URLSearchParams(form(e.target)));
  const out = $("#report-out");
  if (r.status !== 200) {
    out.replaceChildren(el("p", "status bad", r.body.message));
    return;
  }
  const rows = r.body.rows;
  const ps = rows.map((x) => x.price);
  const summary = el("div", "rep-summary");
  for (const [k, v] of [
    ["Days", r.body.days],
    ["Low", ps.length ? idr(Math.min(...ps)) : "—"],
    ["High", ps.length ? idr(Math.max(...ps)) : "—"],
  ]) {
    const d = el("div");
    d.append(el("small", null, k), el("b", null, String(v)));
    summary.append(d);
  }
  const table = el("table", "rep-table");
  const head = el("tr");
  head.append(el("th", null, "Date"), el("th", null, "Close"));
  table.append(head);
  for (const x of rows) {
    const tr = el("tr");
    tr.append(el("td", null, x.day), el("td", null, idr(x.price)));
    table.append(tr);
  }
  const scroll = el("div", "rep-scroll");
  scroll.append(table);
  out.replaceChildren(summary, rows.length ? scroll : el("p", "empty", "No prices in this date range."));
};

$("#settings").onsubmit = async (e) => {
  e.preventDefault();
  const r = await api("POST", "/api/settings", form(e.target));
  const s = $("#settings-out");
  s.textContent = r.body.message;
  s.className = "status " + (r.status === 200 ? "ok" : "bad");
};

loadMarket().then(() => select(selected));
refreshMe();
