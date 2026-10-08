/* Quantities for numericals (Class 7 →): exact numbers, units, unit conversion and a formula tool.
   Builds on math-core.js and registers more tools there:
     convert   {q: "144 km/h", to: "m/s"}                       → 40 m/s, with why (1 km/h = 5/18 m/s)
     combine   {a, b, op: "+"|"-"|"×"|"÷"}                      → two quantities, units kept consistent
     formula   {formula: "eq1", find: "a", given: {v, u, t}, want?} → rearrange, convert units, substitute, solve
   A quantity is {v, unit}: v is exact ({n, d}) until a square root that is not exact makes it {f}.
   Plans (QXMath.solve) chain these: "$s1" passes a whole quantity to the next step. */
(function (root) {
    'use strict';
    const M = root.QXMath || (typeof require !== 'undefined' ? require('./math-core.js') : null);
    if (!M) throw new Error('load math-core.js first');

    /* ---------- exact numbers ---------- */
    const gcd = (a, b) => { a = Math.abs(a); b = Math.abs(b); while (b) [a, b] = [b, a % b]; return a || 1; };
    const isF = x => 'f' in x;
    const val = x => isF(x) ? x.f : x.n / x.d;
    function rat(n, d = 1) {
        if (d === 0) throw new Error('division by zero');
        if (d < 0) { n = -n; d = -d; }
        if (!Number.isInteger(n) || !Number.isInteger(d) || Math.abs(n) > 1e14 || d > 1e14) return { f: n / d };
        const g = gcd(n, d);
        return { n: n / g, d: d / g };
    }
    // "6.626 × 10^{-34}", "3 \times 10^8", "3x10^8" → "6.626e-34"
    const SUP = { '⁻': '-', '⁺': '', '⁰': '0', '¹': '1', '²': '2', '³': '3', '⁴': '4', '⁵': '5', '⁶': '6', '⁷': '7', '⁸': '8', '⁹': '9' };
    const sci = s => String(s).replace(/10([⁻⁺]?[⁰¹²³⁴⁵⁶⁷⁸⁹]+)/g, (a, e) => `10^${[...e].map(c => SUP[c]).join('')}`).replace(/(\d(?:\.\d+)?)\s*(?:\\times|×|x|\*)\s*10\s*\^\s*\{?\s*([-−]?\d+)\s*\}?/g, (a, m, e) => `${m}e${e.replace('−', '-')}`)
        .replace(/^10\s*\^\s*\{?\s*([-−]?\d+)\s*\}?/, (a, e) => `1e${e.replace('−', '-')}`);
    function num(x) {
        if (x && typeof x === 'object') { if ('n' in x || 'f' in x) return x; }
        // a surd: "1/√3", "√3/2", "2√2", "1/\\sqrt{3}", "sqrt(3)" → a decimal
        const sr = String(x).trim().replace(/\\sqrt\s*\{([\d.]+)\}|sqrt\(([\d.]+)\)/g, (a, p, q) => `√${p || q}`);
        const m0 = sr.match(/^(-?[\d.]*)\s*√\s*([\d.]+)(?:\s*\/\s*([\d.]+))?$|^(-?[\d.]+)\s*\/\s*√\s*([\d.]+)$/);
        if (m0) return { f: m0[2] ? (m0[1] === '' || m0[1] === '-' ? (m0[1] === '-' ? -1 : 1) : +m0[1]) * Math.sqrt(+m0[2]) / (m0[3] ? +m0[3] : 1) : +m0[4] / Math.sqrt(+m0[5]) };
        const s = sci(String(x).trim().replace(/−/g, '-').replace(/^\+/, ''));   // "+15" is 15
        const e = s.match(/^(-?\d*\.?\d+)e(-?\d+)$/i);
        if (e) {   // exact while it fits, a decimal otherwise
            const dp = (e[1].split('.')[1] || '').length, n = Math.round(Number(e[1]) * 10 ** dp), p = +e[2] - dp;
            return p >= 0 ? rat(n * 10 ** p, 1) : rat(n, 10 ** -p);
        }
        let m = s.match(/^(-?\d+)\s*\/\s*(\d+)$/);
        if (m) return rat(+m[1], +m[2]);
        m = s.match(/^-?\d*\.?\d+$/);
        if (!m) return null;
        const dp = (s.split('.')[1] || '').length;
        return rat(Math.round(Number(s) * 10 ** dp), 10 ** dp);
    }
    const both = (a, b, exact, approx) => isF(a) || isF(b) ? { f: approx(val(a), val(b)) } : exact(a, b);
    const R = {
        add: (a, b) => both(a, b, (x, y) => rat(x.n * y.d + y.n * x.d, x.d * y.d), (x, y) => x + y),
        sub: (a, b) => both(a, b, (x, y) => rat(x.n * y.d - y.n * x.d, x.d * y.d), (x, y) => x - y),
        mul: (a, b) => both(a, b, (x, y) => rat(x.n * y.n, x.d * y.d), (x, y) => x * y),
        div: (a, b) => { if (val(b) === 0) throw new Error('division by zero'); return both(a, b, (x, y) => rat(x.n * y.d, x.d * y.n), (x, y) => x / y); },
        sq: a => R.mul(a, a),
        sqrt(a) {
            if (val(a) < 0) throw new Error('square root of a negative number — check the signs of the values');
            if (!isF(a)) { const n = Math.round(Math.sqrt(a.n)), d = Math.round(Math.sqrt(a.d)); if (n * n === a.n && d * d === a.d) return rat(n, d); }
            return { f: Math.sqrt(val(a)) };
        },
        of: n => rat(n), half: { n: 1, d: 2 }
    };
    const terminating = d => { while (d % 2 === 0) d /= 2; while (d % 5 === 0) d /= 5; return d === 1; };
    const short = v => String(Number(v.toPrecision(4)));
    const big = v => v !== 0 && (Math.abs(v) >= 1e7 || Math.abs(v) < 1e-4);
    const sciParts = v => { const [m, e] = v.toExponential(3).split('e'); return [String(Number(m)), String(Number(e))]; };
    const sciTex = v => { const [m, e] = sciParts(v); return `${m === '1' ? '' : m + ' \\times '}10^{${e}}`; };
    const sciTxt = v => { const [m, e] = sciParts(v); return `${m === '1' ? '' : m + ' × '}10^${e}`; };
    const exactText = x => !isF(x) && (x.d === 1 || (terminating(x.d) && String(x.n / x.d).length <= 8));
    function tex(x) {
        if (big(val(x))) return sciTex(val(x));
        if (isF(x)) return short(x.f);
        if (x.d === 1) return String(x.n);
        if (exactText(x)) return String(x.n / x.d);
        return `${x.n < 0 ? '-' : ''}\\dfrac{${Math.abs(x.n)}}{${x.d}}`;
    }
    const approx = x => isF(x) || exactText(x) || big(val(x)) ? '' : ` \\approx ${short(val(x))}`;
    const txt = x => big(val(x)) ? sciTxt(val(x)) : isF(x) ? short(x.f) : x.d === 1 ? String(x.n) : exactText(x) ? String(x.n / x.d) : `${x.n}/${x.d} (≈ ${short(val(x))})`;

    /* ---------- units ---------- */
    // dim = [length, mass, time, current, temperature, amount, money, angle]; f = how many SI units one of this unit is.
    // Angles are their own kind so a student never puts 30° where a length goes; the degree is the base unit (school
    // questions give degrees), and sin/cos/tan take degrees.
    // A unit is parsed from what is written ("km/h", "J/(kg K)", "mol L^-1", "g cm^{-3}") into tokens with powers;
    // its key is canonical ("m/s^2", "J/kg K") and registered in UNITS the first time it is seen.
    const DIMS = 8;
    const D = (...e) => Array.from({ length: DIMS }, (_, i) => e[i] || 0);
    const DIM = { none: D(), L: D(1), M: D(0, 1), T: D(0, 0, 1), I: D(0, 0, 0, 1), K: D(0, 0, 0, 0, 1), N: D(0, 0, 0, 0, 0, 1), $: D(0, 0, 0, 0, 0, 0, 1), ang: D(0, 0, 0, 0, 0, 0, 0, 1) };
    const dimAdd = (a, b, k = 1) => a.map((x, i) => x + k * b[i]);
    const dimKey = d => d.join(',');
    const E = (m, e) => rat(m * 10 ** Math.max(e, 0), 10 ** Math.max(-e, 0));   // exact powers of ten while they fit
    const TOKENS = {
        m: [DIM.L, rat(1), 'metre'], km: [DIM.L, rat(1000), 'kilometre'], cm: [DIM.L, rat(1, 100), 'centimetre'], mm: [DIM.L, rat(1, 1000), 'millimetre'],
        nm: [DIM.L, { f: 1e-9 }, 'nanometre'], pm: [DIM.L, { f: 1e-12 }, 'picometre'], 'Å': [DIM.L, { f: 1e-10 }, 'angstrom'], inch: [DIM.L, rat(254, 10000), 'inch'],
        kg: [DIM.M, rat(1), 'kilogram'], g: [DIM.M, rat(1, 1000), 'gram'], mg: [DIM.M, rat(1, 1000000), 'milligram'], tonne: [DIM.M, rat(1000), 'tonne'],
        u: [DIM.M, { f: 1.66054e-27 }, 'atomic mass unit'],
        s: [DIM.T, rat(1), 'second'], ms: [DIM.T, rat(1, 1000), 'millisecond'], min: [DIM.T, rat(60), 'minute'], h: [DIM.T, rat(3600), 'hour'],
        day: [DIM.T, rat(86400), 'day'], month: [DIM.T, rat(2628000), 'month'], year: [DIM.T, rat(31536000), 'year'],
        A: [DIM.I, rat(1), 'ampere'], mA: [DIM.I, rat(1, 1000), 'milliampere'],
        K: [DIM.K, rat(1), 'kelvin'], '°C': [DIM.K, rat(1), 'degree Celsius (a change of 1 °C = 1 K)'],
        mol: [DIM.N, rat(1), 'mole'], Rs: [DIM.$, rat(1), 'rupee'],
        N: [D(1, 1, -2), rat(1), 'newton'], J: [D(2, 1, -2), rat(1), 'joule'], kJ: [D(2, 1, -2), rat(1000), 'kilojoule'],
        cal: [D(2, 1, -2), rat(4184, 1000), 'calorie'], eV: [D(2, 1, -2), { f: 1.602176634e-19 }, 'electronvolt'],
        W: [D(2, 1, -3), rat(1), 'watt'], kW: [D(2, 1, -3), rat(1000), 'kilowatt'], kWh: [D(2, 1, -2), rat(3600000), 'kilowatt hour'],
        Pa: [D(-1, 1, -2), rat(1), 'pascal'], kPa: [D(-1, 1, -2), rat(1000), 'kilopascal'], atm: [D(-1, 1, -2), rat(101325), 'atmosphere'], bar: [D(-1, 1, -2), rat(100000), 'bar'],
        V: [D(2, 1, -3, -1), rat(1), 'volt'], 'Ω': [D(2, 1, -3, -2), rat(1), 'ohm'], C: [D(0, 0, 1, 1), rat(1), 'coulomb'], Hz: [D(0, 0, -1), rat(1), 'hertz'],
        L: [D(3), rat(1, 1000), 'litre'], mL: [D(3), rat(1, 1000000), 'millilitre'], M: [D(-3, 0, 0, 0, 0, 1), rat(1000), 'molar (mol/L)'],
        '%': [DIM.none, rat(1), 'per cent'], D: [D(-1), rat(1), 'dioptre'],
        '°': [DIM.ang, rat(1), 'degree'], rad: [DIM.ang, { f: 180 / Math.PI }, 'radian'],
        'μC': [D(0, 0, 1, 1), rat(1, 1000000), 'microcoulomb'], nC: [D(0, 0, 1, 1), { f: 1e-9 }, 'nanocoulomb'], 'μA': [DIM.I, rat(1, 1000000), 'microampere']
    };
    // words and spellings → a token (looked up case-insensitively, after exact tokens)
    const WORDS = {
        metre: 'm', metres: 'm', meter: 'm', meters: 'm', kilometre: 'km', kilometres: 'km', kilometer: 'km', kilometers: 'km',
        centimetre: 'cm', centimetres: 'cm', centimeter: 'cm', centimeters: 'cm', millimetre: 'mm', millimetres: 'mm',
        sec: 's', secs: 's', second: 's', seconds: 's', mins: 'min', minute: 'min', minutes: 'min', hr: 'h', hrs: 'h', hour: 'h', hours: 'h',
        days: 'day', months: 'month', yr: 'year', yrs: 'year', years: 'year', annum: 'year',
        gram: 'g', grams: 'g', gm: 'g', kilogram: 'kg', kilograms: 'kg', kgs: 'kg', milligram: 'mg', milligrams: 'mg',
        litre: 'L', litres: 'L', liter: 'L', liters: 'L', l: 'L', ml: 'mL', millilitre: 'mL', millilitres: 'mL',
        newton: 'N', newtons: 'N', joule: 'J', joules: 'J', watt: 'W', watts: 'W', pascal: 'Pa', volt: 'V', volts: 'V',
        ohm: 'Ω', ohms: 'Ω', omega: 'Ω', ampere: 'A', amperes: 'A', amp: 'A', amps: 'A', coulomb: 'C', coulombs: 'C', hertz: 'Hz', hz: 'Hz',
        kelvin: 'K', mole: 'mol', moles: 'mol', rs: 'Rs', 'rs.': 'Rs', rupee: 'Rs', rupees: 'Rs', '₹': 'Rs', inr: 'Rs',
        inches: 'inch', degc: '°C', '°c': '°C', celsius: '°C', percent: '%', amu: 'u', angstrom: 'Å', uc: 'μC', 'µc': 'μC', 'μc': 'μC', dioptre: 'D', diopter: 'D', dioptres: 'D', ua: 'μA',
        deg: '°', degree: '°', degrees: '°', radian: 'rad', radians: 'rad'
    };
    // compact spellings that the tokenizer cannot split
    const COMPACT = [[/^(kmph|kmhr|kmh|kmperhour|kilometresperhour|kilometersperhour)$/i, 'km/h'], [/^(mps|metrespersecond|meterspersecond)$/i, 'm/s'],
        [/^ms\^?-1$/i, 'm/s'], [/^ms\^?-2$/i, 'm/s^2'], [/^kmh\^?-1$/i, 'km/h'], [/^kmh\^?-2$/i, 'km/h^2'], [/^cms\^?-1$/i, 'cm/s'], [/^m\/s\/s$/i, 'm/s^2']];
    // looked up by any spelling: a unit not yet seen ("km" on its own, "kg/m^3") is parsed and registered on first use
    const UNIT_STORE = {};
    const UNITS = new Proxy(UNIT_STORE, { get(t, k) {
        if (typeof k !== 'string' || k in t) return t[k];
        const key = unitKey(k);
        return key === null ? undefined : t[key];
    } });
    const tokenOf = t => TOKENS[t] ? t : WORDS[t.toLowerCase()] || (TOKENS[t.toLowerCase()] ? t.toLowerCase() : null);
    const sup = p => String(p).replace(/-/g, '⁻').replace(/\d/g, d => '⁰¹²³⁴⁵⁶⁷⁸⁹'[d]);
    function register(parts) {   // [[token, power]] → canonical key, registered
        const merged = [];
        parts.forEach(([t, p]) => { const e = merged.find(x => x[0] === t); if (e) e[1] += p; else merged.push([t, p]); });
        const num = merged.filter(([, p]) => p > 0), den = merged.filter(([, p]) => p < 0).map(([t, p]) => [t, -p]);
        const pw = ([t, p]) => p === 1 ? t : `${t}^${p}`;
        // two or more units below the line go in brackets, so the key reads back the same: "m^3/(kg s^2)"
        const key = `${num.map(pw).join(' ')}${den.length ? `/${den.length > 1 ? `(${den.map(pw).join(' ')})` : pw(den[0])}` : ''}`;
        if (!(key in UNIT_STORE)) {
            let dim = DIM.none, f = rat(1);
            merged.forEach(([t, p]) => {
                const [d, k] = TOKENS[t];
                dim = dimAdd(dim, d, p);
                for (let i = 0; i < Math.abs(p); i++) f = p > 0 ? R.mul(f, k) : R.div(f, k);
            });
            const lab = ([t, p]) => p === 1 ? t : `${t}${sup(p)}`;
            const label = `${num.map(lab).join('·') || (den.length ? '1' : '')}${den.length ? `/${den.length > 1 ? `(${den.map(lab).join('·')})` : lab(den[0])}` : ''}`;
            UNIT_STORE[key] = { dim, f, label, tokens: merged, ...(num.length === 1 && den.length === 1 ? { parts: [num[0][0], den[0][0]] } : {}),
                ...(merged.length === 1 && merged[0][1] === 1 ? { name: TOKENS[merged[0][0]][2] } : {}) };
        }
        return key;
    }
    register([]);
    // "J/(kg K)", "g cm^{-3}", "m s^-1", "kg·m/s²" → canonical key, or null when a piece is not a unit
    function unitKey(u) {
        if (u == null) return '';
        let s = String(u).replace(/\\\\/g, '\\').replace(/\^\s*\{?\s*\\circ\s*\}?|\\degree|\\circ/g, ' ° ').replace(/\\(text|mathrm|rm)\s*\{([^}]*)\}/g, ' $2 ').replace(/\\Omega/g, 'Ω').replace(/\\%/g, '%')
            .replace(/\\(,|;|!|:| )|~/g, ' ').replace(/\\cdot|·|\*|×/g, ' ').replace(/\^\{\s*([^}]*)\}/g, '^$1').replace(/[{}$]/g, ' ')
            .replace(/([⁻⁺]?)([⁰¹²³⁴⁵⁶⁷⁸⁹]+)/g, (a, sg, d) => `^${sg === '⁻' ? '-' : ''}${[...d].map(c => SUP[c]).join('')}`).replace(/[−–]/g, '-')
            .replace(/\bper\b/gi, '/').replace(/\s*\^\s*/g, '^').trim();
        if (!s) return '';
        const compact = s.replace(/\s+/g, '');
        for (const [rx, k] of COMPACT) if (rx.test(compact)) return unitKey(k);
        const parts = [];
        let sign = 1, depth = 0, i = 0;
        const groupSign = [];
        while (i < s.length) {
            const ch = s[i];
            if (/\s/.test(ch)) { i++; continue; }
            if (ch === '/') { sign = -1; i++; continue; }
            if (ch === '(') { groupSign.push(sign); depth++; i++; continue; }
            if (ch === ')') { groupSign.pop(); depth--; sign = 1; i++; continue; }
            const m = s.slice(i).match(/^([A-Za-zΩ°µμÅ%₹][A-Za-zΩ°µμÅ%.₹]*)(\^(-?\d+))?/);
            if (!m) return null;
            const t = tokenOf(m[1].replace(/\.$/, '')) || tokenOf(m[1]);
            if (!t) return null;
            const inGroup = groupSign.length ? groupSign[groupSign.length - 1] : 1;
            parts.push([t, (m[3] ? +m[3] : 1) * (depth ? inGroup : sign)]);
            if (!depth) sign = 1;
            i += m[0].length;
        }
        return register(parts);
    }

    /* ---------- unit systems: the unit a stage works in, for each kind of quantity ---------- */
    // base: one unit per base dimension; named: a whole unit for a combined dimension (N, J, L ...)
    const SI_NAMED = { [dimKey(D(1, 1, -2))]: 'N', [dimKey(D(2, 1, -2))]: 'J', [dimKey(D(2, 1, -3))]: 'W', [dimKey(D(-1, 1, -2))]: 'Pa',
        [dimKey(D(2, 1, -3, -1))]: 'V', [dimKey(D(2, 1, -3, -2))]: 'Ω', [dimKey(D(0, 0, 1, 1))]: 'C', [dimKey(D(0, 0, -1))]: 'Hz' };
    const SYSTEM_DEFS = {
        KMH: { base: ['km', 'kg', 'h', 'A', 'K', 'mol', 'Rs', '°'], named: {}, allowed: new Set(['km', 'h', 'min', '°']) },
        FIN: { base: ['m', 'kg', 'year', 'A', 'K', 'mol', 'Rs', '°'], named: { [dimKey(D(0, 0, -1))]: '%/year' }, allowed: new Set(['Rs', 'year', 'month', '%']) },
        CHEM: { base: ['m', 'g', 's', 'A', 'K', 'mol', 'Rs', '°'], named: { [dimKey(D(3))]: 'L', [dimKey(D(-3, 0, 0, 0, 0, 1))]: 'mol/L' },
            allowed: new Set(['g', 'mg', 'mol', 'L', 'mL', 'M', 'K', '°C', 'atm', 'u']) },
        SI: { base: ['m', 'kg', 's', 'A', 'K', 'mol', 'Rs', '°'], named: SI_NAMED, allowed: null }
    };
    function unitFor(sys, dim) {
        const S = SYSTEM_DEFS[sys] || SYSTEM_DEFS.SI, k = dimKey(dim);
        if (S.named[k]) return unitKey(S.named[k]);
        if (sys !== 'SI' && SI_NAMED[k] && dim.every((e, i) => !e || S.base[i] === SYSTEM_DEFS.SI.base[i])) return unitKey(SI_NAMED[k]);
        return register(dim.map((e, i) => [S.base[i], e]).filter(([, e]) => e));
    }
    // the system whose units cover every given unit (all km/h and hours → KMH); otherwise SI
    function systemFor(units) {
        const toks = units.flatMap(u => (UNITS[u] || UNITS[unitKey(u)] || { tokens: [] }).tokens.map(([t]) => t)).filter(t => t !== '°' && t !== 'rad');
        for (const sys of ['KMH', 'FIN', 'CHEM']) if (toks.every(t => SYSTEM_DEFS[sys].allowed.has(t))) return sys;
        return 'SI';
    }
    // old call sites read SYSTEMS[sys][dimKey]: answer them from unitFor
    const SYSTEMS = new Proxy({}, { get: (_, sys) => new Proxy({}, { get: (__, k) => typeof k === 'string' ? unitFor(sys, k.split(',').map(Number).concat(Array(DIMS).fill(0)).slice(0, DIMS)) : undefined }) });
    // the tokens of a unit, numerator and denominator (repeated by power), for the "units cancel" line
    const unitTokens = u => { const t = (UNITS[u] || { tokens: [] }).tokens; const rep = (x, n) => Array(Math.abs(n)).fill(x); return { num: t.filter(([, p]) => p > 0).flatMap(([x, p]) => rep(x, p)), den: t.filter(([, p]) => p < 0).flatMap(([x, p]) => rep(x, p)) }; };

    function qty(x) {   // "30 km/h" | "6.626 × 10^-34 J s" | {value, unit} | {v, unit} | number → {v, unit} or null
        if (x == null) return null;
        if (typeof x === 'object' && 'v' in x && 'unit' in x) return x;
        if (typeof x === 'object' && 'value' in x) { const v = num(x.value), u = unitKey(x.unit); return v && u !== null ? { v, unit: u } : null; }
        if (typeof x === 'number') return { v: num(x), unit: '' };
        let s = sci(String(x).replace(/\\\\/g, '\\').replace(/\$/g, '').trim().replace(/−/g, '-').replace(/^\+/, ''));
        const cur = s.match(/^(₹|Rs\.?|INR)\s*(.*)$/i);   // "₹ 8000" is 8000 Rs
        if (cur) s = `${cur[2]} Rs`;
        s = s.replace(/\\sqrt\s*\{([\d.]+)\}|sqrt\(([\d.]+)\)/g, (a, p, q) => `√${p || q}`);
        const surd = s.match(/^(-?[\d.]*\s*√\s*[\d.]+(?:\s*\/\s*[\d.]+)?|-?[\d.]+\s*\/\s*√\s*[\d.]+)\s*(.*)$/);
        const m = surd || s.match(/^(-?\d+\s*\/\s*\d+|-?\d*\.?\d+(?:e-?\d+)?)\s*(.*)$/i);
        if (!m) return null;
        const v = num(m[1].replace(/\s/g, '')), u = unitKey(m[2]);
        return v && u !== null ? { v, unit: u } : null;
    }
    const label = u => (UNITS[u] || UNITS[unitKey(u)]).label;
    const qtex = q => q.unit === '°' ? `${tex(q.v)}^\\circ` : `${tex(q.v)}${label(q.unit) ? `\\ \\text{${label(q.unit)}}` : ''}`;
    const qtxt = q => q.unit === '°' ? `${txt(q.v)}°` : `${txt(q.v)}${label(q.unit) ? ' ' + label(q.unit) : ''}`;
    const sameDim = (a, b) => dimKey(UNITS[a].dim) === dimKey(UNITS[b].dim);
    const inUnit = (q, to) => ({ v: R.div(R.mul(q.v, UNITS[q.unit].f), UNITS[to].f), unit: to });

    // why 1 <from> = k <to>, from the base relations a Class 7 student knows
    function relation(a, b) {   // "1 km = 1000 m" for two units of one base kind
        if (a === b) return null;
        const k = R.div(UNITS[a].f, UNITS[b].f);
        return val(k) >= 1 ? `1 ${a} = ${tex(k)} ${b}` : `1 ${b} = ${tex(R.div(UNITS[b].f, UNITS[a].f))} ${a}`;
    }
    function why(from, to) {
        const F = UNITS[from], T = UNITS[to], k = R.div(F.f, T.f);
        if (!F.parts || !T.parts) return `1 ${F.label} = ${tex(k)} ${T.label}, so multiply by ${tex(k)}.`;
        const rels = [relation(F.parts[0], T.parts[0]), relation(F.parts[1], T.parts[1])].filter(Boolean);
        return `${rels.join(' and ')}, so 1 ${F.label} = ${tex(k)} ${T.label}.`;
    }

    /* ---------- parameter types for the engine ---------- */
    const QT = {
        read: qty,
        check: (v, s, k) => !v ? `${k} must be a quantity like "30 km/h" (units: ${Object.keys(UNITS).filter(Boolean).join(', ')})` : null
    };
    // math-core's readParams looks types up by name: add ours to its table through a tool-level validate
    function readGiven(given, F) {
        const out = {}, errors = [];
        for (const [sym, raw] of Object.entries(given || {})) {
            if (!F.vars[sym]) { errors.push(`"${sym}" is not a quantity in ${F.id} (use ${Object.keys(F.vars).join(', ')})`); continue; }
            const q = qty(raw);
            if (!q) { errors.push(`${sym}: ${QT.check(q, {}, sym)}`); continue; }
            if (dimKey(UNITS[q.unit].dim) !== dimKey(F.vars[sym][1])) { errors.push(`${sym} = ${JSON.stringify(raw)} has the wrong kind of unit for ${F.vars[sym][0]}`); continue; }
            out[sym] = q;
        }
        return { out, errors };
    }

    /* ---------- tools ---------- */
    M.def('convert', {
        grade: 7, title: 'Unit conversion', use_when: 'change a quantity to another unit (km/h ↔ m/s, min → h …), showing why',
        params: { q: { type: 'any', required: true, desc: 'quantity, e.g. "144 km/h"' }, to: { type: 'any', required: true, desc: 'unit, e.g. "m/s"' } },
        validate: ({ q, to }) => { const a = qty(q), b = unitKey(to); return !a ? ['q must be a quantity like "144 km/h"'] : b === null ? [`unknown unit "${to}"`] : !sameDim(a.unit, b) ? [`cannot change ${label(a.unit)} into ${to}: different kinds of quantity`] : []; },
        example: { q: '144 km/h', to: 'm/s' },
        solve(p, ctx) {
            const q = qty(p.q), to = unitKey(p.to);
            if (q.unit === to) { ctx.step(`$${qtex(q)}$ is already in ${label(to)}.`); return { value: q, summary: qtxt(q) }; }
            const k = R.div(UNITS[q.unit].f, UNITS[to].f), out = inUnit(q, to);
            ctx.step(why(q.unit, to));
            ctx.step(`$${qtex(q)} = ${tex(q.v)} \\times ${tex(k)}\\ \\text{${label(to)}} = ${qtex(out)}$${approx(out.v) ? `$${approx(out.v)}$` : ''}.`);
            return { value: out, summary: `${qtxt(q)} = ${qtxt(out)}` };
        }
    });


    M.def('combine', {
        grade: 7, title: 'Add, subtract, multiply or divide two quantities', use_when: 'one arithmetic step between two quantities, units kept consistent',
        params: { a: { type: 'any', required: true }, b: { type: 'any', required: true }, op: { type: 'any', required: true, desc: '+, -, × or ÷' } },
        validate: ({ a, b, op }) => !qty(a) || !qty(b) ? ['a and b must be quantities'] : !['+', '-', '×', '÷', '*', '/', '−', '–', 'x'].includes(op) ? ['op must be +, -, × or ÷'] : [],
        example: { a: '6.25 m', b: '4 m', op: '-' },
        solve(p, ctx) {
            let a = qty(p.a), b = qty(p.b);
            const op = { '*': '×', '/': '÷', '−': '-', '–': '-', x: '×' }[p.op] || p.op;
            if (op === '+' || op === '-') {
                if (!sameDim(a.unit, b.unit)) throw new Error(`cannot ${op === '+' ? 'add' : 'subtract'} ${label(a.unit)} and ${label(b.unit)}`);
                if (a.unit !== b.unit) { const c = ctx.run('convert', { q: b, to: a.unit }); ctx.step(`Same units first: ${c.summary}.`, { uses: c }); b = c.value; }
                const out = { v: op === '+' ? R.add(a.v, b.v) : R.sub(a.v, b.v), unit: a.unit };
                ctx.step(`$${qtex(a)} ${op} ${qtex(b)} = ${qtex(out)}$${approx(out.v) ? `$${approx(out.v)}$` : ''}.`);
                return { value: out, summary: qtxt(out) };
            }
            const sys = systemFor([a.unit, b.unit]);
            [a, b] = [a, b].map(q => { const to = SYSTEMS[sys][dimKey(UNITS[q.unit].dim)]; if (to === q.unit) return q; const c = ctx.run('convert', { q, to }); ctx.step(`Same unit system first: ${c.summary}.`, { uses: c }); return c.value; });
            const da = UNITS[a.unit].dim, db = UNITS[b.unit].dim;
            const dim = dimAdd(da, db, op === '×' ? 1 : -1);
            const unit = SYSTEMS[sys][dimKey(dim)];
            if (unit === undefined) throw new Error('the result has a unit this tool does not know yet');
            const out = { v: op === '×' ? R.mul(a.v, b.v) : R.div(a.v, b.v), unit };
            ctx.step(`$${qtex(a)} ${op === '×' ? '\\times' : '\\div'} ${qtex(b)} = ${qtex(out)}$${approx(out.v) ? `$${approx(out.v)}$` : ''}.`);
            return { value: out, summary: qtxt(out) };
        }
    });

    /* ---------- formulas: declared once, solved for any unknown ---------- */
    const L = DIM.L, T = DIM.T, V = D(1, 0, -1), A = D(1, 0, -2);
    // solve[x] = [rearranged latex, substitution template ({sym} → value), compute(values)]
    const FORMULAS = {
        speed: {
            grade: 7, name: 'relation distance = speed × time', latex: 'd = v_s \\times t', subject: 'd',
            ask: 'How are distance (d), speed (v_s) and time (t) related for uniform motion?',
            about: 'uniform motion (constant speed); also relative motion when v is the relative speed and d the gap to close',
            // speed is "vs" (printed v): s is displacement everywhere else
            vars: { d: ['distance', L], vs: ['speed', V], t: ['time', T] },
            solve: {
                d: ['d = v_s \\times t', '{vs} \\times {t}', v => R.mul(v.vs, v.t)],
                vs: ['v_s = \\dfrac{d}{t}', '\\dfrac{{d}}{{t}}', v => R.div(v.d, v.t)],
                t: ['t = \\dfrac{d}{v_s}', '\\dfrac{{d}}{{vs}}', v => R.div(v.d, v.vs)]
            },
            confusions: ['d = \\dfrac{v_s}{t}', 'd = \\dfrac{t}{v_s}', 'v_s = d \\times t']
        },
        avg_speed: {
            grade: 7, name: 'definition: average speed = total distance ÷ total time', latex: '\\bar{vavg} = \\dfrac{D}{T}', subject: 'vavg',
            ask: 'How is average speed found for a whole journey?',
            about: 'average speed of a journey with several parts: total distance D over total time T',
            vars: { vavg: ['average speed', V], D: ['total distance', L], T: ['total time', T] },
            solve: {
                vavg: ['\\bar{vavg} = \\dfrac{D}{T}', '\\dfrac{{D}}{{T}}', x => R.div(x.D, x.T)],
                D: ['D = \\bar{vavg} \\times T', '{vavg} \\times {T}', x => R.mul(x.vavg, x.T)],
                T: ['T = \\dfrac{D}{\\bar{vavg}}', '\\dfrac{{D}}{{vavg}}', x => R.div(x.D, x.vavg)]
            },
            confusions: ['\\bar{vavg} = \\dfrac{v_1 + v_2}{2}', '\\bar{vavg} = D \\times T', '\\bar{vavg} = \\dfrac{T}{D}']
        },
        avg_speed_half: {
            grade: 9, name: 'formula for average speed over two equal distances', latex: '\\bar{vavg} = \\dfrac{2 v_1 v_2}{v_1 + v_2}', subject: 'vavg',
            ask: 'A body covers two equal distances at speeds v₁ and v₂. What is its average speed?',
            about: 'first half of the DISTANCE at v1, second half at v2 (harmonic mean); not equal times',
            vars: { vavg: ['average speed', V], v1: ['speed in the first half', V], v2: ['speed in the second half', V] },
            solve: {
                vavg: ['\\bar{vavg} = \\dfrac{2 v_1 v_2}{v_1 + v_2}', '\\dfrac{2 \\times {v1} \\times {v2}}{{v1} + {v2}}', x => R.div(R.mul(R.of(2), R.mul(x.v1, x.v2)), R.add(x.v1, x.v2))],
                v1: ['v_1 = \\dfrac{\\bar{vavg}\\, v_2}{2 v_2 - \\bar{vavg}}', '\\dfrac{{vavg} \\times {v2}}{2 \\times {v2} - {vavg}}', x => R.div(R.mul(x.vavg, x.v2), R.sub(R.mul(R.of(2), x.v2), x.vavg))],
                v2: ['v_2 = \\dfrac{\\bar{vavg}\\, v_1}{2 v_1 - \\bar{vavg}}', '\\dfrac{{vavg} \\times {v1}}{2 \\times {v1} - {vavg}}', x => R.div(R.mul(x.vavg, x.v1), R.sub(R.mul(R.of(2), x.v1), x.vavg))]
            },
            confusions: ['\\bar{vavg} = \\dfrac{v_1 + v_2}{2}', '\\bar{vavg} = \\dfrac{v_1 v_2}{v_1 + v_2}', '\\bar{vavg} = \\sqrt{v_1 v_2}']
        },
        rel_same: {
            grade: 11, name: 'relative speed for the same direction', latex: 'v_{rel} = v_A - v_B', subject: 'vr',
            ask: 'Two bodies move in the SAME direction at speeds vₐ and v_b. What is the speed of A relative to B?',
            about: 'two bodies moving in the same direction (chasing, overtaking)',
            vars: { vr: ['relative speed', V], vA: ['speed of A', V], vB: ['speed of B', V] },
            solve: {
                vr: ['v_{rel} = v_A - v_B', '{vA} - {vB}', x => R.sub(x.vA, x.vB)],
                vA: ['v_A = v_{rel} + v_B', '{vr} + {vB}', x => R.add(x.vr, x.vB)],
                vB: ['v_B = v_A - v_{rel}', '{vA} - {vr}', x => R.sub(x.vA, x.vr)]
            },
            confusions: ['v_{rel} = v_A + v_B', 'v_{rel} = v_A \\times v_B', 'v_{rel} = \\dfrac{v_A}{v_B}']
        },
        rel_opp: {
            grade: 11, name: 'relative speed for opposite directions', latex: 'v_{rel} = v_A + v_B', subject: 'vr',
            ask: 'Two bodies move in OPPOSITE directions (towards or away from each other). What is their relative speed?',
            about: 'two bodies moving towards each other or away from each other (crossing trains, meeting cars)',
            vars: { vr: ['relative speed', V], vA: ['speed of A', V], vB: ['speed of B', V] },
            solve: {
                vr: ['v_{rel} = v_A + v_B', '{vA} + {vB}', x => R.add(x.vA, x.vB)],
                vA: ['v_A = v_{rel} - v_B', '{vr} - {vB}', x => R.sub(x.vr, x.vB)],
                vB: ['v_B = v_{rel} - v_A', '{vr} - {vA}', x => R.sub(x.vr, x.vA)]
            },
            confusions: ['v_{rel} = v_A - v_B', 'v_{rel} = v_A \\times v_B', 'v_{rel} = \\dfrac{v_A + v_B}{2}']
        },
        eq1: {
            grade: 11, name: 'first equation of motion', latex: 'v = u + at', subject: 'v',
            ask: 'Which equation connects final velocity v, initial velocity u, acceleration a and time t?',
            about: 'uniform acceleration: velocity after time t',
            vars: { v: ['final velocity', V], u: ['initial velocity', V], a: ['acceleration', A], t: ['time', T] },
            solve: {
                v: ['v = u + at', '{u} + {a} \\times {t}', x => R.add(x.u, R.mul(x.a, x.t))],
                u: ['u = v - at', '{v} - {a} \\times {t}', x => R.sub(x.v, R.mul(x.a, x.t))],
                a: ['a = \\dfrac{v - u}{t}', '\\dfrac{{v} - {u}}{{t}}', x => R.div(R.sub(x.v, x.u), x.t)],
                t: ['t = \\dfrac{v - u}{a}', '\\dfrac{{v} - {u}}{{a}}', x => R.div(R.sub(x.v, x.u), x.a)]
            },
            confusions: ['v = u - at', 'v = u + \\dfrac{a}{t}', 'v = at - u']
        },
        eq2: {
            grade: 11, name: 'second equation of motion', latex: 's = ut + \\tfrac{1}{2}at^2', subject: 's',
            ask: 'Which equation gives the displacement s in time t, starting with velocity u and acceleration a?',
            about: 'uniform acceleration: displacement after time t (from rest: u = 0); distance in an interval = s(t2) − s(t1)',
            vars: { s: ['displacement', L], u: ['initial velocity', V], a: ['acceleration', A], t: ['time', T] },
            solve: {
                s: ['s = ut + \\tfrac{1}{2}at^2', '{u} \\times {t} + \\tfrac{1}{2} \\times {a} \\times {t}^2', x => R.add(R.mul(x.u, x.t), R.mul(R.half, R.mul(x.a, R.sq(x.t))))],
                u: ['u = \\dfrac{s - \\tfrac{1}{2}at^2}{t}', '\\dfrac{{s} - \\tfrac{1}{2} \\times {a} \\times {t}^2}{{t}}', x => R.div(R.sub(x.s, R.mul(R.half, R.mul(x.a, R.sq(x.t)))), x.t)],
                a: ['a = \\dfrac{2(s - ut)}{t^2}', '\\dfrac{2 \\times ({s} - {u} \\times {t})}{{t}^2}', x => R.div(R.mul(R.of(2), R.sub(x.s, R.mul(x.u, x.t))), R.sq(x.t))],
                // a quadratic in t: both roots, keep the smallest positive one (the first time the body gets there)
                t: ['t = \\dfrac{-u \\pm \\sqrt{u^2 + 2as}}{a}', '\\dfrac{-{u} \\pm \\sqrt{{u}^2 + 2 \\times {a} \\times {s}}}{{a}}', x => {
                    if (val(x.a) === 0) return R.div(x.s, x.u);
                    const root = R.sqrt(R.add(R.sq(x.u), R.mul(R.of(2), R.mul(x.a, x.s)))), minusU = R.sub(R.of(0), x.u);
                    const ts = [R.div(R.add(minusU, root), x.a), R.div(R.sub(minusU, root), x.a)].filter(t => val(t) > 1e-12).sort((p, q) => val(p) - val(q));
                    if (!ts.length) throw new Error('no positive time: the body never reaches that displacement');
                    return ts[0];
                }]
            },
            confusions: ['s = ut + at^2', 's = ut + \\tfrac{1}{2}at', 's = \\tfrac{1}{2}ut + at^2']
        },
        eq3: {
            grade: 11, name: 'third equation of motion', latex: 'v^2 = u^2 + 2as', subject: 'v',
            ask: 'Which equation connects v, u, a and the displacement s, without time?',
            about: 'uniform acceleration without time: speeds and distance (stopping distance: v = 0; free fall: a = g)',
            vars: { v: ['final velocity', V], u: ['initial velocity', V], a: ['acceleration', A], s: ['displacement', L] },
            solve: {
                v: ['v = \\sqrt{u^2 + 2as}', '\\sqrt{{u}^2 + 2 \\times {a} \\times {s}}', x => R.sqrt(R.add(R.sq(x.u), R.mul(R.of(2), R.mul(x.a, x.s))))],
                u: ['u = \\sqrt{v^2 - 2as}', '\\sqrt{{v}^2 - 2 \\times {a} \\times {s}}', x => R.sqrt(R.sub(R.sq(x.v), R.mul(R.of(2), R.mul(x.a, x.s))))],
                a: ['a = \\dfrac{v^2 - u^2}{2s}', '\\dfrac{{v}^2 - {u}^2}{2 \\times {s}}', x => R.div(R.sub(R.sq(x.v), R.sq(x.u)), R.mul(R.of(2), x.s))],
                s: ['s = \\dfrac{v^2 - u^2}{2a}', '\\dfrac{{v}^2 - {u}^2}{2 \\times {a}}', x => R.div(R.sub(R.sq(x.v), R.sq(x.u)), R.mul(R.of(2), x.a))]
            },
            confusions: ['v^2 = u^2 + as', 'v = u + 2as', 'v^2 = u + 2as']
        },
        s_nth: {
            grade: 11, name: 'distance in the nth second', latex: 's_n = u + \\tfrac{a}{2}(2n - 1)', subject: 'sn', system: 'SI',
            ask: 'With uniform acceleration, which relation gives the displacement in the nth second only?',
            about: 'uniform acceleration: displacement during the nth second (from t = n − 1 to t = n); n counts seconds, so it is worked in metres and seconds',
            unit_note: 'n counts seconds: $u$ is multiplied by 1 s and $a$ by 1 s², so $s_n$ comes out in metres.',
            vars: { sn: ['displacement in the nth second', L], u: ['initial velocity', V], a: ['acceleration', A], n: ['which second (n)', DIM.none] },
            solve: {
                sn: ['s_n = u + \\tfrac{a}{2}(2n - 1)', '{u} + \\tfrac{{a}}{2} \\times (2 \\times {n} - 1)', x => R.add(x.u, R.mul(R.div(x.a, R.of(2)), R.sub(R.mul(R.of(2), x.n), R.of(1))))],
                a: ['a = \\dfrac{2(s_n - u)}{2n - 1}', '\\dfrac{2 \\times ({sn} - {u})}{2 \\times {n} - 1}', x => R.div(R.mul(R.of(2), R.sub(x.sn, x.u)), R.sub(R.mul(R.of(2), x.n), R.of(1)))],
                u: ['u = s_n - \\tfrac{a}{2}(2n - 1)', '{sn} - \\tfrac{{a}}{2} \\times (2 \\times {n} - 1)', x => R.sub(x.sn, R.mul(R.div(x.a, R.of(2)), R.sub(R.mul(R.of(2), x.n), R.of(1))))]
            },
            confusions: ['s_n = un + \\tfrac{1}{2}an^2', 's_n = u + an', 's_n = u + \\tfrac{a}{2}(n - 1)']
        },
        eq_avg: {
            grade: 11, name: 'average-velocity equation of motion', latex: 's = \\dfrac{u + v}{2}\\, t', subject: 's',
            ask: 'With uniform acceleration, how is displacement found from initial velocity u, final velocity v and time t?',
            about: 'uniform acceleration when u, v and t are known (no a needed)',
            vars: { s: ['displacement', L], u: ['initial velocity', V], v: ['final velocity', V], t: ['time', T] },
            solve: {
                s: ['s = \\dfrac{u + v}{2}\\, t', '\\dfrac{{u} + {v}}{2} \\times {t}', x => R.mul(R.div(R.add(x.u, x.v), R.of(2)), x.t)],
                t: ['t = \\dfrac{2s}{u + v}', '\\dfrac{2 \\times {s}}{{u} + {v}}', x => R.div(R.mul(R.of(2), x.s), R.add(x.u, x.v))],
                v: ['v = \\dfrac{2s}{t} - u', '\\dfrac{2 \\times {s}}{{t}} - {u}', x => R.sub(R.div(R.mul(R.of(2), x.s), x.t), x.u)],
                u: ['u = \\dfrac{2s}{t} - v', '\\dfrac{2 \\times {s}}{{t}} - {v}', x => R.sub(R.div(R.mul(R.of(2), x.s), x.t), x.v)]
            },
            confusions: ['s = (u + v)\\, t', 's = \\dfrac{v - u}{2}\\, t', 's = \\dfrac{u + v}{t}']
        }
    };
    Object.entries(FORMULAS).forEach(([id, F]) => { F.id = id; });

    function substitute(template, vals) {
        return template.replace(/\{(\w+)\}(\^2)?/g, (all, sym, pow) => {
            if (!vals[sym]) return all;   // a LaTeX group such as 	frac{1}{2}, not a symbol
            const x = vals[sym].v, t = tex(x) + (vals[sym].unit === '°' ? '^\\circ' : '');
            const wrap = val(x) < 0 || (pow && !/^\d+(\.\d+)?$/.test(t));
            return (wrap ? `\\left(${t}\\right)` : t) + (pow || '');
        });
    }

    M.def('formula', {
        grade: 7, title: 'Use a formula', use_when: 'solve a formula for one unknown: rearrange, make the units match, substitute, calculate',
        params: {
            formula: { type: 'any', required: true, desc: `one of ${Object.keys(FORMULAS).join(', ')}` },
            find: { type: 'any', required: true, desc: 'the unknown symbol' },
            given: { type: 'any', required: true, desc: '{symbol: quantity} for every other symbol' },
            want: { type: 'any', desc: 'unit for the answer, e.g. "m"' }
        },
        validate({ formula, find, given, want }) {
            const F = FORMULAS[formula];
            if (!F) return [`unknown formula "${formula}"`];
            if (!F.solve[find]) return [`${formula} cannot be solved for "${find}" (symbols: ${Object.keys(F.vars).join(', ')})`];
            const { out, errors } = readGiven(given, F);
            Object.keys(F.vars).filter(s => s !== find && !out[s] && !errors.some(e => e.startsWith(s))).forEach(s => errors.push(`given needs ${s} (${F.vars[s][0]})`));
            if (given && given[find] !== undefined) errors.push(`${find} is the unknown, so it cannot also be given`);
            if (want != null && (unitKey(want) === null || dimKey(UNITS[unitKey(want)].dim) !== dimKey(F.vars[find][1]))) errors.push(`want "${want}" is not a unit of ${F.vars[find][0]}`);
            return errors;
        },
        example: { formula: 'speed', find: 'd', given: { s: '30 km/h', t: '10 min' } },
        builds_on: ['convert'],
        solve(p, ctx) {
            const F = FORMULAS[p.formula], [rearranged, template, compute] = F.solve[p.find];
            const given = readGiven(p.given, F).out;
            const want = p.want != null ? unitKey(p.want) : null;
            ctx.step(`Use the ${F.name}: $${F.latex}$.`);
            if (p.find !== F.subject) ctx.step(`Rearrange for ${p.find} (${F.vars[p.find][0]}): $${rearranged}$.`);
            const sys = F.system || systemFor([...Object.values(given).map(q => q.unit), ...(want ? [want] : [])]);   // s_nth: n counts seconds
            const conversions = [], vals = {};
            for (const [sym, q] of Object.entries(given)) {
                const to = SYSTEMS[sys][dimKey(UNITS[q.unit].dim)];
                if (to === q.unit || val(q.v) === 0) { vals[sym] = { v: q.v, unit: to }; continue; }   // 0 is 0 in any unit
                const c = ctx.run('convert', { q, to });
                ctx.step(`Make the units match: change ${F.vars[sym][0]} ${qtxt(q)} to ${label(to)}. ${c.summary}.`, { uses: c, convert: sym });
                conversions.push({ sym, from: qtxt(q), to: label(to), value: c.value });
                vals[sym] = c.value;
            }
            const unit = SYSTEMS[sys][dimKey(F.vars[p.find][1])];
            let out = { v: compute(Object.fromEntries(Object.entries(vals).map(([k, q]) => [k, q.v]))), unit };
            ctx.step(`Substitute: $${M.qty.symTex && !['vr', 'sn', 'v'].includes(p.find) ? M.qty.symTex(p.find) : p.find === 'vr' ? 'v_{rel}' : p.find === 'vavg' ? '\\bar{v}' : p.find === 'sn' ? 's_n' : p.find.replace(/^(v)(\d|A|B)$/, '$1_$2')} = ${substitute(template, vals)} = ${qtex(out)}$${approx(out.v) ? `$${approx(out.v)}$` : ''}.`);
            if (want && want !== unit) {
                const c = ctx.run('convert', { q: out, to: want });
                ctx.step(`The answer is asked in ${label(want)}: ${c.summary}.`, { uses: c });
                out = c.value;
            }
            return { value: out, summary: `${p.find} = ${qtxt(out)}`, conversions, system: sys, formula: p.formula, find: p.find };
        }
    });

    /* ---------- trigonometry (angles in degrees) ---------- */
    function trig(fn, deg) {   // deg: an exact number of degrees or {f}
        const d = val(deg), r = d * Math.PI / 180;
        if ((fn === 'tan' && Math.abs(Math.cos(r)) < 1e-12) || (fn === 'cot' && Math.abs(Math.sin(r)) < 1e-12)) throw new Error(`${fn} ${short(d)}° is not defined`);
        const x = fn === 'sin' ? Math.sin(r) : fn === 'cos' ? Math.cos(r) : fn === 'tan' ? Math.tan(r) : Math.cos(r) / Math.sin(r);
        // 0, ±½, ±1 (and tan 45° = 1) come out exact; √2/2, √3/2, √3 stay decimals
        const h = Math.round(x * 2) / 2;
        return Math.abs(x - h) < 1e-12 ? rat(Math.round(x * 2), 2) : { f: x };
    }
    function atrig(fn, x) {   // inverse, in degrees; a whole number of degrees comes out exact
        const v = val(x);
        if ((fn === 'sin' || fn === 'cos') && Math.abs(v) > 1 + 1e-12) throw new Error(`${fn}⁻¹ of ${short(v)} does not exist: a sine or cosine is between −1 and 1`);
        const c = Math.max(-1, Math.min(1, v));
        const d = (fn === 'sin' ? Math.asin(c) : fn === 'cos' ? Math.acos(c) : fn === 'tan' ? Math.atan(v) : Math.atan2(1, v)) * 180 / Math.PI;
        return Math.abs(d - Math.round(d)) < 1e-7 ? rat(Math.round(d)) : { f: d };
    }

    /* ---------- reading MCQ options ---------- */
    function parseOption(text) {   // "\\( 45 \\, \\text{km/h} \\)", "$6.6 \\times 10^{-34}$ J s" → {v, unit}; null when not a plain quantity
        let s = String(text || '').replace(/\\\\/g, '\\').replace(/\\\(|\\\)|\$/g, ' ').replace(/\\left|\\right/g, '').trim();
        // degrees and minutes: 23^\circ 12' is 23.2°
        const dm = s.replace(/\^\s*\{?\s*\\circ\s*\}?|\\degree/g, '°').match(/^(\d+(?:\.\d+)?)\s*°\s*(\d+(?:\.\d+)?)\s*(?:'|′|\\prime|\^\{?\\prime\}?)\s*$/);
        if (dm) return { v: { f: +dm[1] + dm[2] / 60 }, unit: '°' };
        const fr = s.match(/^\\d?frac\s*\{?\s*(\d+)\s*\}?\s*\{?\s*(\d+)\s*\}?\s*(.*)$/);
        if (fr) s = `${fr[1]}/${fr[2]} ${fr[3]}`;
        // money is written before the number: "₹ 1200", "Rs. 1200"
        const cur = s.match(/^(₹|Rs\.?|INR)\s*(.*)$/i);
        if (cur) s = `${cur[2]} Rs`;
        s = sci(s.replace(/\\(text|mathrm)\s*\{\s*(-?[\d.]+)\s*\}/g, '$2'));
        const m = s.match(/^(-?\d+(?:\.\d+)?(?:\/\d+)?(?:e-?\d+)?)\s*(.*)$/i);
        if (!m) return null;
        const u = unitKey(m[2]);
        return u === null ? null : { v: num(m[1]), unit: u };
    }
    function matchOption(result, options, tol = 0.015) {
        const r = qty(result);
        return options.map((o, i) => {
            const q = parseOption(o);
            if (!q) return null;
            const x = q.unit === '' || r.unit === '' ? val(q.v) : sameDim(q.unit, r.unit) ? val(inUnit(q, r.unit).v) : null;
            const y = val(r.v);
            return x !== null && Math.abs(x - y) <= tol * Math.abs(y) + 1e-300 ? i : null;
        }).filter(i => i !== null);
    }

    /* ---------- unit_chain check (explainers.js draws it; notes_core.see_problems checks it through seetools.js) ---------- */
    // Each factor must be one: top and bottom the same amount (2 cm / 1 m is not). The start and the result must be the
    // same quantity. Units are the explainer's space-separated tokens ("km h^-1", "cm^3"); "in" there means inch.
    const DIM_NAMES = ['length', 'mass', 'time', 'current', 'temperature', 'amount', 'money', 'angle'];
    const dimName = d => d.every(x => !x) ? 'a pure number' : d.map((x, i) => x ? `${DIM_NAMES[i]}${x === 1 ? '' : sup(x)}` : '').filter(Boolean).join(' ');
    function chainQty(q, where, out) {
        if (!q || q.value == null || q.value === '' || !Number.isFinite(+q.value)) { out.push(`${where}: needs a numeric value`); return null; }
        const raw = String(q.unit == null ? '' : q.unit).trim();
        const k = unitKey(raw.split(/\s+/).map(t => t.replace(/^in(?=\^|$)/, 'inch')).join(' '));
        if (k === null) { out.push(`${where}: '${raw}' is not a unit the quantity engine knows (math-quantity.js); use a known spelling or add the unit there`); return null; }
        if (UNITS[k].tokens.some(([t]) => t === '°C')) { out.push(`${where}: °C is an offset scale (0 °C = 273.15 K), so it cannot be converted by multiplying factors; use K`); return null; }
        return { value: +q.value, raw, unit: k, si: +q.value * val(UNITS[k].f), dim: UNITS[k].dim };
    }
    const chainTxt = q => `${short(q.value)}${q.raw ? ' ' + q.raw : ''}`;
    function chainProblems(d, tol = 5e-3) {
        const out = [], fs = (d && d.factors) || [];
        if (!d || !d.start || !d.result) return ['needs start and result, each {value, unit}'];
        if (!fs.length) return ['needs at least one factor'];
        const start = chainQty(d.start, 'start', out), result = chainQty(d.result, 'result', out);
        const near = (a, b) => Math.abs(a - b) <= tol * Math.max(Math.abs(a), Math.abs(b));
        fs.forEach((f, i) => {
            const w = `factor ${i + 1}`, n = chainQty(f && f.num, `${w} top`, out), dn = chainQty(f && f.den, `${w} bottom`, out);
            if (!n || !dn) return;
            if (dn.value === 0) { out.push(`${w}: the bottom is zero`); return; }
            if (dimKey(n.dim) !== dimKey(dn.dim)) {
                out.push(`${w}: ${chainTxt(n)} is ${dimName(n.dim)} but ${chainTxt(dn)} is ${dimName(dn.dim)}; a conversion factor needs the same kind of quantity on top and bottom`);
            } else if (!near(n.si, dn.si)) {
                const right = dn.si / val(UNITS[n.unit].f);
                out.push(`${w}: ${chainTxt(n)} is not equal to ${chainTxt(dn)} (${chainTxt(dn)} = ${short(right)}${n.raw ? ' ' + n.raw : ''}), so the factor is not 1`);
            }
        });
        if (start && result) {
            if (dimKey(start.dim) !== dimKey(result.dim)) out.push(`start ${chainTxt(start)} is ${dimName(start.dim)} but result ${chainTxt(result)} is ${dimName(result.dim)}`);
            else if (!near(start.si, result.si)) out.push(`${chainTxt(start)} is not the same amount as ${chainTxt(result)} (${chainTxt(start)} = ${short(start.si / val(UNITS[result.unit].f))}${result.raw ? ' ' + result.raw : ''})`);
        }
        return out;
    }

    function formulaCatalog(ids) {
        return Object.values(FORMULAS).filter(F => !ids || ids.includes(F.id)).map(F => ({
            formula: F.id, name: F.name, latex: F.latex, use_when: F.about,
            symbols: Object.fromEntries(Object.entries(F.vars).map(([s, [n, d]]) => [s, `${n} (${SYSTEMS.SI[dimKey(d)] || '-'})`]))
        }));
    }

    M.qty = { trig, atrig, R, num, rat, val, tex, txt, approx, qty, qtex, qtxt, unitKey, UNITS, inUnit, FORMULAS, formulaCatalog, parseOption, matchOption, chainProblems, label, SYSTEMS, systemFor, dimKey, unitFor, unitTokens, DIM, D, sci };
})(typeof window !== 'undefined' ? window : globalThis);
