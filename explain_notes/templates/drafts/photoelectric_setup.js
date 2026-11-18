function photoelectric_setup(p, labels, x) {
  const mode=p.wavelength!==undefined;
  let o=`<rect x="40" y="103" width="40" height="92" rx="3" style="fill:var(--muted);stroke:var(--ink);stroke-width:2"/><rect x="276" y="78" width="13" height="145" style="fill:var(--blue);stroke:var(--ink);stroke-width:2"/><text x="60" y="214" text-anchor="middle" style="fill:var(--ink);font-size:12px">${esc(labels?.metal||'metal')}</text><text x="282" y="240" text-anchor="middle" style="fill:var(--muted);font-size:12px">${esc(labels?.collector||'collector')}</text>`;
  // Incoming photon arrows point toward and terminate at the photosensitive surface.
  [0,1,2].forEach(i=>{const yy=121+i*24; o+=`<line x1="153" y1="${yy}" x2="83" y2="${yy}" style="stroke:var(--accent);stroke-width:2"/><path d="M90 ${yy-5} l-8 5 8 5" style="fill:none;stroke:var(--accent);stroke-width:2"/>`;});
  o+=`<text x="119" y="108" text-anchor="middle" style="fill:var(--accent);font-size:12px">${mode?'hc/λ':'hν'}</text><text x="81" y="91" style="fill:var(--ink);font-size:12px">${esc(labels?.photons||'Incident photons')}</text>`;
  if(mode) {
    // One-photon energy budget: photon energy pays Φ and the remainder is Kmax.
    o+=`<text x="121" y="151" style="fill:var(--muted);font-size:12px">Photon energy</text><rect x="121" y="158" width="138" height="15" rx="3" style="fill:var(--card);stroke:var(--muted);stroke-width:1"/><rect x="122" y="159" width="73" height="13" style="fill:var(--accent)"/><rect x="195" y="159" width="63" height="13" style="fill:var(--green)"/><text x="158" y="190" text-anchor="middle" style="fill:var(--accent);font-size:12px">Φ escape cost</text><text x="227" y="190" text-anchor="middle" style="fill:var(--green);font-size:12px">Kmax</text><text x="190" y="209" text-anchor="middle" style="fill:var(--ink);font-size:12px">hc/λ = Φ + Kmax</text>`;
    // Fastest photoelectron curves in the perpendicular magnetic field.
    o+=`<path d="M82 113 C130 113 166 118 194 131 C220 143 237 151 251 151" style="fill:none;stroke:var(--green);stroke-width:2.2"/><path d="M246 147 l7 4 -7 4" style="fill:none;stroke:var(--green);stroke-width:2"/><text x="205" y="119" style="fill:var(--green);font-size:11px">fast e⁻ bends</text><text x="201" y="65" style="fill:var(--muted);font-size:12px">B ⊙</text><text x="40" y="257" style="fill:var(--muted);font-size:12px">Magnetic field curves emitted electrons</text>`;
  } else {
    // This use illustrates below-threshold illumination: photons arrive, no electrons escape.
    o+=`<line x1="83" y1="229" x2="307" y2="229" style="stroke:var(--ink);stroke-width:1.5"/><text x="195" y="250" text-anchor="middle" style="fill:var(--muted);font-size:12px">Below threshold: hν &lt; Φ — no electrons emitted</text><text x="81" y="274" style="fill:var(--muted);font-size:12px">Increasing intensity adds photons, not energy per photon.</text>`;
  }
  return `<svg class="fig" viewBox="0 0 350 290" role="img" aria-label="Photoelectric effect ${mode?'energy budget':'below threshold'}">${o}</svg>`;
}
