"""NCERT values read by eye from rendered page images (2026-10-04, reprint 2026-27).

PDF text extraction drops columns, so every table here was read from a page image (see PERIODIC_TABLE_PLAN.md §5).
Each table has a source key; SOURCES gives the full citation. Book page numbers are the printed ones.

Where the book prints something that cannot be right (an electron total that is not Z, a rounding slip), it is
transcribed AS PRINTED here; build_elements.py's checks find it and the data report explains what was used instead.
"""

SOURCES = {
    'k11-t2.2': 'NCERT Chemistry Class 11 Part I, Table 2.2 (Work function), p. 42',
    'k11-t2.6': 'NCERT Chemistry Class 11 Part I, Table 2.6 (Electronic configurations of the elements), pp. 66–67',
    'k11-t3.4': 'NCERT Chemistry Class 11 Part I, Tables 3.4–3.5 (IUPAC names for Z > 100), pp. 79–80',
    'k11-t3.6': 'NCERT Chemistry Class 11 Part I, Table 3.6 (Atomic radii), p. 86',
    'k11-f3.4': 'NCERT Chemistry Class 11 Part I, Fig. 3.4(b) (Atomic radius down groups 1 and 17), p. 87',
    'k11-p87': 'NCERT Chemistry Class 11 Part I, §3.7.1(b) Ionic radius, p. 87',
    'k11-f3.6': 'NCERT Chemistry Class 11 Part I, Fig. 3.6 (First ionization enthalpies), p. 88',
    'k11-t3.7': 'NCERT Chemistry Class 11 Part I, Table 3.7 (Electron gain enthalpies), p. 90',
    'k11-t3.8': 'NCERT Chemistry Class 11 Part I, Table 3.8 (Electronegativity, Pauling scale), p. 91',
    'k11-t3.9': 'NCERT Chemistry Class 11 Part I, Table 3.9 (Formulas of hydrides and oxides), p. 93',
    'k11-p93': 'NCERT Chemistry Class 11 Part I, §3.7.2(b) table of metallic and ionic radii, p. 93',
    'k11-p84': 'NCERT Chemistry Class 11 Part I, §3.6 metals, non-metals and metalloids, p. 84',
    'k11-a2': 'NCERT Chemistry Class 11 Part I, Appendix II (Elements, atomic number and molar mass), p. 216',
    'k12-t2.1': 'NCERT Chemistry Class 12 Part I, Table 2.1 (Standard electrode potentials at 298 K), p. 37',
    'k12-t4.1': 'NCERT Chemistry Class 12 Part I, Table 4.1 (Outer configurations of the transition elements), pp. 90–91',
    'k12-t4.2': 'NCERT Chemistry Class 12 Part I, Table 4.2 (First series of transition elements), p. 94',
    'k12-t4.3': 'NCERT Chemistry Class 12 Part I, Table 4.3 (Oxidation states, first row), p. 96',
    'k12-t4.4': 'NCERT Chemistry Class 12 Part I, Table 4.4 (Thermochemical data, first row), p. 99',
    'k12-t4.7': 'NCERT Chemistry Class 12 Part I, Table 4.7 (Calculated and observed magnetic moments), p. 102',
    'k12-t4.8': 'NCERT Chemistry Class 12 Part I, Table 4.8 (Colours of aquated ions), p. 103',
    'k12-p109': 'NCERT Chemistry Class 12 Part I, §4.5.2 (Zr 160 pm, Hf 159 pm), p. 109',
    'k12-t4.9': 'NCERT Chemistry Class 12 Part I, Table 4.9 (Lanthanum and lanthanoids), p. 110',
    'k12-t4.10': 'NCERT Chemistry Class 12 Part I, Table 4.10 (Actinium and actinoids), p. 111',
    'k12-t4.11': 'NCERT Chemistry Class 12 Part I, Table 4.11 (Oxidation states of actinoids), p. 112',
}

# ---- Table 2.6: printed rows that differ from plain aufbau (Madelung) order. Every other row up to Z = 111 matches
# aufbau exactly (checked row by row against the page image). '*' in the book marks "exceptional" configurations.
T2_6 = {
    24: ('[Ar] 3d5 4s1', True), 29: ('[Ar] 3d10 4s1', True),
    41: ('[Kr] 4d4 5s1', True), 42: ('[Kr] 4d5 5s1', True), 44: ('[Kr] 4d7 5s1', True),
    45: ('[Kr] 4d8 5s1', True), 46: ('[Kr] 4d10', True), 47: ('[Kr] 4d10 5s1', True),
    57: ('[Xe] 5d1 6s2', True),
    58: ('[Xe] 4f2 6s2', True),          # starred as exceptional, but the printed numbers are the plain aufbau ones
    64: ('[Xe] 4f7 5d1 6s2', True),
    78: ('[Xe] 4f14 5d9 6s1', True), 79: ('[Xe] 4f14 5d10 6s1', True),
    89: ('[Rn] 6d1 7s2', False), 90: ('[Rn] 6d2 7s2', False), 91: ('[Rn] 5f2 6d1 7s2', False),
    92: ('[Rn] 5f3 6d1 7s2', False), 93: ('[Rn] 5f4 6d1 7s2', False), 96: ('[Rn] 5f7 6d1 7s2', False),
    97: ('[Rn] 5f8 6d1 7s2', False),
    # printed 5f counts for 104–107 are 10, 11, 12, 13: the electron totals come to 100, 101, 104, 106, not Z
    104: ('[Rn] 5f10 6d2 7s2', False), 105: ('[Rn] 5f11 6d3 7s2', False),
    106: ('[Rn] 5f12 6d4 7s2', False), 107: ('[Rn] 5f13 6d5 7s2', False),
    111: ('[Rn] 5f14 6d10 7s1', True),
}

# ---- Class 12 tables 4.1, 4.9, 4.10: configurations outside the noble-gas core (newer than Class 11 for d/f)
K12_CONFIG = {
    # Table 4.1 (3d series is the same as Table 4.2), 4d, 5d, 6d series
    21: '[Ar] 3d1 4s2', 22: '[Ar] 3d2 4s2', 23: '[Ar] 3d3 4s2', 24: '[Ar] 3d5 4s1', 25: '[Ar] 3d5 4s2',
    26: '[Ar] 3d6 4s2', 27: '[Ar] 3d7 4s2', 28: '[Ar] 3d8 4s2', 29: '[Ar] 3d10 4s1', 30: '[Ar] 3d10 4s2',
    39: '[Kr] 4d1 5s2', 40: '[Kr] 4d2 5s2', 41: '[Kr] 4d4 5s1', 42: '[Kr] 4d5 5s1', 43: '[Kr] 4d6 5s1',
    44: '[Kr] 4d7 5s1', 45: '[Kr] 4d8 5s1', 46: '[Kr] 4d10', 47: '[Kr] 4d10 5s1', 48: '[Kr] 4d10 5s2',
    72: '[Xe] 4f14 5d2 6s2', 73: '[Xe] 4f14 5d3 6s2', 74: '[Xe] 4f14 5d4 6s2', 75: '[Xe] 4f14 5d5 6s2',
    76: '[Xe] 4f14 5d6 6s2', 77: '[Xe] 4f14 5d7 6s2', 78: '[Xe] 4f14 5d9 6s1', 79: '[Xe] 4f14 5d10 6s1',
    80: '[Xe] 4f14 5d10 6s2',
    104: '[Rn] 5f14 6d2 7s2', 105: '[Rn] 5f14 6d3 7s2', 106: '[Rn] 5f14 6d4 7s2', 107: '[Rn] 5f14 6d5 7s2',
    108: '[Rn] 5f14 6d6 7s2', 109: '[Rn] 5f14 6d7 7s2', 110: '[Rn] 5f14 6d8 7s2', 111: '[Rn] 5f14 6d10 7s1',
    112: '[Rn] 5f14 6d10 7s2',
    # Table 4.9
    57: '[Xe] 5d1 6s2', 58: '[Xe] 4f1 5d1 6s2', 59: '[Xe] 4f3 6s2', 60: '[Xe] 4f4 6s2', 61: '[Xe] 4f5 6s2',
    62: '[Xe] 4f6 6s2', 63: '[Xe] 4f7 6s2', 64: '[Xe] 4f7 5d1 6s2', 65: '[Xe] 4f9 6s2', 66: '[Xe] 4f10 6s2',
    67: '[Xe] 4f11 6s2', 68: '[Xe] 4f12 6s2', 69: '[Xe] 4f13 6s2', 70: '[Xe] 4f14 6s2', 71: '[Xe] 4f14 5d1 6s2',
    # Table 4.10
    89: '[Rn] 6d1 7s2', 90: '[Rn] 6d2 7s2', 91: '[Rn] 5f2 6d1 7s2', 92: '[Rn] 5f3 6d1 7s2', 93: '[Rn] 5f4 6d1 7s2',
    94: '[Rn] 5f6 7s2', 95: '[Rn] 5f7 7s2', 96: '[Rn] 5f7 6d1 7s2', 97: '[Rn] 5f9 7s2', 98: '[Rn] 5f10 7s2',
    99: '[Rn] 5f11 7s2', 100: '[Rn] 5f12 7s2', 101: '[Rn] 5f13 7s2', 102: '[Rn] 5f14 7s2', 103: '[Rn] 5f14 6d1 7s2',
}
K12_CONFIG_SRC = {z: ('k12-t4.9' if 57 <= z <= 71 else 'k12-t4.10' if 89 <= z <= 103 else
                      'k12-t4.2' if 21 <= z <= 30 else 'k12-t4.1') for z in K12_CONFIG}
# Table 4.1 prints Tc as 4d6 5s1 (Class 11 Table 2.6 prints 4d5 5s2; NIST: 4d5 5s2). Kept as printed; the check flags it.

# ---- radii / pm
T3_6 = {3: 152, 4: 111, 5: 88, 6: 77, 7: 74, 8: 66, 9: 64, 11: 186, 12: 160, 13: 143, 14: 117, 15: 110, 16: 104,
        17: 99, 19: 231, 37: 244, 55: 262, 35: 114, 53: 133, 85: 140}
F3_4B = {3: 152, 11: 186, 19: 231, 37: 244, 55: 262, 9: 72, 17: 99, 35: 114, 53: 133}
# metallic radius (Table 4.2 for 3d; §4.5.2 for Zr/Hf; Table 4.9 for lanthanoids)
METALLIC = {21: 164, 22: 147, 23: 135, 24: 129, 25: 137, 26: 126, 27: 125, 28: 125, 29: 128, 30: 137,
            40: 160, 72: 159,
            57: 187, 58: 183, 59: 182, 60: 181, 61: 181, 62: 180, 63: 199, 64: 180, 65: 178, 66: 177, 67: 176,
            68: 175, 69: 174, 70: 173}
METALLIC_SRC = {z: 'k12-t4.2' if z <= 30 else 'k12-p109' if z in (40, 72) else 'k12-t4.9' for z in METALLIC}

# ionic radii / pm: {Z: {charge: (pm, source, note)}}
IONIC = {
    11: {1: (95, 'k11-p87', 'Pauling radius, quoted in the text'), },
    9: {-1: (136, 'k11-p87', 'quoted in the text')},
    3: {1: (76, 'k11-p93', None)}, 4: {2: (31, 'k11-p93', None)}, 12: {2: (72, 'k11-p93', None)},
}
IONIC_ALT = {11: {1: (102, 'k11-p93', 'table on p. 93 (Shannon-type value, 6-coordinate)')}}
T4_2_IONIC = {  # M2+, M3+
    21: (None, 73), 22: (None, 67), 23: (79, 64), 24: (82, 62), 25: (82, 65), 26: (77, 65), 27: (74, 61),
    28: (70, 60), 29: (73, None), 30: (75, None)}
T4_9_LN3 = {57: 106, 58: 103, 59: 101, 60: 99, 61: 98, 62: 96, 63: 95, 64: 94, 65: 92, 66: 91, 67: 89, 68: 88,
            69: 87, 70: 86}
T4_10_AN = {89: (111, None), 90: (None, 99), 91: (None, 96), 92: (103, 93), 93: (101, 92), 94: (100, 90),
            95: (99, 89), 96: (99, 88), 97: (98, 87), 98: (98, 86)}   # (M3+, M4+)

# ---- energies / kJ mol⁻¹
F3_6_IE1 = {3: 520, 4: 899, 5: 801, 6: 1086, 7: 1402, 8: 1314, 9: 1681, 10: 2080, 11: 496, 19: 419, 37: 403,
            55: 374}
T4_2_IE = {21: (631, 1235, 2393), 22: (656, 1309, 2657), 23: (650, 1414, 2833), 24: (653, 1592, 2990),
           25: (717, 1509, 3260), 26: (762, 1561, 2962), 27: (758, 1644, 3243), 28: (736, 1752, 3402),
           29: (745, 1958, 3556), 30: (906, 1734, 3837)}
T3_7_EGH = {1: -73, 3: -60, 11: -53, 19: -48, 37: -47, 55: -46, 8: -141, 16: -200, 34: -195, 52: -190, 84: -174,
            9: -328, 17: -349, 35: -325, 53: -295, 85: -270, 2: 48, 10: 116, 18: 96, 36: 96, 54: 77, 86: 68}
T4_2_ATOMISATION = {21: 326, 22: 473, 23: 515, 24: 397, 25: 281, 26: 416, 27: 425, 28: 430, 29: 339, 30: 126}
T4_4_ATOMISATION = {22: 469, 23: 515, 24: 398, 25: 279, 26: 418, 27: 427, 28: 431, 29: 339, 30: 130}
T4_4_HYD = {22: -1866, 23: -1895, 24: -1925, 25: -1862, 26: -1998, 27: -2079, 28: -2121, 29: -2121, 30: -2059}

# ---- electronegativity (Pauling)
T3_8 = {3: 1.0, 4: 1.5, 5: 2.0, 6: 2.5, 7: 3.0, 8: 3.5, 9: 4.0, 11: 0.9, 12: 1.2, 13: 1.5, 14: 1.8, 15: 2.1,
        16: 2.5, 17: 3.0, 19: 0.8, 37: 0.8, 55: 0.7, 35: 2.8, 53: 2.5, 85: 2.2}

# ---- valence and formulas (Table 3.9)
T3_9_HYDRIDE = {3: 'LiH', 11: 'NaH', 19: 'KH', 20: 'CaH2', 5: 'B2H6', 13: 'AlH3', 6: 'CH4', 14: 'SiH4', 32: 'GeH4',
                50: 'SnH4', 7: 'NH3', 15: 'PH3', 33: 'AsH3', 8: 'H2O', 16: 'H2S', 34: 'H2Se', 52: 'H2Te', 9: 'HF',
                17: 'HCl', 35: 'HBr', 53: 'HI'}
T3_9_OXIDE = {3: ['Li2O'], 11: ['Na2O'], 19: ['K2O'], 12: ['MgO'], 20: ['CaO'], 38: ['SrO'], 56: ['BaO'],
              5: ['B2O3'], 13: ['Al2O3'], 31: ['Ga2O3'], 49: ['In2O3'], 6: ['CO2'], 14: ['SiO2'], 32: ['GeO2'],
              50: ['SnO2'], 82: ['PbO2'], 7: ['N2O3', 'N2O5'], 15: ['P4O6', 'P4O10'], 33: ['As2O3', 'As2O5'],
              51: ['Sb2O3', 'Sb2O5'], 83: ['Bi2O3'], 16: ['SO3'], 34: ['SeO3'], 52: ['TeO3'], 17: ['Cl2O7']}

# ---- oxidation states: Table 4.3 (bold = most common) and Table 4.11
T4_3 = {21: ([3], [3]), 22: ([2, 3, 4], [4]), 23: ([2, 3, 4, 5], [5]), 24: ([2, 3, 4, 5, 6], [3, 6]),
        25: ([2, 3, 4, 5, 6, 7], [2, 7]), 26: ([2, 3, 4, 6], [2, 3]), 27: ([2, 3, 4], [2, 3]), 28: ([2, 3, 4], [2]),
        29: ([1, 2], [2]), 30: ([2], [2])}
T4_11 = {89: [3], 90: [4], 91: [3, 4, 5], 92: [3, 4, 5, 6], 93: [3, 4, 5, 6, 7], 94: [3, 4, 5, 6, 7],
         95: [3, 4, 5, 6], 96: [3, 4], 97: [3, 4], 98: [3], 99: [3], 100: [3], 101: [3], 102: [3], 103: [3]}

# ---- standard electrode potentials / V (Class 12 Table 2.1, metal couples; Table 4.2 for the 3d series)
T2_1 = {79: [('Au3+ + 3e- -> Au(s)', 3, 1.40)], 9: [('F2(g) + 2e- -> 2F-', -1, 2.87)],
        17: [('Cl2(g) + 2e- -> 2Cl-', -1, 1.36)], 35: [('Br2 + 2e- -> 2Br-', -1, 1.09)],
        53: [('I2 + 2e- -> 2I-', -1, 0.54)], 47: [('Ag+ + e- -> Ag(s)', 1, 0.80)],
        29: [('Cu+ + e- -> Cu(s)', 1, 0.52), ('Cu2+ + 2e- -> Cu(s)', 2, 0.34)], 1: [('2H+ + 2e- -> H2(g)', 1, 0.00)],
        82: [('Pb2+ + 2e- -> Pb(s)', 2, -0.13)], 50: [('Sn2+ + 2e- -> Sn(s)', 2, -0.14)],
        28: [('Ni2+ + 2e- -> Ni(s)', 2, -0.25)], 26: [('Fe2+ + 2e- -> Fe(s)', 2, -0.44), ('Fe3+ + e- -> Fe2+', None, 0.77)],
        24: [('Cr3+ + 3e- -> Cr(s)', 3, -0.74)], 30: [('Zn2+ + 2e- -> Zn(s)', 2, -0.76)],
        13: [('Al3+ + 3e- -> Al(s)', 3, -1.66)], 12: [('Mg2+ + 2e- -> Mg(s)', 2, -2.36)],
        11: [('Na+ + e- -> Na(s)', 1, -2.71)], 20: [('Ca2+ + 2e- -> Ca(s)', 2, -2.87)],
        19: [('K+ + e- -> K(s)', 1, -2.93)], 3: [('Li+ + e- -> Li(s)', 1, -3.05)],
        27: [('Co3+ + e- -> Co2+', None, 1.81)]}
T4_2_E = {22: (-1.63, -0.37), 23: (-1.18, -0.26), 24: (-0.90, -0.41), 25: (-1.18, 1.57), 26: (-0.44, 0.77),
          27: (-0.28, 1.97), 28: (-0.25, None), 29: (0.34, None), 30: (-0.76, None)}   # (M2+/M, M3+/M2+)

# ---- magnetism and colour
T4_7 = {  # ion: (configuration, unpaired, calculated μ, observed)
    'Sc3+': ('3d0', 0, 0, '0'), 'Ti3+': ('3d1', 1, 1.73, '1.75'), 'Ti2+': ('3d2', 2, 2.84, '2.76'),
    'V2+': ('3d3', 3, 3.87, '3.86'), 'Cr2+': ('3d4', 4, 4.90, '4.80'), 'Mn2+': ('3d5', 5, 5.92, '5.96'),
    'Fe2+': ('3d6', 4, 4.90, '5.3–5.5'), 'Co2+': ('3d7', 3, 3.87, '4.4–5.2'), 'Ni2+': ('3d8', 2, 2.84, '2.9–3.4'),
    'Cu2+': ('3d9', 1, 1.73, '1.8–2.2'), 'Zn2+': ('3d10', 0, 0, None)}
T4_8 = {'Sc3+': 'colourless', 'Ti4+': 'colourless', 'Ti3+': 'purple', 'V4+': 'blue', 'V3+': 'green',
        'V2+': 'violet', 'Cr3+': 'violet', 'Mn3+': 'violet', 'Cr2+': 'blue', 'Mn2+': 'pink', 'Fe3+': 'yellow',
        'Fe2+': 'green', 'Co3+': 'blue', 'Co2+': 'pink', 'Ni2+': 'green', 'Cu2+': 'blue', 'Zn2+': 'colourless'}

# ---- work function / eV
T2_2 = {3: 2.42, 11: 2.3, 19: 2.25, 12: 3.7, 29: 4.8, 47: 4.3}

# ---- metalloids: NCERT names Si, Ge, As, Sb, Te (p. 84); B is added from IUPAC usage, flagged in the data
METALLOIDS_NCERT = [14, 32, 33, 51, 52]

# ---- IUPAC temporary names, Table 3.4 (legacy names for 101–112 as printed; checked against the naming rule)
T3_4 = {101: 'Unnilunium', 102: 'Unnilbium', 103: 'Unniltrium', 104: 'Unnilquadium', 105: 'Unnilpentium',
        106: 'Unnilhexium', 107: 'Unnilseptium', 108: 'Unniloctium', 109: 'Unnilennium', 110: 'Ununnillium'}

# ---- compounds used by the labs (Class 11 Ch 4 §4.2, pp. 106–107)
SOURCES['k11-p106'] = 'NCERT Chemistry Class 11 Part I, §4.2 Ionic or electrovalent bond, pp. 106–107'
COMPOUNDS = {
    'NaCl': {'lattice_enthalpy': (788, 'k11-p106', 'energy to separate one mole of NaCl(s) into Na⁺(g) and Cl⁻(g)'),
             'ie_na': (495.8, 'k11-p106', None), 'egh_cl': (-348.7, 'k11-p106', None),
             'ion_pair_cost': (147.1, 'k11-p106', 'ΔiH(Na) + ΔegH(Cl): positive, paid back by the lattice'),
             'structure': ('rock salt', 'k11-p106', 'the rock salt structure figure: ions alternate along every edge'),
             'coordination': (6, 'k11-p106', 'each Na⁺ has six Cl⁻ neighbours and each Cl⁻ six Na⁺')},
}

# ---- ion configurations as printed (outside the noble-gas core). The engine follows its removal rule and, where
# the book prints a different arrangement for an ion, moves the electron there (Th³⁺ 5f¹, Ce²⁺ 4f²).
# Class 12 Table 4.2 (M⁺, M²⁺, M³⁺ of the 3d series), Table 4.9 (Ln²⁺, Ln³⁺, Ln⁴⁺), Table 4.10 (An³⁺, An⁴⁺).
ION_CONFIG = {
    'k12-t4.2': {'core': 'Ar', 'ions': {
        'Sc': {1: '3d1 4s1', 2: '3d1', 3: ''}, 'Ti': {1: '3d2 4s1', 2: '3d2', 3: '3d1'},
        'V': {1: '3d3 4s1', 2: '3d3', 3: '3d2'}, 'Cr': {1: '3d5', 2: '3d4', 3: '3d3'},
        'Mn': {1: '3d5 4s1', 2: '3d5', 3: '3d4'}, 'Fe': {1: '3d6 4s1', 2: '3d6', 3: '3d5'},
        'Co': {1: '3d7 4s1', 2: '3d7', 3: '3d6'}, 'Ni': {1: '3d8 4s1', 2: '3d8', 3: '3d7'},
        'Cu': {1: '3d10', 2: '3d9'}, 'Zn': {1: '3d10 4s1', 2: '3d10'}}},
    'k12-t4.9': {'core': 'Xe', 'ions': {
        'La': {2: '5d1', 3: ''}, 'Ce': {2: '4f2', 3: '4f1', 4: ''}, 'Pr': {2: '4f3', 3: '4f2', 4: '4f1'},
        'Nd': {2: '4f4', 3: '4f3', 4: '4f2'}, 'Pm': {2: '4f5', 3: '4f4'}, 'Sm': {2: '4f6', 3: '4f5'},
        'Eu': {2: '4f7', 3: '4f6'}, 'Gd': {2: '4f7 5d1', 3: '4f7'}, 'Tb': {2: '4f9', 3: '4f8', 4: '4f7'},
        'Dy': {2: '4f10', 3: '4f9', 4: '4f8'}, 'Ho': {2: '4f11', 3: '4f10'}, 'Er': {2: '4f12', 3: '4f11'},
        'Tm': {2: '4f13', 3: '4f12'}, 'Yb': {2: '4f14', 3: '4f13'}, 'Lu': {2: '4f14 5d1', 3: '4f14'}}},
    'k12-t4.10': {'core': 'Rn', 'ions': {
        'Ac': {3: ''}, 'Th': {3: '5f1', 4: ''}, 'Pa': {3: '5f2', 4: '5f1'}, 'U': {3: '5f3', 4: '5f2'},
        'Np': {3: '5f4', 4: '5f3'}, 'Pu': {3: '5f5', 4: '5f4'}, 'Am': {3: '5f6', 4: '5f5'}, 'Cm': {3: '5f7', 4: '5f6'},
        'Bk': {3: '5f8', 4: '5f7'}, 'Cf': {3: '5f9', 4: '5f8'}, 'Es': {3: '5f10', 4: '5f9'}, 'Fm': {3: '5f11', 4: '5f10'},
        'Md': {3: '5f12', 4: '5f11'}, 'No': {3: '5f13', 4: '5f12'}, 'Lr': {3: '5f14', 4: '5f13'}}},
}
