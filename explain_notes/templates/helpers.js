const esc = (s) => String(s ?? "").replace(/[&<>"]/g, (c) => ({ "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;" }[c]));
const md = (s) => esc(s).replace(/\*\*(.+?)\*\*/g, "<b>$1</b>");
function fn(expr) {
  const src = String(expr).replace(/\^/g, "**");
  if (!/^[0-9x+\-*/().\s,a-z]*$/i.test(src) || /[a-wyz]{2,}(?!\()/i.test(src.replace(/sqrt|sin|cos|tan|log|exp|pi|abs/g, ""))) return () => NaN;
  try { return new Function("x", "const {sqrt,sin,cos,tan,log,exp,abs,PI:pi}=Math; return (" + src + ");"); } catch { return () => NaN; }
}
const num = (v, x) => (typeof v === "number" ? v : fn(v)(x));
const f2 = (v) => (Math.round(v * 1000) / 1000).toString();

