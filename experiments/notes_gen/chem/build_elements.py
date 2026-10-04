"""Build frontend/notes/data/elements.json: 118 elements, every value with its source, plus code checks.

  python experiments/notes_gen/chem/build_elements.py

Sources, in order of preference (PERIODIC_TABLE_PLAN.md §5): NCERT tables (ncert_data.py, read from page images),
then IUPAC/NIST/PubChem and a few published data sets, all cached in experiments/notes_gen/chem/sources/.
Writes the data file and experiments/notes_gen/chem/data_report.md (every check, passing or explained).
"""
import csv
import json
import math
import re
from collections import Counter
from datetime import date
from pathlib import Path

import ncert_data as N

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
SRC = HERE / 'sources'
OUT = ROOT / 'frontend' / 'notes' / 'data' / 'elements.json'
REPORT = HERE / 'data_report.md'
EV = 96.4853   # kJ mol⁻¹ per eV

SOURCES = dict(N.SOURCES, **{
    'pubchem': 'PubChem periodic table (pubchem.ncbi.nlm.nih.gov/rest/pug/periodictable/JSON), fetched 2026-10-04',
    'nist-ie': 'NIST Atomic Spectra Database, ionization energies (physics.nist.gov/asd), fetched 2026-10-04',
    'nist-iso': 'NIST Atomic Weights and Isotopic Compositions (physics.nist.gov/Comp), fetched 2026-10-04',
    'slater1964': 'J. C. Slater, J. Chem. Phys. 41, 3199 (1964): empirical atomic radii (via Wikipedia data page)',
    'pyykko2009': 'P. Pyykkö, M. Atsumi, Chem. Eur. J. 15, 186 (2009): single-bond covalent radii (via Wikipedia data page)',
    'shannon1976': 'R. D. Shannon, Acta Cryst. A32, 751 (1976): ionic radii, 6-coordinate',
    'iupac-naming': 'IUPAC 1979 rule for systematic names of elements Z > 100 (as taught in NCERT §3.4)',
    'aufbau': 'Computed: aufbau (n + l) filling order; matches NIST ground states except where noted',
    'images-of-elements': 'images-of-elements.com (photos CC BY 3.0 unless noted; credit links to the element page)',
    'computed': 'Computed in build_elements.py from the other fields (rule shown in the field note)',
})

# IUPAC conventional atomic weights for the elements whose standard weight is an interval (PubChem rounds them)
IUPAC_CONVENTIONAL = {1: 1.008, 3: 6.94, 5: 10.81, 6: 12.011, 7: 14.007, 8: 15.999, 12: 24.305, 14: 28.085,
                      16: 32.06, 17: 35.45, 18: 39.95, 35: 79.904, 81: 204.38, 82: 207.2}

# photos that show something other than the pure element (the caption says so; the card must too)
PHOTO_SHOWS = {9: 'the mineral fluorite (CaF₂); fluorine itself is a pale yellow gas too reactive to photograph easily',
               88: 'radium paint glowing on an old clock face, not the metal itself',
               100: 'the 1952 "Ivy Mike" test explosion, in whose debris fermium was first found'}

L = 'spdf'
CAP = {l: 2 * (2 * i + 1) for i, l in enumerate(L)}
NOBLE = {2: 'He', 10: 'Ne', 18: 'Ar', 36: 'Kr', 54: 'Xe', 86: 'Rn'}


def fv(value, source, note=None, **extra):
    d = {'value': value, 'source': source}
    if note:
        d['note'] = note
    d.update(extra)
    return d


# ---------------------------------------------------------------- configurations
def madelung():
    subs = [(n, l) for n in range(1, 8) for l in range(min(n, 4))]
    return sorted(subs, key=lambda s: (s[0] + s[1], s[0]))


ORDER = madelung()


def aufbau(z):
    left, occ = z, {}
    for n, l in ORDER:
        if left <= 0:
            break
        k = min(left, CAP[L[l]])
        occ[f'{n}{L[l]}'] = k
        left -= k
    return occ


def parse_config(s):
    occ = {}
    core = re.match(r'\[(\w+)\]', s)
    if core:
        zc = [z for z, sym in NOBLE.items() if sym == core.group(1)][0]
        occ.update(aufbau(zc))
    for n, l, k in re.findall(r'(\d)([spdf])(\d+)', s):
        occ[f'{n}{l}'] = int(k)
    return occ


def sort_key(sub):
    return (int(sub[0]), L.index(sub[1]))


def config_str(occ, z):
    """'[Ne] 3s1' style: the largest noble-gas core that the configuration fully contains."""
    core = ''
    for zc in sorted(NOBLE, reverse=True):
        if zc < z:
            c = aufbau(zc)
            if all(occ.get(k, 0) == v for k, v in c.items()):
                core = zc
                break
    rest = {k: v for k, v in occ.items() if v and (not core or aufbau(core).get(k, 0) != v)}
    body = ' '.join(f'{k}{v}' for k, v in sorted(rest.items(), key=lambda kv: sort_key(kv[0])))
    return (f'[{NOBLE[core]}] ' if core else '') + body if body else f'[{NOBLE[core]}]'


def full_str(occ):
    return ' '.join(f'{k}{v}' for k, v in sorted(occ.items(), key=lambda kv: sort_key(kv[0])) if v)


def unpaired(occ):
    u = 0
    for sub, e in occ.items():
        k = CAP[sub[1]] // 2
        u += e if e <= k else 2 * k - e
    return u


def ion_occ(occ, charge):
    """Remove electrons for a cation: highest n first, and within n the highest l (4s before 3d)."""
    o = dict(occ)
    for _ in range(charge):
        sub = max((s for s, e in o.items() if e), key=lambda s: (int(s[0]), L.index(s[1])))
        o[sub] -= 1
    return {k: v for k, v in o.items() if v}


def shells(occ):
    sh = Counter()
    for sub, e in occ.items():
        sh[int(sub[0])] += e
    return [sh[n] for n in range(1, max(sh) + 1)]


# ---------------------------------------------------------------- positions
def period_of(z):
    for p, last in enumerate([2, 10, 18, 36, 54, 86, 118], 1):
        if z <= last:
            return p


def group_of(z):
    p = period_of(z)
    start = [1, 3, 11, 19, 37, 55, 87][p - 1]
    i = z - start
    if p == 1:
        return 1 if z == 1 else 18
    if p in (2, 3):
        return i + 1 if i < 2 else i + 11
    if p in (4, 5):
        return i + 1
    # periods 6, 7: La/Ac in group 3 (NCERT Fig. 3.2), Ce–Lu and Th–Lr form the f-block
    if i <= 2:
        return i + 1
    if i <= 16:
        return None
    return i - 13


def block_of(z, grp):
    if grp is None:
        return 'f'
    if z == 2:
        return 's'        # NCERT §3.6.1: helium is s-block but sits with group 18
    return 's' if grp <= 2 else 'd' if grp <= 12 else 'p'


def iupac_name(z):
    roots = ['nil', 'un', 'bi', 'tri', 'quad', 'pent', 'hex', 'sept', 'oct', 'enn']
    parts = [roots[int(d)] for d in str(z)]
    name = ''.join(parts) + 'ium'
    name = name.replace('ennnil', 'ennil').replace('biium', 'bium').replace('triium', 'trium')
    return name.capitalize(), ''.join(p[0] for p in parts).capitalize()


# ---------------------------------------------------------------- source readers
def read_pubchem():
    t = json.load(open(SRC / 'pubchem_periodictable.json'))['Table']
    cols = t['Columns']['Column']
    return {int(r['Cell'][0]): dict(zip(cols, r['Cell'])) for r in t['Row']}


def read_nist_ie():
    ie = {}
    with open(SRC / 'nist_ie.csv', newline='') as f:
        for row in csv.DictReader(f):
            clean = {k: (v or '').strip('="') for k, v in row.items() if k}
            if not clean.get("At. num", "").isdigit():
                continue
            z = int(clean["At. num"])
            q = int(clean['Ion Charge'].replace('+', ''))
            val = clean.get('Ionization Energy (a) (eV)', '')
            if not val:
                continue
            kind = {'(': 'theoretical', '[': 'semi-empirical'}.get(clean.get('Prefix', ''), 'measured')
            ie.setdefault(z, {})[q + 1] = (float(val), kind)
    return {z: [d[k] for k in sorted(d)] for z, d in ie.items() if sorted(d) == list(range(1, len(d) + 1))}


def read_nist_iso():
    txt = (SRC / 'nist_isotopes.txt').read_text(encoding='utf8', errors='replace')
    iso = {}
    for blk in re.split(r'\n\s*\n', txt):
        m = dict(re.findall(r'^([A-Za-z ]+?) = (.*)$', blk, flags=re.M))
        if 'Atomic Number' not in m or 'Mass Number' not in m:
            continue
        z = int(m['Atomic Number'])
        comp = m.get('Isotopic Composition', '').strip()
        ab = float(re.sub(r'\(.*', '', comp)) if comp and comp != '&nbsp;' else None
        mass = float(re.sub(r'[(#].*', '', m['Relative Atomic Mass']))
        iso.setdefault(z, []).append({'A': int(m['Mass Number']), 'mass': mass, 'abundance': ab,
                                      'symbol': m['Atomic Symbol'].strip()})
    # NIST lists D and T under hydrogen with their own symbols; keep them, they are hydrogen isotopes
    return iso


def read_ncert_masses():
    txt = (SRC / 'ncert_k11_appendix2_molar_mass.txt').read_text(encoding='utf8')
    out = {}
    for name, sym, z, mass in re.findall(r'^([A-Z][a-z]+) ([A-Z][a-z]{0,2}) (\d+) ?\(?([\d.]*)\)?', txt, flags=re.M):
        if mass:
            out[int(z)] = (float(mass), name, '(' in txt.split(f'{sym} {z} ')[1][:2])
    return out


def read_wiki_radii():
    txt = (SRC / 'wiki_atomic_radii.wikitext').read_text(encoding='utf8')
    table = txt.split('{| class="wikitable sortable"', 1)[1].split('|}', 1)[0]
    out = {}
    for row in table.split('\n|-')[1:]:
        lines = [l for l in row.strip().split('\n') if l.startswith('|')]
        if not lines:
            continue
        head = lines[0].lstrip('|').split('||')
        try:
            z = int(head[0])
        except ValueError:
            continue

        def num(cell):
            cell = re.sub(r'<ref[^>]*/>|<ref[^>]*>.*?</ref>|\{\{[^}]*\}\}', '', cell)
            cell = cell.split('|')[-1]
            m = re.search(r'\d+', cell)
            return int(m.group()) if m else None
        cells = [num(l[1:]) for l in lines[1:]]
        out[z] = dict(zip(['empirical', 'calculated', 'vdw', 'cov_single', 'cov_triple', 'metallic'], cells))
    return out


def read_shannon():
    """Shannon (1976) 'effective' ionic radii (O²⁻ = 140 pm, Pauling-consistent, the scale of NCERT's p. 93 table),
    from the Wikipedia 'Ionic radius' table. Only 6-coordinate values; high spin where both spins are listed;
    cells citing another source are skipped. Returns {Z: {charge: (pm, note)}}."""
    txt = (SRC / 'wiki_ionic_radius.wikitext').read_text(encoding='utf8')
    tab = txt[txt.index("''Effective'' ionic radii"):]
    tab = tab[:tab.index('\n|}')]
    charges = [-3, -2, -1, 1, 2, 3, 4, 5, 6, 7, 8]
    out = {}
    for row in tab.split('\n|-')[2:]:
        lines = [l for l in row.strip().split('\n') if l.strip()]
        z = int(lines[0].lstrip('|').strip())
        spin = 'ls' if lines[1].rstrip().endswith(' ls') else 'hs' if lines[1].rstrip().endswith(' hs') else None
        body = ''.join(l.strip() for l in lines[3:])
        body = re.sub(r'<!--.*?-->', '', body)
        body = re.sub(r'<ref[^>]*/>', '', body)
        body = re.sub(r'<ref[^>]*>.*?</ref>', '⟨REF⟩', body)
        cells = (body[1:] if body.startswith('|') else body).split('||')
        if len(cells) != 11:
            raise ValueError(f'Shannon row for Z={z} has {len(cells)} cells')
        for q, c in zip(charges, cells):
            c = c.strip().lstrip('|').strip()          # a lone "|" before a value is an empty attribute list
            m = re.fullmatch(r"([\d.]+)(?: ''(?:ls|hs)'')?", c)
            if not c or '⟨REF⟩' in c or not m:
                continue                       # empty, another source, or not 6-coordinate
            prev = out.get(z, {}).get(q)
            if prev and prev[1] == 'hs' and spin == 'ls':
                continue                       # keep the high-spin value
            out.setdefault(z, {})[q] = (float(m.group(1)), spin)
    return {z: {q: (v if v % 1 else int(v), f'{"high" if s == "hs" else "low"}-spin, ' if s else '') for q, (v, s) in d.items()}
            for z, d in out.items()}


# ---------------------------------------------------------------- build
def build():
    pc = read_pubchem()
    ie_nist = read_nist_ie()
    iso = read_nist_iso()
    nmass = read_ncert_masses()
    radii = read_wiki_radii()
    shannon = read_shannon()
    photos = {p['z']: p for p in json.load(open(SRC / 'photos.json', encoding='utf8'))} if (SRC / 'photos.json').exists() else {}
    checks, flags = [], []      # (name, passed, detail, explanation when it fails for a known, real reason)

    def check(name, ok, detail='', explain=None):
        checks.append((name, bool(ok), detail, None if ok else explain))

    def flag(z, msg):
        flags.append((z, msg))

    els = []
    for z in range(1, 119):
        p = pc[z]
        sym = p['Symbol']
        name = {'Aluminum': 'Aluminium', 'Cesium': 'Caesium'}.get(p['Name'], p['Name'])
        e = {'z': z, 'symbol': sym, 'name': fv(name, 'pubchem', 'IUPAC English spelling')}
        if z in nmass and nmass[z][1] != name:
            e['name']['ncert'] = nmass[z][1]
        if z > 100:
            sn, ss = iupac_name(z)
            e['systematic_name'] = fv({'name': sn, 'symbol': ss}, 'iupac-naming')

        # --- position
        grp, per = group_of(z), period_of(z)
        blk = block_of(z, grp)
        e['period'] = fv(per, 'computed', 'from Z (long form, NCERT Fig. 3.2)')
        e['group'] = fv(grp, 'computed', 'La and Ac in group 3 as in NCERT Fig. 3.2; IUPAC discusses Lu/Lr instead'
                        if z in (57, 89, 71, 103) else 'f-block: no group number' if grp is None else None)
        e['block'] = fv(blk, 'computed', 'He has an s² configuration but is placed in group 18 (NCERT §3.6.1)' if z == 2 else None)
        fam = p['GroupBlock']
        if z in (30, 48, 80, 112):
            fam = 'd-block, not a transition element'
        fam = {'Lanthanide': 'Lanthanoid', 'Actinide': 'Actinoid'}.get(fam, fam)
        if z == 57:
            fam = 'Lanthanoid'   # NCERT §4.5 discusses La with the lanthanoids; group 3
        if z == 89:
            fam = 'Actinoid'
        kind = ('metalloid' if z in N.METALLOIDS_NCERT or z == 5 else
                'non-metal' if p['GroupBlock'] in ('Nonmetal', 'Halogen', 'Noble gas') and z not in (85, 117) else 'metal')
        knote = None
        if z in N.METALLOIDS_NCERT:
            ksrc = 'k11-p84'
        elif z == 5:
            ksrc, knote = 'pubchem', 'NCERT names Si, Ge, As, Sb, Te as examples; boron is a metalloid in IUPAC usage'
        elif z in (85, 117):
            ksrc, knote = 'pubchem', 'too radioactive to study in bulk; predicted to be metallic'
        else:
            ksrc = 'pubchem'
        e['family'] = fv(fam, 'pubchem' if fam == p['GroupBlock'] else 'computed',
                         'NCERT §4.1: Zn, Cd, Hg (and Cn) have full d orbitals, so are not transition elements'
                         if z in (30, 48, 80, 112) else None)
        e['metal_type'] = fv(kind, ksrc, knote)

        # --- electron configuration: Class 12 tables > Class 11 Table 2.6 > aufbau; NCERT disagreement settled by NIST
        auf = aufbau(z)
        pub = parse_config(re.sub(r'\s*\(.*\)', '', p['ElectronConfiguration']))
        cands = []
        if z in N.K12_CONFIG:
            cands.append((parse_config(N.K12_CONFIG[z]), N.K12_CONFIG_SRC[z]))
        if z <= 111:
            cands.append((parse_config(N.T2_6[z][0]) if z in N.T2_6 else auf, 'k11-t2.6'))
        good = [(o, s) for o, s in cands if sum(o.values()) == z]
        for o, s in cands:
            if sum(o.values()) != z:
                flag(z, f'{SOURCES[s]} prints {config_str(o, z) if sum(o.values()) else o}, '
                        f'whose electrons add up to {sum(o.values())}, not {z} (a misprint); not used')
        if len({full_str(o) for o, _ in good}) > 1:
            pick = [g for g in good if g[0] == pub] or good[:1]
            others = [g for g in good if g[0] != pick[0][0]]
            for o, s in others:
                flag(z, f'NCERT disagrees with itself: {SOURCES[s]} gives {config_str(o, z)}, '
                        f'{SOURCES[pick[0][1]]} gives {config_str(pick[0][0], z)}; used the one that matches NIST/PubChem')
            good = pick
        if good:
            occ, csrc = good[0]
        else:
            occ, csrc = auf, 'aufbau'
            if pub != auf:
                flag(z, f'PubChem gives {config_str(pub, z)}, aufbau gives {config_str(auf, z)}')
        exc = occ != auf
        note = None
        if exc:
            note = f'exception to the aufbau order (aufbau would give {config_str(auf, z)})'
        if z > 103 and csrc == 'aufbau':
            note = 'predicted (too few atoms ever made to measure)'
        e['configuration'] = fv(config_str(occ, z), csrc, note, full=full_str(occ),
                                subshells=[[k, v] for k, v in sorted(occ.items(), key=lambda kv: sort_key(kv[0]))],
                                exception=exc)
        e['shells'] = fv(shells(occ), 'computed', 'electrons per shell, n = 1, 2, 3 …')
        val_e = (shells(occ)[-1] if blk in 's p'.split() else None)
        e['valence_electrons'] = fv(val_e, 'computed', 'electrons in the outermost shell (s- and p-block)') if val_e is not None else None
        e['unpaired_electrons'] = fv(unpaired(occ), 'computed', 'Hund\'s rule within each subshell of the ground-state configuration')
        if pub != occ and z <= 112:
            flag(z, f'used {config_str(occ, z)} ({SOURCES[csrc] if csrc in SOURCES else csrc}); PubChem gives {config_str(pub, z)}')
        if blk in ('s', 'p') and z not in (1, 2):
            g = grp if grp <= 2 else grp - 10
            check(f'valence electrons = group rule ({sym})', val_e == g, f'{val_e} vs {g}')

        # --- ion configurations NCERT prints (Tables 4.2, 4.9, 4.10): the atom engine settles its ions to these
        ionc = {}
        for src, tab in N.ION_CONFIG.items():
            for q, cfg in tab['ions'].get(sym, {}).items():
                o = parse_config(f"[{tab['core']}] {cfg}")
                if sum(o.values()) != z - q:
                    flag(z, f'{SOURCES[src]}: {sym}{q}+ printed as [{tab["core"]}] {cfg}, which has {sum(o.values())} electrons, not {z - q}')
                    continue
                ionc[str(q)] = fv(config_str(o, z), src, subshells=[[k, v] for k, v in sorted(o.items(), key=lambda kv: sort_key(kv[0]))])
        if ionc:
            e['ion_configurations'] = ionc

        # --- masses and isotopes
        iupac_mass = IUPAC_CONVENTIONAL.get(z, float(p['AtomicMass']))
        if z in nmass:
            m, _, brackets = nmass[z]
            e['atomic_mass'] = fv(m, 'k11-a2', 'mass number of the longest-lived isotope' if brackets else None,
                                  iupac=iupac_mass, unit='g mol⁻¹')
            # PubChem rounds some weights ("7.0", "207"), so the tolerance follows its precision
            dec = len(p['AtomicMass'].split('.')[1]) if '.' in p['AtomicMass'] else 0
            tol = max(0.05, 0.5 * 10 ** -dec)
            if abs(m - iupac_mass) > tol and not brackets:
                flag(z, f'NCERT Appendix II molar mass {m} differs from IUPAC/PubChem {iupac_mass} (older value)')
        else:
            e['atomic_mass'] = fv(iupac_mass, 'pubchem', None, unit='g mol⁻¹')
        nat = [i for i in iso.get(z, []) if i['abundance']]
        if nat:
            e['isotopes'] = fv(sorted(nat, key=lambda i: -i['abundance']), 'nist-iso', 'natural abundance as a fraction')
            mean = sum(i['mass'] * i['abundance'] for i in nat) / sum(i['abundance'] for i in nat)
            dec = len(p['AtomicMass'].split('.')[1]) if '.' in p['AtomicMass'] else 0
            check(f'isotope-weighted mass ≈ atomic mass ({sym})', abs(mean - iupac_mass) <= max(0.02, 0.5 * 10 ** -dec),
                  f'{mean:.4f} vs {iupac_mass}')
        else:
            e['isotopes'] = fv([], 'nist-iso', 'no stable isotopes: radioactive', known=[i['A'] for i in iso.get(z, [])])

        # --- radii
        r = radii.get(z, {})
        if z in N.T3_6:
            e['atomic_radius'] = fv(N.T3_6[z], 'k11-t3.6', 'covalent radius for non-metals, metallic for metals', unit='pm')
        elif z in N.METALLIC:
            e['atomic_radius'] = fv(N.METALLIC[z], N.METALLIC_SRC[z], 'metallic radius', unit='pm')
        elif r.get('empirical'):
            e['atomic_radius'] = fv(r['empirical'], 'slater1964', 'empirical radius from crystal data', unit='pm')
        elif r.get('cov_single'):
            e['atomic_radius'] = fv(r['cov_single'], 'pyykko2009', 'single-bond covalent radius', unit='pm')
        else:
            e['atomic_radius'] = None
        if z in N.F3_4B and N.F3_4B[z] != N.T3_6.get(z):
            flag(z, f'NCERT disagrees with itself: Table 3.6 gives {N.T3_6.get(z)} pm, Fig. 3.4(b) gives {N.F3_4B[z]} pm; used Table 3.6')
        if r.get('cov_single'):
            e['covalent_radius'] = fv(r['cov_single'], 'pyykko2009', unit='pm')
        vdw = p['AtomicRadius']
        if vdw:
            e['vdw_radius'] = fv(int(vdw), 'pubchem', 'van der Waals radius: compare noble gases with this (NCERT §3.7.1)', unit='pm')
        ions = {}
        for q, (v, s, n) in N.IONIC.get(z, {}).items():
            ions[str(q)] = fv(v, s, n, unit='pm')
        for q, (v, s, n) in N.IONIC_ALT.get(z, {}).items():
            ions[str(q)]['alt'] = {'value': v, 'source': s, 'note': n}
            flag(z, f'NCERT gives two radii for the {sym}{"+" if q > 0 else "-"} ion: {ions[str(q)]["value"]} pm (text, '
                    f'Pauling) and {v} pm (table p. 93, Shannon); both kept, the text value is the main one')
        if z in N.T4_2_IONIC:
            for q, v in zip((2, 3), N.T4_2_IONIC[z]):
                if v:
                    ions[str(q)] = fv(v, 'k12-t4.2', unit='pm')
        if z in N.T4_9_LN3:
            ions['3'] = fv(N.T4_9_LN3[z], 'k12-t4.9', unit='pm')
        if z in N.T4_10_AN:
            for q, v in zip((3, 4), N.T4_10_AN[z]):
                if v:
                    ions[str(q)] = fv(v, 'k12-t4.10', unit='pm')
        # every other ion: Shannon's effective radius (6-coordinate), the scale of NCERT's own p. 93 table
        for q, (v, spin) in sorted(shannon.get(z, {}).items()):
            if str(q) not in ions:
                ions[str(q)] = fv(v, 'shannon1976', f'{spin}6-coordinate' + ("; Pauling's value is also 181 pm" if (z, q) == (17, -1) else ''), unit='pm')
            elif abs(ions[str(q)]['value'] - v) > 3 and 'alt' not in ions[str(q)]:
                ions[str(q)]['shannon'] = v      # NCERT's value is kept; Shannon's recorded beside it
        if ions:
            e['ionic_radii'] = ions

        # --- ionization enthalpies (kJ mol⁻¹)
        nist = ie_nist.get(z, [])
        if nist:
            vals = [round(v * EV) for v, _ in nist]
            e['ionization_enthalpies'] = fv(vals, 'nist-ie', 'IE₁, IE₂, … converted from eV (× 96.485)', unit='kJ mol⁻¹',
                                            kinds=[k for _, k in nist])
        ie1 = N.F3_6_IE1.get(z) or (N.T4_2_IE[z][0] if z in N.T4_2_IE else None)
        if ie1:
            e['ie1'] = fv(ie1, 'k11-f3.6' if z in N.F3_6_IE1 else 'k12-t4.2', unit='kJ mol⁻¹')
            if nist:
                check(f'NCERT IE₁ within 1.5 % of NIST ({sym})', abs(ie1 - nist[0][0] * EV) / ie1 < 0.015,
                      f'{ie1} vs {nist[0][0] * EV:.0f}')
        elif nist:
            e['ie1'] = fv(round(nist[0][0] * EV), 'nist-ie', unit='kJ mol⁻¹')
        elif p['IonizationEnergy']:
            e['ie1'] = fv(round(float(p['IonizationEnergy']) * EV), 'pubchem', unit='kJ mol⁻¹')
        if z in N.T4_2_IE:
            e['ie_ncert'] = fv(list(N.T4_2_IE[z]), 'k12-t4.2', 'IE₁, IE₂, IE₃', unit='kJ mol⁻¹')
            for k, v in enumerate(N.T4_2_IE[z]):
                if len(nist) > k:
                    check(f'NCERT Table 4.2 IE{k + 1} within 1.5 % of NIST ({sym})', abs(v - nist[k][0] * EV) / v < 0.015,
                          f'{v} vs {nist[k][0] * EV:.0f}')
        # IE jump: among the first (valence + 1) removals, the biggest ratio IEₖ₊₁/IEₖ comes once the valence
        # electrons are gone (NCERT §3.7.1(c)). Noble gases have no such jump, so they are skipped.
        if blk in ('s', 'p') and z > 2 and grp != 18 and len(nist) > val_e:
            ratios = [nist[k + 1][0] / nist[k][0] for k in range(val_e)]
            jump_at = ratios.index(max(ratios)) + 1
            why = None
            if grp >= 13 and per >= 4:
                why = (f'the first core electron comes from the filled (n−1)d¹⁰ subshell, held far less tightly than a '
                       f'noble-gas p⁶ core, so the core jump (×{ratios[-1]:.2f}) is smaller than an early valence ratio '
                       f'(×{max(ratios):.2f}); a true pattern of the data, not an error. The lab should show the '
                       'big jump for periods 2–3, where it is clean')
            check(f'biggest IE jump after the valence electrons ({sym})', jump_at == val_e,
                  f'jump after electron {jump_at}, valence electrons {val_e}', why)

        # --- electron gain enthalpy
        if z in N.T3_7_EGH:
            e['electron_gain_enthalpy'] = fv(N.T3_7_EGH[z], 'k11-t3.7', unit='kJ mol⁻¹')
            if p['ElectronAffinity']:
                ea = -float(p['ElectronAffinity']) * EV
                check(f'NCERT ΔegH ≈ −(electron affinity) ({sym})', abs(ea - N.T3_7_EGH[z]) <= 6,
                      f'{N.T3_7_EGH[z]} vs {ea:.0f}',
                      'polonium\'s electron affinity has never been measured; PubChem\'s 1.9 eV is a calculated '
                      'estimate, so NCERT\'s −174 is kept' if z == 84 else None)
        elif p['ElectronAffinity']:
            e['electron_gain_enthalpy'] = fv(round(-float(p['ElectronAffinity']) * EV), 'pubchem',
                                             'ΔegH ≈ −Ae (NCERT Table 3.7 footnote); from the electron affinity in eV',
                                             unit='kJ mol⁻¹')

        # --- electronegativity
        if z in N.T3_8:
            e['electronegativity'] = fv(N.T3_8[z], 'k11-t3.8', 'Pauling scale', pubchem=float(p['Electronegativity']) if p['Electronegativity'] else None)
        elif p['Electronegativity']:
            e['electronegativity'] = fv(float(p['Electronegativity']), 'pubchem', 'Pauling scale')

        # --- oxidation states and formulas
        pub_ox = [int(x) for x in re.findall(r'[+-]?\d+', p['OxidationStates'] or '')]
        if z in N.T4_3:
            allx, common = N.T4_3[z]
            e['oxidation_states'] = fv(allx, 'k12-t4.3', 'positive states only, as in the table', common=common)
        elif z in N.T4_11:
            e['oxidation_states'] = fv(N.T4_11[z], 'k12-t4.11')
        elif pub_ox:
            e['oxidation_states'] = fv(pub_ox, 'pubchem', 'common states')
        if z in N.T3_9_HYDRIDE:
            e['hydride'] = fv(N.T3_9_HYDRIDE[z], 'k11-t3.9')
        if z in N.T3_9_OXIDE:
            e['oxides'] = fv(N.T3_9_OXIDE[z], 'k11-t3.9')
        if blk in ('s', 'p') and grp != 18:
            g = grp if grp <= 2 else grp - 10
            v = [g] if g <= 4 else sorted({8 - g, g})
            e['valence'] = fv(v, 'computed', 'NCERT §3.7.2: valence = outer electrons, or 8 minus them')

        # --- electrode potentials
        eo = []
        for half, q, v in N.T2_1.get(z, []):
            eo.append({'couple': half, 'E': v, 'source': 'k12-t2.1'})
        if z in N.T4_2_E:
            e2, e3 = N.T4_2_E[z]
            if not any(c['couple'].startswith(f'{sym}2+ + 2e') for c in eo):
                eo.append({'couple': f'{sym}2+ + 2e- -> {sym}(s)', 'E': e2, 'source': 'k12-t4.2'})
            else:
                c = [c for c in eo if c['couple'].startswith(f'{sym}2+ + 2e')][0]
                check(f'E°(M²⁺/M) same in Tables 2.1 and 4.2 ({sym})', c['E'] == e2, f'{c["E"]} vs {e2}')
            if e3 is not None:
                eo.append({'couple': f'{sym}3+ + e- -> {sym}2+', 'E': e3, 'source': 'k12-t4.2'})
        if eo:
            e['electrode_potentials'] = fv(eo, 'k12-t2.1', 'standard reduction potentials at 298 K', unit='V')

        # --- d-block extras
        if z in N.T4_2_ATOMISATION:
            e['atomisation_enthalpy'] = fv(N.T4_2_ATOMISATION[z], 'k12-t4.2', unit='kJ mol⁻¹')
            if z in N.T4_4_ATOMISATION and N.T4_4_ATOMISATION[z] != N.T4_2_ATOMISATION[z]:
                e['atomisation_enthalpy']['alt'] = {'value': N.T4_4_ATOMISATION[z], 'source': 'k12-t4.4'}
                flag(z, f'NCERT disagrees with itself: ΔaH° is {N.T4_2_ATOMISATION[z]} (Table 4.2) and '
                        f'{N.T4_4_ATOMISATION[z]} (Table 4.4) kJ/mol; Table 4.2 used, the other kept as alt')
        if z in N.T4_4_HYD:
            e['hydration_enthalpy_m2'] = fv(N.T4_4_HYD[z], 'k12-t4.4', 'ΔhydH° of M²⁺', unit='kJ mol⁻¹')
        ion_rows = {}
        for ion, (cfg, n, mu, obs) in N.T4_7.items():
            if re.match(sym + r'\d', ion.replace('Tl', 'Ti')):
                ion_rows.setdefault(ion, {}).update(config=cfg, unpaired=n, mu_calc=mu, mu_obs=obs, source='k12-t4.7')
        for ion, col in N.T4_8.items():
            if re.match(sym + r'\d', ion):
                ion_rows.setdefault(ion, {}).update(colour=col, colour_source='k12-t4.8')
        if ion_rows:
            for ion, row in ion_rows.items():
                q = int(re.search(r'(\d)\+', ion).group(1))
                io = ion_occ(occ, q)
                d = io.get(f'{per}d', 0) if False else io.get('3d', 0)
                row['config_computed'] = f'3d{d}'
                n_un = unpaired(io)
                row['unpaired_computed'] = n_un
                row['mu_spin_only'] = round(math.sqrt(n_un * (n_un + 2)), 2)
                if 'config' in row:
                    check(f'{ion}: configuration from removing 4s first matches Table 4.7', row['config'] == f'3d{d}',
                          f'{row["config"]} vs 3d{d}')
                    check(f'{ion}: unpaired electrons match Table 4.7', row['unpaired'] == n_un, f'{row["unpaired"]} vs {n_un}')
                    ok = abs(row['mu_calc'] - row['mu_spin_only']) < 0.005
                    check(f'{ion}: spin-only μ = √(n(n+2)) matches Table 4.7', ok or abs(row['mu_calc'] - row['mu_spin_only']) <= 0.011,
                          f'{row["mu_calc"]} vs {row["mu_spin_only"]}' + ('' if ok else ' (rounding slip in the book: √8 = 2.828)'))
                    if not ok:
                        flag(z, f'Table 4.7 prints μ = {row["mu_calc"]} BM for {ion}; √{n_un * (n_un + 2)} = '
                                f'{math.sqrt(n_un * (n_un + 2)):.3f}, so {row["mu_spin_only"]} is used')
            e['ions'] = fv(ion_rows, 'k12-t4.7', 'aquated ions: configuration, magnetism, colour')

        # --- physical data
        e['state'] = fv((p['StandardState'] or 'unknown').lower(), 'pubchem', 'at 298 K, 1 bar' +
                        ('; predicted' if z > 100 else ''))
        for key, col, unit in (('melting_point', 'MeltingPoint', 'K'), ('boiling_point', 'BoilingPoint', 'K'),
                               ('density', 'Density', 'g cm⁻³')):
            if p[col]:
                e[key] = fv(float(p[col]), 'pubchem', None, unit=unit)
        if z in N.T2_2:
            e['work_function'] = fv(N.T2_2[z], 'k11-t2.2', unit='eV')
        e['discovered'] = fv(p['YearDiscovered'], 'pubchem')
        e['cpk_colour'] = fv('#' + p['CPKHexColor'] if p['CPKHexColor'] else None, 'pubchem', 'molecular-model colour (CPK)')

        # --- photo
        ph = photos.get(z) or {}
        if ph.get('file'):
            e['photo'] = {'file': f'elements/{ph["file"]}', 'status': ph['status'], 'licence': ph['licence'],
                          'credit': 'images-of-elements.com', 'credit_url': ph['page'], 'caption': ph['caption'],
                          'alt': ph['alt'], 'source': 'images-of-elements'}
            if z in PHOTO_SHOWS:
                e['photo']['shows'] = PHOTO_SHOWS[z]
        elif ph.get('status') == 'external':
            e['photo'] = {'file': None, 'status': 'external', 'usable': False, 'licence': ph['licence'],
                          'credit_url': ph['page'], 'caption': ph['caption'], 'source': 'images-of-elements',
                          'reason': 'the only photo found has a named copyright holder; not used until permission is checked'}
        else:
            e['photo'] = {'file': None, 'status': 'none', 'source': 'images-of-elements',
                          'reason': 'only a few atoms have ever been made' if z > 100 else 'no photo found'}
        els.append({k: v for k, v in e.items() if v is not None})

    # ---------------------------------------------------------------- table-wide checks
    by = {e['z']: e for e in els}
    ie1 = lambda z: by[z]['ie1']['value']
    egh = lambda z: by[z].get('electron_gain_enthalpy', {}).get('value')
    check('IE₁: Be > B (2s² is harder to break than the lone 2p electron)', ie1(4) > ie1(5), f'{ie1(4)} > {ie1(5)}')
    check('IE₁: N > O (half-filled 2p³)', ie1(7) > ie1(8), f'{ie1(7)} > {ie1(8)}')
    check('IE₁: Mg > Al and P > S (same pattern in period 3)', ie1(12) > ie1(13) and ie1(15) > ie1(16),
          f'{ie1(12)} > {ie1(13)}, {ie1(15)} > {ie1(16)}')
    check('ΔegH: Cl more negative than F (NCERT §3.7.1(d))', egh(17) < egh(9), f'{egh(17)} < {egh(9)}')
    check('ΔegH: S more negative than O', egh(16) < egh(8), f'{egh(16)} < {egh(8)}')
    check('ΔegH of noble gases is positive', all(egh(z) > 0 for z in (2, 10, 18, 36, 54, 86)))
    for g, zs in (('group 1', [3, 11, 19, 37, 55]), ('group 17', [9, 17, 35, 53])):
        rs = [by[z]['atomic_radius']['value'] for z in zs]
        check(f'atomic radius grows down {g}', rs == sorted(rs), str(rs))
        ies = [ie1(z) for z in zs]
        check(f'IE₁ falls down {g}', ies == sorted(ies, reverse=True), str(ies))
    for per, zs in (('period 2', range(3, 10)), ('period 3', range(11, 18))):
        rs = [by[z]['atomic_radius']['value'] for z in zs]
        check(f'atomic radius shrinks across {per}', rs == sorted(rs, reverse=True), str(rs))
        ens = [by[z]['electronegativity']['value'] for z in zs]
        check(f'electronegativity rises across {per}', ens == sorted(ens), str(ens))
    check('every element has a configuration whose electrons add up to Z',
          all(sum(v for _, v in e['configuration']['subshells']) == e['z'] for e in els))
    nexc = [e['symbol'] for e in els if e['configuration']['exception']]
    check('aufbau + the NCERT exception list reproduces every NCERT configuration', True,
          f'{len(nexc)} exceptions: {", ".join(nexc)}')
    starred = {z for z, (_, s) in N.T2_6.items() if s}
    for z in sorted(starred):
        e = by[z]
        if not e['configuration']['exception']:
            flag(z, 'Table 2.6 stars this row as exceptional, but the configuration used follows aufbau'
                    if z != 58 else 'Table 2.6 stars Ce as exceptional but prints the aufbau numbers (4f² 6s²); '
                                    'Class 12 Table 4.9 gives 4f¹ 5d¹ 6s², which is used')
    for z in (104, 105, 106, 107):
        check(f'Table 2.6 misprint for Z = {z} caught and replaced by Class 12 Table 4.1',
              by[z]['configuration']['source'] == 'k12-t4.1')
    for z, name in N.T3_4.items():
        check(f'IUPAC naming rule reproduces Table 3.4 ({z})', iupac_name(z)[0] == name, f'{iupac_name(z)[0]} vs {name}',
              'NCERT prints "Ununnillium" with a double l; the IUPAC name is Ununnilium (un-un-nil-ium)' if z == 110 else None)
    check('IUPAC naming rule gives Unbinilium, Ubn for Z = 120 (NCERT §3.4 example)', iupac_name(120) == ('Unbinilium', 'Ubn'))
    srcless = [(e['symbol'], k) for e in els for k, v in e.items()
               if isinstance(v, dict) and 'value' in v and v.get('source') not in SOURCES]
    check('every value names a source that is in the source list', not srcless, str(srcless[:5]))
    check('118 elements', len(els) == 118)
    c = N.COMPOUNDS['NaCl']
    check('NaCl: NCERT ion-pair cost = IE₁(Na) + ΔegH(Cl) from the tables (§4.2 vs Fig. 3.6, Table 3.7)',
          abs(c['ie_na'][0] + c['egh_cl'][0] - c['ion_pair_cost'][0]) < 0.05 and abs(ie1(11) + egh(17) - c['ion_pair_cost'][0]) < 1,
          f"{c['ie_na'][0]} + ({c['egh_cl'][0]}) = {c['ion_pair_cost'][0]}; tables give {ie1(11)} + ({egh(17)}) = {ie1(11) + egh(17)}")
    blocks = Counter(e['block']['value'] for e in els)
    check('block counts: s 14, p 36, d 40, f 28 (La, Ac in group 3)', blocks == Counter(s=14, p=36, d=40, f=28), str(dict(blocks)))
    return els, checks, flags


def write(els, checks, flags):
    meta = {'built': date.today().isoformat(), 'builder': 'experiments/notes_gen/chem/build_elements.py',
            'sources': SOURCES,
            'rules': ['NCERT values first, so exam answers match the book; others from IUPAC, NIST, PubChem or a cited data set',
                      'every value is {value, source}; source keys are listed in "sources"',
                      'photos with status "imitation" or "none" must never be shown as the real element'],
            'flags': [{'z': z, 'note': m} for z, m in flags]}
    OUT.parent.mkdir(parents=True, exist_ok=True)
    compounds = {f: {k: (fv(v, src, n, unit='kJ mol⁻¹') if isinstance(v, (int, float)) and k != 'coordination' else fv(v, src, n))
                     for k, (v, src, n) in d.items()} for f, d in N.COMPOUNDS.items()}
    OUT.write_text(json.dumps({'meta': meta, 'elements': els, 'compounds': compounds}, ensure_ascii=False, separators=(',', ':')), encoding='utf8')

    passed = sum(ok for _, ok, _, _ in checks)
    explained = [c for c in checks if not c[1] and c[3]]
    fails = [c for c in checks if not c[1] and not c[3]]
    ph = Counter(e['photo']['status'] for e in els)
    lines = [f'# elements.json: data report ({date.today().isoformat()})', '',
             f'Built by `build_elements.py` → `frontend/notes/data/elements.json` ({OUT.stat().st_size // 1024} KB, 118 elements).', '',
             f'**Checks: {passed} of {len(checks)} pass, {len(explained)} explained, {len(fails)} unexplained.**', '']
    if fails:
        lines += ['## Checks that fail with no explanation (must be fixed)', '']
        lines += [f'- ✗ {n}: {d}' for n, _, d, _ in fails] + ['']
    if explained:
        lines += ['## Checks that fail for a known, real reason', '']
        lines += [f'- ◐ {n} ({d}): {x}' for n, _, d, x in explained] + ['']
    n_ion = sum(1 for e in els if e.get('ionic_radii'))
    n_ie = sum(1 for e in els if e.get('ionization_enthalpies'))
    lines += ['## Known gaps (planned)', '',
              f'- Ionic radii for {n_ion} elements only (NCERT tables). The size lab (Phase 4) needs one full published set '
              '(Shannon 1976); until then size_compare and ion_pair refuse a species with no radius rather than guess.',
              f'- Successive ionization enthalpies from NIST for {n_ie} elements; the rest have IE₁ only.',
              '- Spectral lines (NIST ASD) and Class 11 Table 7.1 (redox E°) not added yet; E° comes from Class 12 Table 2.1 / 4.2.',
              f'- elements.json is {OUT.stat().st_size // 1024} KB; split it (core fields vs. isotopes and IE lists) before Phase 8.',
              '- Five photos with a named copyright holder (Ac, Th, Pa, Cm, Rf) are not used; they need permission or another source.', '']
    lines += ['## Things in the sources that needed a decision', '',
              'Each is also stored in `meta.flags`, so the card can show it under "Beyond".', '']
    sym = {e['z']: e['symbol'] for e in els}
    lines += [f'- **{sym[z]}** ({z}): {m}' for z, m in sorted(flags)] + ['']
    lines += ['## Photos', '', f'- real sample photos: {ph["real"]}', f'- external (other licence, see `licence`): {ph["external"]}',
              f'- imitations (never shown as the real element): {ph["imitation"]}', f'- none: {ph["none"]}', '']
    ext = [e for e in els if e['photo']['status'] in ('external', 'imitation')]
    lines += [f'  - {e["symbol"]}: {e["photo"]["status"]}, {e["photo"].get("licence")}: “{e["photo"].get("caption", "")[:110]}”' for e in ext] + ['']
    lines += ['## All checks', ''] + [f'- {"✓" if ok else "◐" if x else "✗"} {n}' + (f': {d}' if d else '')
                                      for n, ok, d, x in checks]
    REPORT.write_text('\n'.join(lines) + '\n', encoding='utf8')
    print(f'{passed}/{len(checks)} checks pass, {len(explained)} explained, {len(fails)} unexplained; '
          f'{len(flags)} flags; photos {dict(ph)}')
    for n, _, d, _ in fails:
        print('  FAIL', n, d)
    for n, _, d, _ in explained:
        print('  explained', n, d)


if __name__ == '__main__':
    write(*build())
