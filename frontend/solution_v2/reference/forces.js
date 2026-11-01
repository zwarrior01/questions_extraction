/* Isolated reference-page renderer. Existing tool families are never replaced. */
(function () {
  'use strict';
  const F = window.QXFigures;
  F.register('reference_forces', {
    title: 'Forces on a pulled block', subjects: ['Physics'],
    params: {step: {type: 'number'}, at: {type: 'number'}, scale: {type: 'number'}},
    parts: 'ground, block, F, Fx, Fy, N, mg, f, net, angle',
    validate: p => !Number.isInteger(p.step) || p.step < 0 || p.step > 4 ? ['step must be 0..4'] : ![1, 2].includes(p.scale) ? ['scale must be 1 or 2'] : !Number.isFinite(p.at) || p.at < 0 || p.at > 1 ? ['at must be 0..1'] : [],
    animate: {param: 'at', end: () => 1},
    render(p, id) {
      const k = p.scale, t = p.at, components = p.step === 1, final = p.step >= 3 || (p.step === 2 && t >= .67);
      const colors = {F: '#0869ee', Fx: '#0869ee', Fy: '#08b674', N: '#08a967', mg: '#e93b60', f: '#e93b60', net: '#0869ee', block: '#102d4f', angle: '#26364d'};
      const part = (key, content, opacity = 1) => `<g data-figpart="${id}:${key}" data-force="${key}" role="button" tabindex="0" aria-label="Highlight ${key}" opacity="${opacity}">${content}</g>`;
      const text = (x, y, s, color, size = 18) => `<text x="${x}" y="${y}" fill="${color}" font-size="${size}" font-family="Cambria,Georgia,serif" font-style="italic">${s}</text>`;
      const arrow = (key, x, y, ex, ey, label, lx, ly, opacity = 1) => {
        const a = Math.atan2(ey-y, ex-x), c = colors[key];
        if(p.step===0)opacity*=.25+.75*Math.min(1,Math.max(0,t*2-['F','N','mg','f'].indexOf(key)*.25));
        return part(key, `<path d="M${x} ${y} L${ex} ${ey}" stroke="transparent" stroke-width="24" fill="none" pointer-events="stroke"/><path d="M${x} ${y} L${ex} ${ey}" stroke="${c}" stroke-width="3.2" fill="none"/><path d="M${ex} ${ey} L${ex-12*Math.cos(a-.42)} ${ey-12*Math.sin(a-.42)} L${ex-12*Math.cos(a+.42)} ${ey-12*Math.sin(a+.42)} Z" fill="${c}"/>${text(lx, ly, label, c)}`, opacity);
      };
      const ox = 220, oy = 151, rise = 80, run = rise * Math.sqrt(3);
      let b = `<defs><linearGradient id="${id}-block" x2="0.7" y2="1"><stop stop-color="#bee8ff"/><stop offset="1" stop-color="#75b9ed"/></linearGradient><pattern id="${id}-hatch" width="9" height="9" patternUnits="userSpaceOnUse" patternTransform="rotate(45)"><path d="M0 0 V9" stroke="#b0b8c4" stroke-width="2"/></pattern></defs>`;
      b += `<g data-figpart="${id}:ground"><path d="M35 198 H415" stroke="#687585" stroke-width="2"/><rect x="35" y="199" width="380" height="10" fill="url(#${id}-hatch)"/></g>`;
      b += part('block', `<rect x="110" y="143" width="110" height="55" rx="7" fill="url(#${id}-block)" stroke="#173b58" stroke-width="1.6"/>${text(130, 177, `m = ${5*k} kg`, '#132c43', 19)}`);
      b += arrow('N', 165, 143, 165, 72, p.step >= 2 ? `N = ${39*k} N` : 'N', 131, 58);
      b += arrow('mg', 165, 199, 165, 244, 'mg', 152, 264);
      b += arrow('f', 110, 187, 58, 187, p.step >= 2 ? `f = ${7.8*k} N` : 'f', 43, 174);
      b += part('angle', `<path d="M220 151 H385" stroke="#8c96a4" stroke-dasharray="5 5" fill="none"/><path d="M263 151 A43 43 0 0 0 ${220+43*Math.cos(Math.PI/6)} ${151-43*.5}" stroke="#52617b" fill="none"/>${text(269, 141, 'θ = 30°', '#26364d', 17)}`);
      b += arrow('F', ox, oy, ox+run, oy-rise, `F = ${20*k} N`, 294, 54);
      if (components) {
        b += arrow('Fx', ox, oy, ox+run*Math.min(1,t*2), oy, `Fₓ ≈ ${(10*k*Math.sqrt(3)).toFixed(2)} N`, 251, 185, Math.min(1,t*4));
        b += arrow('Fy', ox, oy, ox, oy-rise*Math.min(1, Math.max(0,t-.2)/.6), `Fᵧ = ${10*k} N`, 202, 30, Math.min(1,t*3));
      }
      if (final) b += part('net', `<rect x="262" y="211" width="155" height="54" rx="10" fill="#edf4ff"/>${text(273, 230, `Fnet ≈ ${(k*(10*Math.sqrt(3)-7.8)).toFixed(2)} N`, '#0869ee', 16)}<path d="M280 248 H${290+100*t}" stroke="#0869ee" stroke-width="3"/><path d="M${290+100*t} 248 l-10 -6 v12 Z" fill="#0869ee"/>`);
      return `<svg xmlns="http://www.w3.org/2000/svg" data-fig="${id}" viewBox="0 0 450 283" role="group" aria-label="A block pulled at thirty degrees, with normal reaction upward, weight downward and friction leftward">${b}</svg>`;
    }
  });
})();
