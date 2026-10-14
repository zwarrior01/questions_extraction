// Throwaway probe (Exp 3, Stage 1): what do the LOM figure tools COMPUTE, and do the numbers agree with hand physics?
// Read-only. node probe_figures.js
const path = require('path');
const NOTES = path.resolve(__dirname, '../../../../../../../frontend/notes');
const F = require(path.join(NOTES, 'figures.js'));
require(path.join(NOTES, 'figures-phys.js'));
const r = (tool, p) => { try { return F.compute(tool, p); } catch (e) { return { ERROR: e.message }; } };
const rad = d => d * Math.PI / 180;
const show = (label, got, hand) => console.log(`${label}\n   tool: ${JSON.stringify(got).slice(0, 420)}\n   hand: ${hand}`);

// 1. free_body: 4 kg block on a 30 deg rough incline, mu_k 0.25, sliding down; forces given by the CALLER
{
    const m = 4, g = 10, th = 30, mu = 0.25, N = m * g * Math.cos(rad(th)), f = mu * N;
    const got = r('free_body', { mass: m, surface: { angle: th }, forces: [{ label: 'mg', mag: m * g, dir: 'down' }, { label: 'N', mag: N, dir: 'normal' }, { label: 'f', mag: f, dir: 'up_slope' }] });
    show('free_body incline (caller supplies N and f)', got, `a along slope = g(sin - mu cos) = ${(g * (Math.sin(rad(th)) - mu * Math.cos(rad(th)))).toFixed(4)} down the slope (negative = down for a slope rising right)`);
}
// 2. free_body: does it find unknown forces (e.g. tension in equilibrium)? Give T with no mag.
{
    const got = r('free_body', { forces: [{ label: 'mg', mag: 50, dir: 'down' }, { label: 'T', dir: 'up', unknown: true }] });
    show('free_body with an unknown force', got, 'T = 50 N if the tool solved equilibrium');
}
// 3. pulley_blocks: 3 kg on rough table mu_k 0.2, 2 kg hanging
show('pulley_blocks table', r('pulley_blocks', { m1: 3, m2: 2, mu_k: 0.2, g: 10 }), 'a = 2.8, T = 14.4');
// 3b. pulley_blocks that should NOT move: 5 kg on table mu 0.5, 2 kg hanging (static question: is mu_k used for static?)
show('pulley_blocks stuck', r('pulley_blocks', { m1: 5, m2: 2, mu_k: 0.5, g: 10 }), 'mg_hang 20 < mu*m1*g 25: at rest, friction = 20 N (static), T = 20');
// 3c. Atwood mode
show('pulley_blocks atwood', r('pulley_blocks', { m1: 3, m2: 5, g: 10, mode: 'atwood' }), 'a = 2.5, T = 37.5');
// 4. lift_scale
show('lift_scale up 2', r('lift_scale', { m: 60, a: 2, g: 10 }), 'N = 720');
show('lift_scale free fall', r('lift_scale', { m: 60, a: -10, g: 10 }), 'N = 0');
// 5. banked_road
show('banked_road level', r('banked_road', { mode: 'level', mu_s: 0.4, R: 50, g: 10 }), 'v_max = sqrt(mu R g) = ' + Math.sqrt(0.4 * 50 * 10).toFixed(4));
show('banked_road banked', r('banked_road', { mode: 'banked', theta: 15, mu_s: 0.2, R: 100, g: 10 }),
    'v_max = ' + Math.sqrt(100 * 10 * (Math.tan(rad(15)) + 0.2) / (1 - 0.2 * Math.tan(rad(15)))).toFixed(4) + ', v_opt = ' + Math.sqrt(1000 * Math.tan(rad(15))).toFixed(4));
// 6. vertical_circle
show('vertical_circle', r('vertical_circle', { L: 1, v0: 7, m: 0.5, g: 10 }), 'v_top^2 = 49 - 40 = 9 -> v_top 3, T_top = m(v^2/L - g) = 0.5*(9-10) = -0.5 -> string slack before top; T_bottom = m(g + v0^2/L) = 29.5; min v0 for full circle = sqrt(5gL) = 7.071');
// 7. friction_ramp
show('friction_ramp below', r('friction_ramp', { m: 5, mu_s: 0.5, mu_k: 0.4, g: 10, F: 15 }), 'static f = 15, at rest');
show('friction_ramp above', r('friction_ramp', { m: 5, mu_s: 0.5, mu_k: 0.4, g: 10, F: 30 }), 'kinetic f = 20, a = 2');
// 8. incline_tilt
show('incline_tilt', r('incline_tilt', { mu_s: 0.5, m: 2, g: 10, theta: 20 }), 'theta_max = atan(0.5) = 26.57 deg; at 20 deg static f = mg sin20 = 6.84');
// 9. recoil
show('recoil', r('recoil', { M: 4, m: 0.02, v: 400 }), 'V = -2 m/s');
// 10. rope_pull (three-force equilibrium)
show('rope_pull', r('rope_pull', { m: 6, g: 10, F: 0, L1: 2, L2: 0.5 }), 'depends on meaning of L1, L2 (read the tool)');
// 11. impulse_catch
show('impulse_catch', r('impulse_catch', { m: 0.15, u: 20, t1: 0.01, t2: 0.1 }), 'F1 = 300 N, F2 = 30 N');
// 12. wall_bounce
show('wall_bounce', r('wall_bounce', { angle: 30, u: 10, m: 0.1 }), 'normal impulse = 2 m u cos(angle from normal); depends on angle convention');
// 13. spring_block
show('spring_block', r('spring_block', { x: 0.05, k: 200, m: 1, mu: 0.2 }), 'F_s = -10 N');
// 14. train_drop (pseudo-force / frame question)
show('train_drop', r('train_drop', { a: 2, v0: 10, h: 2, g: 10, frame: 'train' }), 'in the train frame the stone lands a*t^2/2 = 0.4 m behind the release point; t = 0.632 s');
