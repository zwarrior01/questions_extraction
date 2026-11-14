"""Append the usable exam gaps; preserve every pre-existing variant and draft item."""
import json
import math
import pathlib
import sys

P = pathlib.Path(__file__).parent
sys.path.insert(0, str(P.parents[2] / 'wordless'))
from wsp.cli import check

tree = json.loads((P / 'pattern_tree.json').read_text())
levels = {l['code']: l for m in tree['models'] for l in m['levels']}
old = {v['code']: v for l in levels.values() for v in l['variants']}
new = {}
items = {}
reports = {}


def variant(code, base, name, form, nature, difficulty, formulas, mistake, refs, beyond=False):
    source = old[base]
    v = dict(code=code, name=name, form=form, description=form + (' Extension beyond the textbook passages.' if beyond else ''),
             nature=nature, difficulty=difficulty, role='practice',
             subtopic_ids=source['subtopic_ids'][:], chunk_ids=source['chunk_ids'][:],
             formulas=formulas, common_mistakes=[mistake], figure=False, figure_idea=None,
             owner_code=None, refs=refs, extension='exam')
    new[code] = v
    return v


def add(code, question, options, answer, ask, approach, steps, wrong, remember):
    v = new[code]
    sol = dict(title=v['name'], ask=ask, plan=approach,
               steps=[dict(title=t, lines=lines if isinstance(lines, list) else [lines]) for t, lines in steps],
               mistake=v['common_mistakes'][0] + '.', remember=remember)
    items[code] = dict(variant=code, question=question, options=options, answer=answer,
                       nature=v['nature'], difficulty=v['difficulty'], figure=None,
                       explanation=[x for s in sol['steps'] for x in s['lines']],
                       distractors={str(i): reason for i, reason in zip([i for i in range(1, 5) if i != answer], wrong)},
                       chunk_ids=v['chunk_ids'][:], plan=None, solution=sol)


def quantity(id, value, unit, quote, role='given'):
    q = dict(id=id, symbol=id, unit=unit, role=role, quote=quote)
    if value is not None:
        q['value'] = str(value)
    return q


def find(id, unit, quote):
    return quantity(id, None, unit, quote, 'find')


def fmt(value):
    value = float(f'{value:.3g}')
    if value and (abs(value) < .001 or abs(value) >= 1e5):
        exponent = math.floor(math.log10(abs(value)))
        return f'{value / 10**exponent:.3g} × 10' + str(exponent).translate(str.maketrans('-0123456789', '⁻⁰¹²³⁴⁵⁶⁷⁸⁹'))
    return f'{value:.3g}'


def numeric(code, question, quantities, equations, unit, suffix, factors, answer, ask, substitution, wrong):
    plan = dict(schema='wsp-1', id='atom-' + code, subject='chemistry', question=question,
                unit_mode='si', quantities=quantities,
                steps=[dict(find=i, equation=e) for i, e in equations], figure=None)
    result = check(plan)
    assert result.ok, (code, result.report())
    aid = next(q['id'] for q in quantities if q['role'] == 'find')
    value = result.report()['answers'][aid]['value']
    values = [value * f for f in factors]
    values.insert(answer - 1, value)
    options = [fmt(v) + (' ' + suffix if suffix else '') for v in values]
    plan.update(answer_for_options=aid,
                options=[dict(label=label, value=f'{val:.3g}', unit=unit) for label, val in zip('abcd', values)])
    result = check(plan)
    assert result.ok and result.model['chosen'] == 'abcd'[answer - 1], (code, result.report())
    v = new[code]
    add(code, question, options, answer, ask, 'Identify the relevant quantum number or energy relation, then substitute the given data.',
        [('Use the relation', v['formulas'][0] + '.'), ('Substitute', substitution),
         ('Evaluate', 'The required value is ' + options[answer - 1] + '.')], wrong, v['formulas'][0] + '.')
    items[code]['plan'] = plan
    reports[code] = result.report()


variant('A1.4', 'A1.3', 'Energy of one photon', 'Given wavelength, calculate the energy of one photon, distinguishing it from molar energy.', 'numerical', 1,
        ['E = hc/λ'], 'Using the energy of a mole of photons for one photon', ['aakash:90'])
numeric('A1.4', 'What is the energy of one photon of wavelength 750 nm? Take h = 6.60 × 10⁻³⁴ J s and c = 3.00 × 10⁸ m s⁻¹.',
        [quantity('lam', 750, 'nm', '750 nm'), quantity('h', '6.60e-34', 'J s', 'h = 6.60 × 10⁻³⁴ J s'), quantity('c', '3.00e8', 'm s^-1', 'c = 3.00 × 10⁸ m s⁻¹'), find('E', 'J', 'energy of one photon')],
        [('E', 'E = h*c/lam')], 'J', 'J', [1e-9, .1, 10], 2, 'Find the energy of a single photon.',
        'E = (6.60 × 10⁻³⁴)(3.00 × 10⁸)/(750 × 10⁻⁹) J.',
        ['The wavelength in nanometres has been treated as metres, making the energy too small by 10⁹.', 'The wavelength conversion introduces an extra factor of ten in the denominator.', 'The wavelength conversion omits a factor of ten in the denominator.'])

variant('A1.5', 'A1.1', 'Frequency to wavelength', 'Convert radiation frequency to wavelength with the correct length unit.', 'numerical', 1,
        ['λ = c/ν'], 'Inverting the frequency-to-wavelength relation', ['aakash:93'])
numeric('A1.5', 'Radiation has frequency 7.50 × 10¹⁴ s⁻¹. Its wavelength in nanometres is (c = 3.00 × 10⁸ m s⁻¹)',
        [quantity('nu', '7.50e14', 's^-1', '7.50 × 10¹⁴ s⁻¹'), quantity('c', '3.00e8', 'm s^-1', 'c = 3.00 × 10⁸ m s⁻¹'), find('lam', 'nm', 'wavelength in nanometres')],
        [('lam', 'lam = c/nu')], 'nm', 'nm', [.1, 10, 1e-9], 3, 'Convert frequency to wavelength in nm.', 'λ = (3.00 × 10⁸)/(7.50 × 10¹⁴) m; express the result in nm.',
        ['The conversion to nanometres loses a factor of ten.', 'The conversion to nanometres adds a factor of ten.', 'The value in metres is labelled as nanometres.'])

variant('A2.5', 'A2.2', 'Symbolic photoelectric energy balance', 'Given incident photon energy and work function symbolically, choose maximum photoelectron kinetic energy.', 'concept', 1,
        ['Kₘₐₓ = Eγ − Φ'], 'Reversing the energy balance or omitting the work function', ['aakash:6'])
add('A2.5', 'Photons of energy ε strike a metal of work function W, where ε > W. The maximum kinetic energy of emitted electrons is',
    ['ε + W', 'W − ε', 'ε', 'ε − W'], 4, 'Express the maximum photoelectron kinetic energy.', 'Account for the energy needed to release the electron.',
    [('Balance energy', 'One photon supplies ε; the electron must use W to escape the metal.'), ('Find the remainder', 'The maximum kinetic energy is ε − W.')],
    ['The work function consumes energy; it does not add energy.', 'This would be negative although ε exceeds W.', 'This neglects the energy required to escape the metal.'], 'Photon energy supplies both the work function and the maximum kinetic energy.')

variant('A3.3', 'A3.1', 'Photodissociation energy per fragment', 'Given photon energy and dissociation energy per homonuclear molecule, find each atom’s kinetic energy after dissociation from rest.', 'numerical', 3,
        ['Katom = (Eγ − D)/2'], 'Assigning all excess energy to each of two identical atoms', ['aakash:103'], True)
numeric('A3.3', 'An X₂ molecule initially at rest absorbs a photon of energy 5.40 × 10⁻¹⁹ J. Its dissociation energy is 4.80 × 10⁻¹⁹ J. Neglecting photon momentum, each atom gains kinetic energy',
        [quantity('E', '5.40e-19', 'J', '5.40 × 10⁻¹⁹ J'), quantity('D', '4.80e-19', 'J', '4.80 × 10⁻¹⁹ J'), find('K', 'J', 'each atom gains kinetic energy')],
        [('K', 'K = (E-D)/2')], 'J', 'J', [2, 9, 8], 1, 'Find the kinetic energy of each identical fragment.',
        '2Katom = (5.40 − 4.80) × 10⁻¹⁹ J. Equal masses with opposite momenta share this excess equally.',
        ['This is the total excess energy of both atoms.', 'This halves the photon energy without subtracting the dissociation energy.', 'This halves the dissociation energy instead of the excess energy.'])

variant('B1.5', 'B1.2', 'Principal shell from bound energy', 'Given the bound orbital energy of a specified one-electron ion, invert the Bohr energy relation to find n.', 'numerical', 2,
        ['n = Z√(E₀/|Eₙ|)'], 'Missing the square root when solving for n', ['aakash:15'])
numeric('B1.5', 'A He⁺ ion has electron energy −3.40 eV. Its principal quantum number is (hydrogen ground-state binding energy = 13.6 eV)',
        [quantity('Z', 2, '', 'He⁺ ion', 'constant'), quantity('binding', '3.40', 'eV', '−3.40 eV'), quantity('Ezero', '13.6', 'eV', '13.6 eV'), find('n', '', 'principal quantum number')],
        [('n', 'n = Z*sqrt(Ezero/binding)')], '', '', [.5, 2, 4], 3, 'Infer n from the ion’s bound energy.', 'Use Z = 2 and |Eₙ| = 3.40 eV: n = 2√(13.6/3.40).',
        ['This treats He⁺ as hydrogen with Z = 1.', 'This uses Z² instead of Z after taking the square root.', 'This gives n² instead of n.'])

variant('B3.4', 'B2.3', 'Largest absorption gap', 'Compare upward bound-state transitions of hydrogen to identify the one requiring the largest photon energy.', 'concept', 2,
        ['ΔE = E₀(1/nᵢ² − 1/nf²)'], 'Ranking transition energies solely by the change in n', ['aakash:60'])
add('B3.4', 'Which upward transition in a hydrogen atom requires the photon of greatest energy?',
    ['n = 2 → n = 6', 'n = 1 → n = 4', 'n = 3 → n = 8', 'n = 4 → n = 9'], 2,
    'Identify the largest bound-state absorption energy.', 'Compare the differences of inverse squared quantum numbers.',
    [('Compare bounds', 'The 1 → 4 gap is 15E₀/16. Each other transition starts at n ≥ 2, so even ionisation would require at most E₀/4.'), ('Choose the jump', 'The greatest photon energy is required for n = 1 → n = 4.')],
    ['A larger change in n need not give a larger energy gap.', 'Levels starting at n = 3 are much closer to the continuum.', 'High-n levels are closely spaced despite the large change in n.'], 'Hydrogen energy gaps depend on inverse squares, not on the difference of shell numbers.')

variant('B3.5', 'B3.2', 'Convergence of adjacent Bohr levels', 'Order gaps between consecutive hydrogenic shells as principal quantum number increases.', 'concept', 2,
        ['Eₙ = −E₀Z²/n²'], 'Assuming equal spacing of quantised energy levels', ['aakash:59'])
add('B3.5', 'For hydrogen, define Δ₂ = E₃ − E₂, Δ₃ = E₄ − E₃ and Δ₄ = E₅ − E₄. Their correct order is',
    ['Δ₂ < Δ₃ < Δ₄', 'Δ₂ = Δ₃ = Δ₄', 'Δ₃ > Δ₂ > Δ₄', 'Δ₂ > Δ₃ > Δ₄'], 4,
    'Order three adjacent-shell energy gaps.', 'Apply the inverse-square dependence of bound-state energy.',
    [('Compare gaps', 'Δ₂/E₀ = 5/36, Δ₃/E₀ = 7/144 and Δ₄/E₀ = 9/400.'), ('Order the spacings', 'The gaps shrink towards the continuum: Δ₂ > Δ₃ > Δ₄.')],
    ['The levels become closer together, rather than farther apart, at higher n.', 'Quantisation does not imply equal energy spacing.', 'The middle gap is smaller than the first gap.'], 'Consecutive Bohr energy levels converge as n increases.')

variant('B4.3', 'B4.1', 'Energy requirement for excitation', 'Identify whether a bound-state upward electronic transition absorbs or releases energy.', 'concept', 1,
        ['Ephoton = Eupper − Elower > 0'], 'Confusing negative bound energy with energy release on excitation', ['aakash:12'])
add('B4.3', 'A hydrogen electron moves from n = 2 to n = 5 after interacting with radiation. Which description of the atom is correct?',
    ['It absorbs energy and becomes less tightly bound', 'It releases energy and becomes less tightly bound', 'It absorbs energy and becomes more tightly bound', 'Its energy is unchanged because both states are bound'], 1,
    'Describe energy transfer and binding during excitation.', 'Compare the signs and magnitudes of the two bound-state energies.',
    [('Compare states', 'As n increases, Eₙ becomes less negative; the electron is less tightly bound.'), ('Apply conservation', 'The atom absorbs energy and becomes less tightly bound.')],
    ['An increase in atomic energy requires absorption.', 'Absorption raises the electron to a less tightly bound state.', 'Different bound shells have different energies.'], 'Excitation raises the atomic energy even when both energies are negative.')

variant('B4.4', 'B4.1', 'Ground-state absorption without emission', 'Identify the bound state that may absorb a suitable photon but cannot emit by dropping to a lower bound state.', 'concept', 1,
        ['The ground state has no lower atomic energy state'], 'Treating any stationary state as unable to emit during transitions', ['aakash:37'])
add('B4.4', 'Which state of isolated atomic hydrogen can absorb a suitable photon but cannot emit one by a transition to a lower atomic state?',
    ['The first excited state', 'The second excited state', 'The ground state', 'The third excited state'], 3,
    'Identify the state without a lower atomic state.', 'Locate the lowest allowed atomic energy.',
    [('Identify the minimum', 'Hydrogen’s ground state is the lowest allowed energy state.'), ('Consider transitions', 'A suitable photon can excite it, but no lower state exists for emission. The state is the ground state.')],
    ['The first excited state can decay to the ground state.', 'The second excited state has lower states available for emission.', 'The third excited state also has lower states available for emission.'], 'A stationary atom radiates during an allowed transition, not while remaining in its ground state.')

variant('B4.5', 'B4.2', 'Elliptical-orbit historical extension', 'Identify the scientist who extended the Bohr picture using elliptical electron orbits.', 'concept', 1,
        ['Sommerfeld introduced elliptical orbits in an extension of Bohr’s model'], 'Attributing the elliptical-orbit extension to Rutherford', ['aakash:124'], True)
add('B4.5', 'The historical extension of Bohr’s circular-orbit model that admitted elliptical electron orbits was proposed by',
    ['de Broglie', 'Sommerfeld', 'Rutherford', 'Schrödinger'], 2,
    'Identify the author of the elliptical-orbit extension.', 'Distinguish the historical contributions to atomic theory.',
    [('Recall the extension', 'Sommerfeld extended the old Bohr theory by admitting elliptical orbits.'), ('Separate the contributions', 'de Broglie proposed matter waves, Rutherford the nuclear model, and Schrödinger wave mechanics. The scientist is Sommerfeld.')],
    ['de Broglie proposed matter waves.', 'Rutherford established the nuclear model.', 'Schrödinger formulated wave mechanics rather than the old elliptical-orbit model.'], 'Elliptical orbits belong to the historical Bohr–Sommerfeld picture.')

variant('D3.1', 'D1.1', 'Lifetime–energy uncertainty estimate', 'Given an excited-state lifetime, use an explicitly stated energy–time uncertainty convention to estimate the lower energy bound; do not confuse it with full spectral linewidth.', 'numerical', 2,
        ['ΔEmin = ℏ/(2τ), using Δt = τ in the stated estimate'], 'Confusing ℏ/(2τ) in the stated uncertainty estimate with the full linewidth ℏ/τ', ['pyq_curated_anchors:34'], True)
new['D3.1']['role'] = 'anchor'
numeric('D3.1', 'An excited atomic level has lifetime τ = 2.00 × 10⁻⁸ s. Using ΔEτ ≥ ℏ/2, estimate its minimum energy uncertainty. Take ℏ = 1.06 × 10⁻³⁴ J s.',
        [quantity('tau', '2.00e-8', 's', 'τ = 2.00 × 10⁻⁸ s'), quantity('hbar', '1.06e-34', 'J s', 'ℏ = 1.06 × 10⁻³⁴ J s'), find('dE', 'J', 'minimum energy uncertainty')],
        [('dE', 'dE = hbar/(2*tau)')], 'J', 'J', [2, .5, 4], 2, 'Estimate the minimum ΔE using the specified uncertainty convention.',
        'ΔEmin = (1.06 × 10⁻³⁴)/[2(2.00 × 10⁻⁸)] J.',
        ['This uses ℏ/τ, the full-width scale, rather than the bound specified in the question.', 'This introduces another factor of two in the denominator.', 'This uses 2ℏ/τ instead of the stated lower bound.'])

variant('E1.5', 'E1.1', 'Physical significance of quantum numbers', 'Identify an incorrect assignment of shell size, subshell shape, spatial orientation or spin projection to its quantum number.', 'concept', 2,
        ['n: shell and size; l: shape; mₗ: orientation; mₛ: spin projection'], 'Assigning spatial orientation to the spin quantum number', ['aakash:44', 'aakash:113'])
add('E1.5', 'Which association between a quantum number and the property it specifies is incorrect?',
    ['n: principal shell and characteristic size', 'l: subshell and orbital shape', 'mₗ: spatial orientation of an orbital', 'mₛ: spatial orientation of an orbital'], 4,
    'Identify the incorrect physical interpretation.', 'Separate orbital quantum numbers from electron spin.',
    [('Interpret orbital labels', 'n labels the shell, l the subshell shape, and mₗ the orbital orientation.'), ('Interpret spin', 'mₛ specifies spin projection. The incorrect association is mₛ: spatial orientation of an orbital.')],
    ['The principal quantum number does label the shell and its characteristic size.', 'The azimuthal quantum number does identify subshell shape.', 'The magnetic quantum number does distinguish orbital orientations.'], 'mₗ describes orbital orientation; mₛ describes spin projection.')

variant('E1.6', 'E1.1', 'Quantum numbers from an f label', 'Read principal and azimuthal quantum numbers from a specified f-subshell label.', 'concept', 1,
        ['For nf, n is the written shell number and l = 3'], 'Using the shell number as the azimuthal quantum number', ['aakash:27'])
add('E1.6', 'For an electron in the 6f subshell, the principal and azimuthal quantum numbers are respectively',
    ['n = 6, l = 4', 'n = 6, l = 3', 'n = 5, l = 3', 'n = 6, l = 5'], 2,
    'Read n and l from the subshell notation.', 'Read the numeral and translate the spectroscopic letter.',
    [('Read the shell', 'The numeral in 6f specifies n = 6.'), ('Translate the letter', 'The sequence s, p, d, f corresponds to l = 0, 1, 2, 3. Thus n = 6, l = 3.')],
    ['l = 4 denotes a g subshell.', 'The written numeral is n itself, not n − 1.', 'l = 5 denotes an h subshell.'], 'The numeral gives n; the letter s, p, d or f gives l = 0, 1, 2 or 3.')

variant('E1.7', 'E1.1', 'First shell containing g orbitals', 'Infer the smallest principal quantum number allowing a g subshell from l < n.', 'numerical', 2,
        ['nmin = l + 1, with l = 4 for g'], 'Allowing l = n', ['aakash:30'])
numeric('E1.7', 'A g subshell has azimuthal quantum number l = 4. The smallest principal quantum number of a shell containing this subshell is',
        [quantity('ell', 4, '', 'l = 4'), find('n', '', 'smallest principal quantum number')], [('n', 'n = ell+1')], '', '', [.8, 1.2, .6], 3,
        'Find the first shell that can contain a g subshell.', 'Allowed l values run from 0 to n − 1, so nmin = 4 + 1.',
        ['This allows l = n, which is forbidden.', 'A higher shell can contain g orbitals, but it is not the first.', 'A shell with n = 3 cannot contain l = 4.'])

variant('E1.8', 'E1.2', 'Number of spatial orientations', 'From a given azimuthal quantum number, count allowed mₗ values, distinguishing orbitals from electron capacity.', 'numerical', 2,
        ['Number of orbital orientations = 2l + 1'], 'Doubling the orbital count to obtain electron capacity', ['aakash:35', 'aakash:74'])
numeric('E1.8', 'For a subshell with l = 4, how many distinct spatial orientations of its orbitals are allowed?',
        [quantity('ell', 4, '', 'l = 4'), find('count', '', 'how many distinct spatial orientations')], [('count', 'count = 2*ell+1')], '', '', [2, 4/9, 7/9], 1,
        'Count distinct orbital orientations.', 'mₗ takes every integer from −4 to +4, giving 2(4) + 1 values.',
        ['This counts electrons of both spins rather than spatial orbitals.', 'This confuses the azimuthal quantum number with the number of orientations.', 'This is the orientation count for l = 3.'])

variant('E1.9', 'E1.2', 'Electron capacity of the fourth shell', 'Calculate the maximum electron population in the n = 4 principal shell, distinguishing n² orbitals from 2n² electrons.', 'numerical', 1,
        ['Maximum shell population = 2n²'], 'Reporting the orbital count instead of the electron capacity', ['aakash:34'])
numeric('E1.9', 'When all subshells of the N shell (n = 4) are completely filled, the total electron population of that shell is',
        [quantity('n', 4, '', 'n = 4'), find('count', '', 'total electron population')], [('count', 'count = 2*n^2')], '', '', [.5, .25, 2], 4,
        'Find the maximum electron population of the fourth shell.', 'The shell contains n² orbitals, each with two electrons: 2(4)².',
        ['This counts spatial orbitals, omitting the two spin states.', 'This uses 2n instead of 2n².', 'This includes an extra factor of two.'])

variant('E2.5', 'E2.1', 'Lobes and the exceptional d orbital', 'Recognise that four conventional real d orbitals have four lobes while dz² has two axial lobes and a torus.', 'concept', 2,
        ['Four real d orbitals have four lobes; dz² has two axial lobes and a torus'], 'Drawing dz² as another four-lobed cloverleaf', ['aakash:81'])
add('E2.5', 'Which statement correctly describes the usual real d-orbital shapes?',
    ['Every d orbital has four lobes and no ring', 'Every d orbital has two lobes and one ring', 'Four d orbitals have four lobes; dz² has two axial lobes and a ring', 'Four d orbitals have two lobes; dz² has four lobes'], 3,
    'Identify the typical d-orbital lobe count and its exception.', 'Distinguish the four cloverleaf orbitals from dz².',
    [('Identify the usual shape', 'The real dxy, dyz, dxz and dx²−y² orbitals each have four lobes.'), ('Identify the exception', 'dz² has two axial lobes and a toroidal region. Four d orbitals have four lobes; dz² has two axial lobes and a ring.')],
    ['dz² is the exception to the four-lobed description.', 'Only dz² has this two-lobe and ring description.', 'This interchanges the ordinary d shapes and the exceptional dz² shape.'], 'Most conventional d orbitals are four-lobed; dz² has a different shape.')

variant('E2.6', 'E2.4', 'Mean radial distance of a hydrogenic electron', 'Calculate mean electron–nucleus distance for a specified one-electron orbital using the explicitly supplied expectation-value relation; distinguish it from Bohr radius or most probable radius.', 'numerical', 3,
        ['⟨r⟩ = a₀[3n² − l(l + 1)]/(2Z)'], 'Replacing the expectation value by the Bohr-orbit radius a₀n²/Z', ['pyq_jee_advanced_pyq:1'], True)
numeric('E2.6', 'For hydrogenic orbitals, ⟨r⟩ = a₀[3n² − l(l + 1)]/(2Z). Find ⟨r⟩ for a 3d electron in He⁺. Take a₀ = 0.0528 nm.',
        [quantity('n', 3, '', '3d electron'), quantity('ell', 2, '', '3d electron', 'constant'), quantity('Z', 2, '', 'He⁺', 'constant'), quantity('azero', '.0528', 'nm', 'a₀ = 0.0528 nm'), find('meanr', 'nm', 'Find ⟨r⟩')],
        [('meanr', 'meanr = azero*(3*n^2-ell*(ell+1))/(2*Z)')], 'nm', 'nm', [6/7, 9/7, 2], 2,
        'Calculate the mean electron–nucleus distance in the specified orbital.', 'For 3d, n = 3 and l = 2; for He⁺, Z = 2. Thus ⟨r⟩ = 0.0528[3(3²) − 2(3)]/4 nm.',
        ['This substitutes the Bohr-orbit radius a₀n²/Z for the mean radius.', 'This omits the l(l + 1) term.', 'This omits the factor Z for He⁺.'])

variant('F2.5', 'F2.1', 'Particle composition of a divalent cation', 'Given atomic and mass numbers, determine electron, proton and neutron counts of a doubly positive ion.', 'concept', 2,
        ['p = Z; N = A − Z; e = Z − 2 for X²⁺'], 'Removing protons or adding electrons when forming a cation', ['aakash:3'])
add('F2.5', 'An element X has atomic number 28 and mass number 61. The electron, proton and neutron counts in X²⁺ are respectively',
    ['26, 28, 33', '28, 28, 33', '30, 28, 33', '26, 26, 35'], 1,
    'Determine all three particle counts of the cation.', 'Use Z and A for the nucleus, then apply the ionic charge to the electrons.',
    [('Count the nucleus', 'The nucleus has Z = 28 protons and A − Z = 61 − 28 = 33 neutrons.'), ('Apply the charge', 'A 2+ ion has lost two electrons, leaving 26. The electron, proton and neutron counts are 26, 28, 33.')],
    ['This retains the neutral atom’s electron count.', 'This adds electrons as though the ion were 2−.', 'Ion formation changes the electron count, not the proton count or nuclear composition.'], 'Positive ionic charge means an electron deficit; the nucleus is unchanged.')

# A new skill level is warranted only for lifetime estimates; other skills fit existing levels.
if 'D3' not in levels:
    level = dict(code='D3', name='Excited-state lifetime and energy uncertainty',
                 description='Energy–time uncertainty estimates beyond the textbook passages, with the convention stated explicitly.',
                 owner_code=None, variants=[])
    next(m for m in tree['models'] if m['code'] == 'D')['levels'].append(level)
    levels['D3'] = level

for code, v in new.items():
    level = levels[code.split('.')[0]]
    existing = next((x for x in level['variants'] if x['code'] == code), None)
    if existing is None:
        level['variants'].append(v)
    else:
        assert existing == v, ('Refusing to change a variant', code)

for levelcode in sorted({code.split('.')[0] for code in items}):
    path = P / 'drafts' / (levelcode + '.json')
    draft = json.loads(path.read_text()) if path.exists() else {'items': []}
    for code, item in items.items():
        if code.split('.')[0] != levelcode:
            continue
        existing = next((x for x in draft['items'] if x['variant'] == code), None)
        if existing is None:
            draft['items'].append(item)
        else:
            assert existing == item, ('Refusing to change a draft', code)
    path.write_text(json.dumps(draft, ensure_ascii=False, indent=2) + '\n')

# Reference placements can now point to the exact new form. Original variant metadata stays frozen.
placements = {ref: code for code, v in new.items() for ref in v['refs']}
for entry in tree['reference_map']:
    if entry['ref'] in placements:
        entry['variant'] = placements[entry['ref']]
        entry['note'] = 'Exam extension: exact usable question form; original wording and numerical data are not reused. Source exam-year labels are not independently authenticated.'

(P / 'pattern_tree.json').write_text(json.dumps(tree, ensure_ascii=False, indent=1) + '\n')
(P / 'extension_numerical_checks.json').write_text(json.dumps(reports, ensure_ascii=False, indent=2) + '\n')
print('Appended', len(new), 'exam variants and set-1 questions;', len(reports), 'numerical solver checks.')
