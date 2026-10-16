// Figure specs for the Claude-authored Units and Measurement questions. Each figure is drawn from the
// question's own numbers (not from a book figure); `hints: false` so the student has to read the scales.
module.exports = {
    um07: { tool: 'panels', params: { columns: 4, letters: false, panels: [
        { tool: 'target_shots', caption: 'A', params: { kind: 'accurate', name: false, seed: 3 } },
        { tool: 'target_shots', caption: 'B', params: { kind: 'precise', name: false, seed: 5 } },
        { tool: 'target_shots', caption: 'C', params: { kind: 'neither', name: false, seed: 7 } },
        { tool: 'target_shots', caption: 'D', params: { kind: 'accurate_precise', name: false, seed: 2 } }] } },
    um09: { tool: 'panels', params: { columns: 1, letters: false, panels: [
        { tool: 'vernier_caliper', caption: '(i) jaws closed', params: { reading: 0, n: 20, zero_error: 3, hints: false } },
        { tool: 'vernier_caliper', caption: '(ii) rod between the jaws', params: { reading: 2.36, n: 20, zero_error: 3, hints: false } }] } },
    um10: { tool: 'panels', params: { columns: 1, letters: false, panels: [
        { tool: 'screw_gauge', caption: '(i) faces touching', params: { reading: 0, pitch: 0.5, n: 50, zero_error: -7, hints: false } },
        { tool: 'screw_gauge', caption: '(ii) wire in place', params: { reading: 1.87, pitch: 0.5, n: 50, zero_error: -7, hints: false } }] } },
    um12: { tool: 'wound_thread', params: { n: 32, L: 2.4, hints: false } },
    um20: { tool: 'parallax_reading', params: { value: 4.3, eye: 3, hints: false } },
};
Object.assign(module.exports, {
    t8_01: { tool: 'panels', params: { columns: 1, letters: false, panels: [
        { tool: 'vernier_caliper', caption: '(i) jaws closed', params: { reading: 0, n: 20, zero_error: -3, hints: false } },
        { tool: 'vernier_caliper', caption: '(ii) ball between the jaws', params: { reading: 1.735, n: 20, zero_error: -3, hints: false } }] } },
    t8_02: { tool: 'panels', params: { columns: 1, letters: false, panels: [
        { tool: 'screw_gauge', caption: '(i) faces touching', params: { reading: 0, pitch: 1, n: 100, zero_error: 3, hints: false } },
        { tool: 'screw_gauge', caption: '(ii) wire in place', params: { reading: 2.47, pitch: 1, n: 100, zero_error: 3, hints: false } }] } },
});
