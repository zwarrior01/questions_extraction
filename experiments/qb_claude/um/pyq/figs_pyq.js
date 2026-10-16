// Redrawn figures for past-exam questions, drawn with the figure library to match the original readings.
// pyq-ja-2021-1-01: main scale 0.1 cm divisions, 10 VSD = 9 MSD; jaws closed: vernier zero left of main zero,
//   6th vernier division coincides (zero error -0.04 cm); sphere: observed 3.11 cm (true 3.15 cm).
// pyq-ja-2010-1-71: V(x) ~ alpha x^4 near the origin, flat at V0 for |x| >= X0 (qualitative sketch).
const r = x => Math.round(x * 1000) / 1000;
const V0 = 1.4, W = 1.05;
const curve = Array.from({ length: 81 }, (_, i) => { const x = -2.4 + 4.8 * i / 80; return [r(x), r(V0 * (1 - Math.exp(-((x / W) ** 4))))]; });
module.exports = {
    ja_2021_1_q01: { tool: 'panels', params: { columns: 2, letters: false, panels: [
        { tool: 'vernier_caliper', caption: 'left: no gap between the jaws', params: { reading: 0, n: 10, zero_error: -4, hints: false } },
        { tool: 'vernier_caliper', caption: 'right: sphere held between the jaws', params: { reading: 3.15, n: 10, zero_error: -4, hints: false, object: false } }] } },
    ja_2010_1_q71: { tool: 'vector_diagram', params: {
        lines: [{ from: [-2.6, 0], to: [2.6, 0], dashed: false, color: 'ink' }, { from: [0, -0.15], to: [0, 2.1], dashed: false, color: 'ink' },
                { from: [1.9, 0], to: [1.9, V0], dashed: false, color: 'ink' }, { from: [1.25, 0], to: [1.25, -0.12], dashed: false, color: 'ink' }],
        curves: [{ points: curve, color: 'ink' }],
        texts: [{ at: [0.12, 2.05], text: 'V(x)', anchor: 'start' }, { at: [2.55, -0.25], text: 'x' }, { at: [2.05, 0.7], text: 'V₀', anchor: 'start' },
                { at: [1.25, -0.3], text: 'X₀' }],
    } },
};
