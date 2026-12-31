// Keeps everything that moves while Claude works cheap to draw. Left alone, one pulsing dot makes a 120 Hz screen
// redraw 120 times a second for as long as a chat works. Here the endless animations (dots, shimmer, spinners and the
// characters) move 20 times a second instead, and hold still while another window covers this one (covers.py says so).
// Animations that end (replies landing, panels opening) are left alone and stay as smooth as the screen allows.
(() => {
  const GAP = 50;
  let held = false, timer = 0;
  const live = new Map(), waiting = new Set();  // CSS animation → its clock; canvas loops parked while held
  const clock = () => performance.now();
  function tick() {
    if (held || document.hidden) return;
    const now = clock();
    for (const [a, c] of live) {
      if (a.playState !== "paused" || !a.effect?.target?.isConnected) { live.delete(a); continue; }  // its element went, or it was restarted
      a.currentTime = c.from + now - c.at;
    }
    if (!live.size) { clearInterval(timer); timer = 0; }
  }
  document.addEventListener("animationstart", e => {
    for (const a of e.target.getAnimations?.({ subtree: true }) || []) {  // subtree: its ::before and ::after too
      if (live.has(a) || a.playState !== "running" || a.effect?.getTiming().iterations !== Infinity) continue;
      const from = a.currentTime || 0;
      a.pause(); live.set(a, { from, at: clock() });
    }
    if (live.size && !timer) timer = setInterval(tick, GAP);
  }, true);
  function hold(on) {
    if (held === !!on) return;
    held = !!on;
    if (!held) { tick(); const w = [...waiting]; waiting.clear(); w.forEach(f => f()); }
  }
  addEventListener("focus", () => hold(false));  // brought forward: move again at once, not at the next check
  window.Calm = {
    covered: hold,
    // A canvas loop's next frame. Returns a function that calls it off.
    next(frame) {
      let t = 0, raf = 0;
      const go = () => { t = setTimeout(() => { raf = requestAnimationFrame(frame); }, GAP - 8); };
      if (held) waiting.add(go); else go();
      return () => { waiting.delete(go); clearTimeout(t); cancelAnimationFrame(raf); };
    },
    get state() { return { held, live: live.size, waiting: waiting.size }; },
  };
})();
