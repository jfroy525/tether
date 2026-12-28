// Plan limits in the sidebar: the 5-hour and weekly limits of your Claude subscription, for every chat. They come
// with each reply; limits.py asks Claude Code only at the start and after use elsewhere, since asking often is refused.
// Without a subscription there is nothing to show and the area stays hidden.
const Limits = (() => {
  const NEAR = 80;  // percent used from which a limit gets its warning dot
  let last = null, asking = null;
  const at = s => new Date(s * 1000);
  const clock = d => d.toLocaleTimeString("en-US", { hour: "numeric", minute: "2-digit" });
  const day = d => d.toDateString() === new Date().toDateString() ? clock(d) : `${d.toLocaleDateString("en-US", { weekday: "short" })} ${clock(d)}`;
  function left(s) {
    const m = Math.max(1, Math.round((s * 1000 - Date.now()) / 60000)), n = (k, w) => `in ${k} ${w}${k === 1 ? "" : "s"}`;
    return m < 60 ? `in ${m} min` : m < 48 * 60 ? n(Math.round(m / 60), "hour") : n(Math.round(m / 1440), "day");
  }
  const passed = r => !!r.resets && r.resets * 1000 <= Date.now();
  function row(r, long) {
    const over = passed(r), out = !over && r.used >= 100, tone = over ? "" : out ? " out" : r.used >= NEAR ? " near" : "";
    const when = !r.resets ? "" : over ? `Reset ${day(at(r.resets))}` : `${out ? "Out until" : "Resets"} ${day(at(r.resets))}${long ? `, ${left(r.resets)}` : ""}`;
    return `<span class="lim${tone}"><span class="n">${esc(r.name)}</span><span class="v">${over ? "" : r.used + "%"}</span>`
      + `<span class="track"><i style="width:${over ? 0 : r.used}%"></i></span>${when ? `<span class="w">${esc(when)}</span>` : ""}</span>`;
  }
  function draw() {
    const box = $("#limits"), show = !!(last?.on && last.rows.length);
    box.hidden = !show;
    if (!show) return close();
    const main = last.rows.filter(r => r.id === "five_hour" || r.id === "seven_day");
    const html = (main.length ? main : last.rows).map(r => row(r)).join("");
    if (box.dataset.html !== html) { box.dataset.html = html; box.innerHTML = html; }
    if (!$("#limits-pop").hidden) drawPop();
  }
  function drawPop() {
    const mins = Math.floor((Date.now() / 1000 - last.at) / 60);
    $("#limits-pop").innerHTML = last.rows.map(r => row(r, true)).join("")
      + `<div class="upd-at">${mins < 1 ? "Checked just now" : `Checked at ${esc(day(at(last.at)))}`}</div>`;
  }
  // maxAge: seconds the numbers may be old before Claude Code is asked again
  function ask(maxAge) {
    return asking ||= Promise.resolve(api().plan_limits(maxAge)).then(show, () => {}).finally(() => { asking = null; });
  }
  function show(r) { if (r && (!last || r.at >= last.at)) { last = r; draw(); } }
  const used = () => setTimeout(() => ask(300), 1500);  // a reply ended: only asks if no numbers came with it
  function close() {
    const p = $("#limits-pop");
    if (p.hidden) return false;
    p.hidden = true; $("#limits").setAttribute("aria-expanded", "false");
    return true;
  }
  function open() {
    const p = $("#limits-pop"), b = $("#limits").getBoundingClientRect();
    drawPop();
    p.style.left = `${Math.round(b.right + 12)}px`; p.style.bottom = `${Math.round(innerHeight - b.bottom)}px`;
    p.hidden = false; $("#limits").setAttribute("aria-expanded", "true");
    ask(120);
  }
  function init() {
    $("#limits").onclick = () => close() || open();
    document.addEventListener("mousedown", e => { if (!e.target.closest("#limits, #limits-pop")) close(); });
    addEventListener("resize", close);
    addEventListener("focus", () => ask(last?.on ? 300 : 60));  // back from signing in, or from claude.ai
    setInterval(() => {
      if (!last?.on) return;
      draw();
      if (last.rows.some(passed)) ask(60);
      else if ([...state.open.values()].some(S => S.status === "running")) ask(300);  // a long reply uses the limit as it goes
    }, 30000);
    setTimeout(() => ask(0), 1500);
  }
  return { init, used, show, close };
})();
