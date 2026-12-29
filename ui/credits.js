// API credits: a chat can pay with a Claude Console API key instead of the subscription. The Pay with row in the model
// menu switches it, the sidebar shows what's been spent, and a line above the message box offers the switch when a plan
// limit is hit, and the way back when it resets or the credits run out. Nothing switches until you click.
// Without a saved key (Settings › API credits) none of it shows.
const Credits = (() => {
  let c = { key: false, spent: 0, month: 0, renews: 0, out: false };
  const gone = new Set();  // lines you closed: chat, kind and reset time
  const usd = v => "$" + (v > 0 && v < 10 ? v.toFixed(2) : Math.round(v).toLocaleString("en-US"));
  const date = s => new Date(s * 1000).toLocaleDateString("en-US", { month: "short", day: "numeric" });
  const plan = () => { const p = Limits.plan(); return p ? `${p} plan` : "Claude plan"; };
  const until = () => c.renews ? `until ${date(c.renews)}` : "for now";
  const name = on => on ? "API credits" : plan();
  const left = () => c.out ? `Credits used up ${until()}` : c.month ? `About ${usd(Math.max(0, c.month - c.spent))} of credits left` : `About ${usd(c.spent)} spent`;

  // the sidebar's row, under the plan's limits (limits.js draws them)
  function row() {
    if (!c.key) return "";
    const pct = c.month ? Math.min(100, c.spent / c.month * 100) : 0;
    const when = c.out ? `Out ${until()}` : c.renews ? `Renews ${date(c.renews)}` : "";
    return `<span class="lim${c.out ? " out" : ""}" title="Estimated from what Tether's chats used"><span class="n">API credits</span><span class="v">${c.month ? `${usd(c.spent)} of ${usd(c.month)}` : usd(c.spent)}</span>`
      + `<span class="track"><i style="width:${c.out ? 100 : pct}%"></i></span>${when ? `<span class="w">${esc(when)}</span>` : ""}</span>`;
  }
  // the model menu's row
  function menu(S) {
    if (!c.key || !S) return "";
    return `<div class="sep"></div><div class="hd">Pay with<span class="amt">${esc(left())}</span></div><div class="seg run-eff run-pay">`
      + `<button data-pay="" class="${S.pay ? "" : "on"}">${esc(plan())}</button><button data-pay="1" class="${S.pay ? "on" : ""}"${c.out && !S.pay ? " disabled" : ""}>API credits</button></div>`;
  }
  async function set(S, on, limit = "") {
    if (!!S.pay === on) return;
    const end = S.inner.lastElementChild, was = end?.payFrom !== undefined ? end : null, from = was ? was.payFrom : !!S.pay;
    const line = from === on ? `Back to ${name(on)}` : `Switched to ${name(on)} (was ${name(from)})`;
    const r = await api().set_pay(S.sid, on, line, !!was, limit);
    if (r?.error) return toast(r.error, "error");
    S.pay = on ? "credits" : ""; S.payLimit = on ? limit : "";
    was?.remove();
    add(S, switchLine(line)).payFrom = from;
    if (S.sid === state.active) syncComposer(S);
  }
  // the line above the message box: at most one, for the chat in front. A chat waiting for its limit to reset comes first
  let waits = {};
  const clock = s => new Date(s * 1000).toLocaleTimeString("en-US", { hour: "numeric", minute: "2-digit" });
  const after = (S, act) => Promise.resolve(api().after_limit(S.sid, act)).then(w => { if (w) { waits = w; sync(); } }, () => {});
  function offer(S) {
    const w = S && !S.pay && !["running", "starting"].includes(S.status) && waits[S.sid], pay = credit(S), name = w ? (w.name || "usage limit").replace(/^./, x => x.toUpperCase()) : "";
    if (!w) return pay;
    if (w.state === "stuck") return { id: `stuck:${w.at}`, dot: "out", text: w.why === "often" ? "Stopped after 3 automatic continues in a row." : `Couldn't continue after the ${w.name || "usage limit"} reset.`, go: "Try again", run: () => after(S, "again") };
    return { id: `wait:${w.at}`, dot: "", text: `${name} reached. Continues at ${clock(w.due)}.`, go: pay?.go || "", run: pay?.run, cancel: () => after(S, "cancel") };
  }
  function continuing(ev) {
    const S = state.open.get(ev.sid);
    if (!S) return openSession(ev.sid, ev.cwd, ev.title || (state.sessions || []).find(x => x.id === ev.sid)?.title || "", true).then(() => { renderSidebar(); }, () => {});  // its saved lines include this one
    if (ev.line) add(S, switchLine(ev.line));
  }
  function credit(S) {
    if (!c.key || !S) return null;
    const hit = Limits.hit(S.model);
    if (!S.pay) return hit && !c.out ? { id: `hit:${hit.name}:${hit.resets}`, dot: "", text: `You've hit your ${hit.name}.${hit.when ? ` It resets ${hit.when}.` : ""}`, go: "Use API credits", run: () => set(S, true, hit.name) } : null;
    if (c.out) return { id: `out:${c.renews}`, dot: "out", text: `Your API credits are used up ${until()}.`, go: `Go back to ${plan()}`, run: () => set(S, false) };
    return S.payLimit && !hit ? { id: "reset", dot: "ok", text: `Your ${S.payLimit} has reset.`, go: `Go back to ${plan()}`, run: () => set(S, false) } : null;
  }
  function sync() {
    const box = $("#pay-bar"), S = state.open.get(state.active), o = offer(S), key = o && `${S.sid}:${o.id}`;
    if (!o || gone.has(key)) { box.hidden = true; box.dataset.key = ""; return; }
    if (box.dataset.key !== key + o.text + o.go) {
      box.dataset.key = key + o.text + o.go;
      box.innerHTML = `<span class="d ${o.dot}"></span><span class="t">${esc(o.text)}</span>${o.go ? `<button class="btn small primary">${esc(o.go)}</button>` : ""}`
        + (o.cancel ? `<button class="btn small ghost">Cancel</button>` : `<button class="icb" title="Close" aria-label="Close"><svg class="i" viewBox="0 0 24 24"><path d="M7 7l10 10M17 7 7 17"/></svg></button>`);
    }
    const [go, no, x] = [".primary", ".ghost", ".icb"].map(q => box.querySelector(q));
    if (go) go.onclick = o.run;
    if (no) no.onclick = o.cancel;
    if (x) x.onclick = () => { gone.add(key); sync(); };
    box.hidden = false;
  }
  function show(next) {
    if (!next) return;
    c = next;
    if (!c.key) for (const S of state.open.values()) S.pay = S.payLimit = "";
    Limits.draw();
    const S = state.open.get(state.active);
    if (S) syncRun();
    sync();
  }

  // Settings › API credits. The key is saved or removed right away; the amount and day go with Save.
  const settings = (s, row) => `<section class="set-sec"><h3>API credits</h3>${row("API key", `<span class="upd-row pay-key"></span>`, "From a Claude Console account. It's kept in your Mac's keychain")}<p class="pay-said" hidden></p>`
    + row("Credits each month", `<span class="pay-num">$<input type="number" min="0" step="1" data-k="credits_month" value="${esc(s.credits_month ?? 100)}"></span>`)
    + row("Renews on day", `<input type="number" min="1" max="31" step="1" data-k="credits_day" value="${esc(s.credits_day || "")}" placeholder="1–31">`, "The day of the month your plan renews") + `</section>`;
  function wire(box) {
    const k = box.querySelector(".pay-key"), said = box.querySelector(".pay-said");
    const say = (t, bad) => { said.hidden = !t; said.textContent = t || ""; said.classList.toggle("bad", !!bad); };
    const busy = (b, t) => { k.querySelectorAll("button, input").forEach(x => x.disabled = true); b.textContent = t; say(""); };
    const done = async p => { const r = await p.catch(() => null) || { ok: false, text: "Something went wrong. Try again." }; if (r.credits) show(r.credits); return r; };
    function idle() {
      k.innerHTML = c.key ? `<span>Saved in your keychain</span><button class="btn ghost small" data-a="check">Check</button><button class="btn ghost small" data-a="remove">Remove</button>`
        : `<button class="btn small" data-a="add">Add key…</button>`;
      const on = (a, f) => { const b = k.querySelector(`[data-a=${a}]`); if (b) b.onclick = () => f(b); };
      on("add", () => { say(""); entry(); });
      on("check", async b => { busy(b, "Checking…"); const r = await done(api().credits_check()); idle(); say(r.text, !r.ok); });
      on("remove", async b => { busy(b, "Removing…"); await done(api().credits_remove()); idle(); say(""); });
    }
    function entry() {
      k.innerHTML = `<input type="password" placeholder="sk-ant-…" autocomplete="off" spellcheck="false" aria-label="API key"><button class="btn small primary">Check and save</button><button class="btn ghost small">Cancel</button>`;
      const i = k.querySelector("input"), [go, no] = k.querySelectorAll("button");
      i.focus();
      no.onclick = () => { say(""); idle(); };
      go.onclick = async () => {
        if (!i.value.trim()) return i.focus();
        busy(go, "Checking…");
        const r = await done(api().credits_save(i.value));
        if (r.ok) idle(); else { k.querySelectorAll("button, input").forEach(x => x.disabled = false); go.textContent = "Check and save"; i.select(); }
        say(r.text, !r.ok);
      };
      i.onkeydown = e => { if (e.key === "Enter") { e.preventDefault(); go.click(); } };
    }
    idle();
  }
  function init() { Promise.resolve(api().credits_state()).then(show, () => {}); Promise.resolve(api().after_limit()).then(wait, () => {}); }
  function wait(w) { waits = w || {}; sync(); }
  return { init, wait, continuing, show, sync, row, menu, set, settings, wire, get on() { return c.key; } };
})();
