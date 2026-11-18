function nuclear_scattering(p, labels, x) {
  const cx=175, cy=148, R=13;
  let o=`<rect x="20" y="22" width="310" height="244" rx="18" style="fill:var(--card);stroke:var(--muted);stroke-width:1.5"/><circle cx="${cx}" cy="${cy}" r="${R}" style="fill:var(--accent);stroke:var(--ink);stroke-width:2"/><circle cx="${cx}" cy="${cy}" r="83" style="fill:none;stroke:var(--muted);stroke-width:1;stroke-dasharray:3 5"/>`;
  // Like charges repel: close alpha paths curve away from the nucleus.
  o+=`<path d="M30 87 H322 M30 131 C115 131 140 132 157 120 C181 104 216 91 322 87 M30 198 C111 198 141 198 159 213 C178 229 202 239 236 244" style="fill:none;stroke:var(--blue);stroke-width:2.5"/><path d="M312 82 l10 5 -10 5 M312 82 l10 5 -10 5 M226 239 l10 5 -10 5" style="fill:none;stroke:var(--ink);stroke-width:2"/>`;
  o+=`<path d="M30 225 C103 225 139 226 157 240 C176 255 193 252 208 242 C224 231 226 216 216 205" style="fill:none;stroke:var(--accent);stroke-width:2.5"/><path d="M210 210 l6 -5 1 8" style="fill:none;stroke:var(--ink);stroke-width:2"/>`;
  o+=`<text x="${cx}" y="${cy+4}" text-anchor="middle" style="fill:var(--ink);font-size:11px">+</text><text x="32" y="51" style="fill:var(--muted);font-size:12px">α particles</text><text x="175" y="40" text-anchor="middle" style="fill:var(--muted);font-size:12px">Mostly empty atomic volume</text><path d="M178 45 L190 58" style="stroke:var(--muted);stroke-width:1"/><text x="31" y="283" style="fill:var(--ink);font-size:12px">Rare close approaches repel strongly; most pass straight.</text>`;
  return `<svg class="fig" viewBox="0 0 350 296" role="img" aria-label="Rutherford alpha scattering">${o}</svg>`;
}
