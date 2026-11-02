/* NCERT Exemplar Units & Measurement — in-chat presentation in the app's WebView.
   All interactions are local and deterministic; no fetch, analytics, DB writes or player changes. */
(() => {
  "use strict";
  const $ = (id) => document.getElementById(id);
  const qp = new URLSearchParams(location.search);

  function tellHost(message) {
    try { if (parent && parent !== window) parent.postMessage(message, "*"); } catch (_) {}
    try { if (window.QXNotesHost && typeof window.QXNotesHost.postMessage === "function") window.QXNotesHost.postMessage(JSON.stringify(message)); } catch (_) {}
  }
  const q = qp.get("q");
  const validQuestions = new Set(Array.from({length:10},(_,i)=>"2."+(i+1)));
  const selected = validQuestions.has(q) ? q : null;
  if (selected) {
    document.querySelectorAll(".unit").forEach(el => { if (el.dataset.q !== selected) el.hidden = true; });
    document.querySelectorAll(".only-all").forEach(el=> { el.hidden = true; });
    document.title = "Question " + selected + " · Units and Measurement";
  }
  if (qp.get("embed") === "1") document.body.classList.add("embed");
  const toggle = $("theme-toggle");
  function refreshTheme() {
    const dark = document.documentElement.dataset.theme === "dark";
    toggle.textContent = dark ? "☀ Light" : "☾ Dark";
    toggle.setAttribute("aria-label", dark ? "Switch to light mode" : "Switch to dark mode");
  }
  toggle.addEventListener("click", () => {
    const next = document.documentElement.dataset.theme === "dark" ? "light" : "dark";
    document.documentElement.dataset.theme = next;
    try { localStorage.setItem("qx_theme", next); } catch (_) {}
    refreshTheme();
  });
  refreshTheme();

  // Question 2.4: the halfway case. Rounding at exactly 5 follows tie-to-even.
  document.querySelectorAll("[data-tie]").forEach(btn => btn.addEventListener("click", () => {
    const val = btn.dataset.tie;
    const first = val === "2.745";
    document.querySelectorAll("[data-tie]").forEach(b => b.setAttribute("aria-pressed", String(b===btn)));
    $("tie-lower").textContent = first ? "2.74" : "2.73";
    $("tie-upper").textContent = first ? "2.75" : "2.74";
    $("tie-centre").textContent = val;
    $("tie-explanation").textContent = first
      ? "The retained digit is 4 — already even."
      : "The retained digit is 3 — odd, so round to even 4.";
    $("tie-answer").textContent = val + " → 2.74";
  }));

  // Question 2.7: first-order worst-case uncertainty in A * B.
  const da=$("error-a"), db=$("error-b");
  const refreshErrors=() => {
    const a=Number(da.value), b=Number(db.value);
    const contributionA=0.10*a, contributionB=2.5*b;
    const sum=contributionA+contributionB;
    $("error-a-value").textContent = "±" + a.toFixed(2);
    $("error-b-value").textContent = "±" + b.toFixed(3);
    $("error-a-term").textContent = contributionA.toFixed(3) + " m";
    $("error-b-term").textContent = contributionB.toFixed(3) + " m";
    $("error-a-fill").style.width=(sum===0?0:100*contributionA/sum)+"%";
    $("error-b-fill").style.width=(sum===0?0:100*contributionB/sum)+"%";
    $("product-error").textContent="±"+sum.toFixed(3)+" m";
  };
  da.addEventListener("input",refreshErrors);
  db.addEventListener("input",refreshErrors);
  $("reset-errors").addEventListener("click", () => { da.value="0.5"; db.value="0.01"; refreshErrors(); });
  refreshErrors();

  // Question 2.8: redraw the rectangle and equal-area square from real dimensions.
  const a=$("side-a"), b=$("side-b");
  const refreshSquare=() => {
    const A=Number(a.value), B=Number(b.value);
    const side=Math.sqrt(A*B), error=side*.5*(.2/A+.2/B);
    $("side-a-value").textContent=A.toFixed(1)+" m";
    $("side-b-value").textContent=B.toFixed(1)+" m";
    $("rect-ab").setAttribute("width",64*A);
    $("rect-ab").setAttribute("height",64*B);
    $("square-ab").setAttribute("width",64*side);
    $("square-ab").setAttribute("height",64*side);
    $("rect-caption").setAttribute("x",30+32*A);
    $("rect-caption").setAttribute("y",39+64*B);
    $("rect-caption").textContent=(A*B).toFixed(2)+" m²";
    $("square-caption").setAttribute("x",218+32*side);
    $("square-caption").setAttribute("y",48+64*side);
    $("square-caption").textContent="√AB = "+side.toFixed(3)+" m";
    $("square-side").textContent=side.toFixed(4)+" m";
    $("square-error").textContent="±"+error.toFixed(4)+" m";
  };
  a.addEventListener("input",refreshSquare);
  b.addEventListener("input",refreshSquare);
  $("reset-square").addEventListener("click",()=>{ a.value="1";b.value="2";refreshSquare(); });
  refreshSquare();

  // Question 2.10: distance from a fixed reference of 5.00 cm.
  const pos=(n)=>35+(n-4.75)/.75*280;
  const refreshAccuracy=(n)=>{
    const x=pos(n), target=pos(5);
    $("reading-point").setAttribute("cx",x);
    $("reading-label").setAttribute("x",x);
    $("reading-label").textContent=String(n);
    $("distance-line").setAttribute("x1",Math.min(x,target));
    $("distance-line").setAttribute("x2",Math.max(x,target));
    $("absolute-distance").textContent=Math.abs(n-5).toFixed(3)+" cm";
    $("accuracy-note").textContent=n===4.9
      ? "Closest of the four measurements"
      : "Try another measurement to find the closest";
    document.querySelectorAll("[data-reading]").forEach(btn => btn.setAttribute("aria-pressed",String(Number(btn.dataset.reading)===n)));
  };
  document.querySelectorAll("[data-reading]").forEach(btn=>btn.addEventListener("click",()=>refreshAccuracy(Number(btn.dataset.reading))));
  refreshAccuracy(4.9);

  // Flutter WebView / parent iframe signaling: same host channel used by solution/player.js.
  const sendSize=()=>tellHost({type:"qx-solution:resize", id:selected||"exemplar-um", height:Math.ceil(document.documentElement.scrollHeight)});
  let scheduled=false;
  const queueSize=()=>{if(scheduled)return; scheduled=true; requestAnimationFrame(()=>{scheduled=false;sendSize();});};
  if (typeof ResizeObserver!=="undefined") new ResizeObserver(queueSize).observe(document.body);
  window.addEventListener("resize",queueSize);
  document.querySelectorAll("input").forEach(el=>el.addEventListener("input",queueSize));
  document.querySelectorAll("button").forEach(el=>el.addEventListener("click",queueSize));
  tellHost({type:"qx-solution:ready", id:selected||"exemplar-um", presentation:"exemplar-chat"});
  queueSize();
})();