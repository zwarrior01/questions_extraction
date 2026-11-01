/* Sample solutions for the studio. Every working line is checked when the page loads (and by check_examples.js). */
(function (root) {
    const EXAMPLES = [
        {
            id: 'MATH_PQ1', subject: 'Maths · Class 8', source: 'Algebraic expressions',
            title: 'Find the value of a fraction of expressions',
            question: 'Find the value of $(a + bc - c)/(cd - e)$ when $a = 4$, $b = 3$, $c = 2$, $d = 5$ and $e = 6$.',
            q: {
                a: { value: '4' }, b: { value: '3' }, c: { value: '2' }, d: { value: '5' }, e: { value: '6' },
                y: { name: 'value of the fraction', find: true, value: '2' }
            },
            steps: [
                { kind: 'given' },
                { kind: 'find', say: 'Call the value of the whole fraction $y$.' },
                { kind: 'formula', title: 'The top and the bottom are each one bracket', math: ['y = (a + bc - c)/(cd - e)'],
                    say: 'Work out the numerator and the denominator first. Divide last.' },
                { kind: 'work', title: 'Put the numbers in, multiply first, then add and subtract',
                    lines: ['y = (a + bc - c)/(cd - e)', { sub: true }, '= (4 + 6 - 2)/(10 - 6)', '= 8/4', '= 2'] },
                { kind: 'answer', math: 'y = 2' }
            ]
        },
        {
            id: 'MATH_EQ1', subject: 'Maths · Class 7', source: 'Simple equations',
            title: 'Solve an equation by moving terms',
            question: 'Solve $3x + 7 = 22$.',
            q: { x: { name: 'the number we want', find: true, value: '5' } },
            steps: [
                { kind: 'idea', title: 'Watch the pieces move', say: 'Scroll slowly: each piece travels to its new place.',
                    maths: { eq: '3x + 7 = 22', solve: 'x' } },
                { kind: 'work', title: 'Move 7 to the other side', say: 'A term that crosses $=$ changes its sign.',
                    lines: ['3x + 7 = 22', '3x = 22 - 7', '3x = 15'] },
                { kind: 'work', title: 'Move the 3 that multiplies x', say: 'A number multiplying the whole side goes under the other side.',
                    lines: ['3x = 15', 'x = 15/3', 'x = 5'] },
                { kind: 'answer', math: 'x = 5', say: 'Check: $3 × 5 + 7 = 22$.' }
            ]
        },
        {
            id: 'MATH_FRAC_ADD', subject: 'Maths · Class 6', source: 'Fractions',
            title: 'Add fractions with different denominators',
            question: 'Find $5/6 + 1/4$. Then write $18/24$ in its lowest terms.',
            q: { y: { name: 'the sum', find: true, value: '13/12' }, z: { name: '18/24 in lowest terms', find: true, value: '3/4' } },
            steps: [
                { kind: 'idea', title: 'The common denominator is the LCM of 6 and 4',
                    maths: { tool: 'hcf_lcm', params: { a: 6, b: 4 }, caption: 'LCM = 2 × 2 × 3 = 12' } },
                { kind: 'idea', title: 'Cut both into twelfths, then count', maths: { tool: 'fraction_bar', params: { a: 5, b: 6, c: 1, d: 4, mode: 'add' } } },
                { kind: 'work', title: 'Make the denominators the same, then add the tops', say: '$12$ is the smallest number that both $6$ and $4$ divide.',
                    lines: ['y = 5/6 + 1/4', '= 10/12 + 3/12', '= (10 + 3)/12', '= 13/12'] },
                { kind: 'work', title: '13/12 as a mixed number', maths: { eq: '13/12', mixed: true } },
                { kind: 'work', title: 'Lowest terms: cancel the common factor', lines: ['z = 18/24', '= 3/4'], maths: { eq: '18/24' } },
                { kind: 'answer', math: ['y = 13/12', 'z = 3/4'] }
            ]
        },
        {
            id: 'MATH_PQ2', subject: 'Maths · Class 7', source: 'Fractions',
            title: 'A fraction divided by a fraction',
            question: 'Simplify $(3/4 + 1/2)/(5/8)$.',
            q: { y: { name: 'the value', find: true, value: '2' } },
            steps: [
                { kind: 'idea', title: 'Make the numerator one fraction', say: 'Write $1/2$ as quarters so it can be added to $3/4$.',
                    lines: ['y = (3/4 + 1/2)/(5/8)', '= (3/4 + 2/4)/(5/8)', '= ((3 + 2)/4)/(5/8)', '= (5/4)/(5/8)'] },
                { kind: 'work', title: 'Dividing by a fraction is multiplying by it upside down',
                    lines: ['y = (5/4)/(5/8)', '= 5/4 × 8/5', '= cancel(5)/4 × 8/cancel(5)', '= 8/4', '= 2'] },
                { kind: 'answer', math: 'y = 2' }
            ]
        },
        {
            id: 'PHY11_EX4_5', subject: 'Physics · Class 11', source: 'NCERT Exemplar 4.5 · Motion in a Plane',
            title: 'Same speed, a different launch angle',
            question: 'The horizontal range of a projectile fired at an angle of $15°$ is $50 "m"$. If it is fired with the same speed at an angle of $45°$, its range will be',
            options: ['$60 "m"$', '$71 "m"$', '$100 "m"$', '$141 "m"$'], answer: 2,
            q: {
                theta_1: { name: 'first launch angle', value: '15°', part: 'path' },
                R_1: { name: 'range at 15°', value: '50', unit: 'm', part: 'path' },
                theta_2: { name: 'second launch angle', value: '45°', part: 'others' },
                R_2: { name: 'range at 45°', find: true, value: '100', unit: 'm', part: 'others' },
                u: { name: 'launch speed, the same both times' },
                g: { name: 'acceleration due to gravity, the same both times', hide: false }
            },
            figure: { tool: 'projectile', params: { v0: 20, theta: 15, mode: 'plain', compare: [45], values: false } },
            steps: [
                { kind: 'given', keys: ['theta_1', 'R_1', 'theta_2', 'u'], fig: { light: ['path'] } },
                { kind: 'find', fig: { light: ['others'] } },
                { kind: 'formula', title: 'Range of a projectile', math: ['R = u^2 sin 2θ / g'],
                    say: 'Only $θ$ changes between the two throws. $u$ and $g$ stay the same.' },
                { kind: 'work', title: 'Divide one range by the other', say: '$u^2$ and $g$ cancel, so only the sines are left.',
                    lines: ['R_2/R_1 = (u^2 sin 2θ_2 / g)/(u^2 sin 2θ_1 / g)', '= sin 2θ_2 / sin 2θ_1', { sub: ['theta_1', 'theta_2'] },
                        '= sin 90° / sin 30°', '= 1/(1/2)', '= 2'], fig: { light: ['path', 'others'] },
                    maths: { tool: 'frac_div', params: { n: '1', d: '1/2', lhs: 'R₂/R₁' } } },
                { kind: 'work', title: 'Twice the first range', lines: ['R_2 = 2 × R_1', { sub: ['R_1'] }, '= 100 "m"'], fig: { light: ['others'] } },
                { kind: 'answer', math: 'R_2 = 100 "m"', say: 'Option **C**. At $45°$ the range is the largest possible for this speed.' }
            ]
        },
        {
            id: 'PHY11_INCLINE', subject: 'Physics · Class 11', source: 'Laws of Motion · friction',
            title: 'How fast does the block speed up?',
            question: 'A block slides down a rough plane inclined at $30°$ to the horizontal. The coefficient of kinetic friction is $0.2$. Find its acceleration. Take $g = 9.8 "m s^-2"$.',
            q: {
                theta: { name: 'angle of the incline', value: '30°', part: 'surface' },
                mu: { name: 'coefficient of kinetic friction', value: '0.2', part: 'force-f' },
                g: { name: 'acceleration due to gravity', value: '9.8', unit: 'm s^-2', part: 'force-w' },
                m: { name: 'mass of the block (it cancels)', part: 'body' },
                a: { name: 'acceleration down the slope', find: true, value: '3.20', unit: 'm s^-2' }
            },
            figure: { tool: 'free_body', params: { body: 'box', body_label: 'm', surface: { angle: 30 },
                forces: [{ label: 'mg', name: 'W', mag: 9.8, dir: 'down' }, { label: 'N', name: 'N', mag: 8.5, dir: 'normal' }, { label: 'f', name: 'f', mag: 1.7, dir: 'up_slope' }],
                components: [{ of: 'W', axis: 'surface', labels: ['mg sin θ', 'mg cos θ'] }] } },
            steps: [
                { kind: 'given', fig: { light: ['surface', 'body'] } },
                { kind: 'find' },
                { kind: 'idea', title: 'Split the weight along and across the slope', math: ['mg sin θ "down the slope"', 'mg cos θ "into the slope"'],
                    fig: { light: ['components'] } },
                { kind: 'formula', title: 'Across the slope nothing moves, so N balances mg cos θ',
                    math: ['N = mg cos θ', 'f = μN = μ mg cos θ'], fig: { light: ['force-n', 'force-f'] } },
                { kind: 'formula', title: 'Along the slope: net force = ma', math: ['ma = mg sin θ - μ mg cos θ', 'cancel(m) a = cancel(m) g(sin θ - μ cos θ)'],
                    say: 'The mass cancels, so the answer does not depend on it.', fig: { light: ['components', 'force-f'] } },
                { kind: 'work', title: 'Put the numbers in',
                    lines: ['a = g(sin θ - μ cos θ)', { sub: true, units: false }, '≈ 9.8(0.5 - 0.2 × 0.866)', '≈ 9.8 × 0.3268', '≈ 3.20 "m s^-2"'] },
                { kind: 'answer', math: 'a ≈ 3.20 "m s^-2" "down the slope"', fig: { params: { acceleration: { label: 'a', dir: 'down_slope' } }, light: ['acceleration'] } }
            ]
        },
        {
            id: 'CHEM11_MOLARITY', subject: 'Chemistry · Class 11', source: 'Some Basic Concepts of Chemistry',
            title: 'Molarity of a salt solution',
            question: '$5.85 "g"$ of NaCl is dissolved in water and the solution is made up to $500 "mL"$. What is its molarity? (Molar mass of NaCl $= 58.5 "g mol^-1"$)',
            options: ['$0.1 "M"$', '$0.2 "M"$', '$0.4 "M"$', '$2 "M"$'], answer: 1,
            q: {
                m: { name: 'mass of NaCl', value: '5.85', unit: 'g' },
                M_m: { name: 'molar mass of NaCl', value: '58.5', unit: 'g mol^-1' },
                V: { name: 'volume of the solution', value: '500', unit: 'mL' },
                n: { name: 'moles of NaCl', find: true, value: '0.1', unit: 'mol' },
                M: { name: 'molarity', find: true, value: '0.2', unit: 'mol L^-1' }
            },
            steps: [
                { kind: 'given' },
                { kind: 'find', keys: ['M'] },
                { kind: 'formula', title: 'Molarity is moles of solute per litre of solution', math: ['M = n/V "(in litres)"'] },
                { kind: 'work', title: 'Moles of NaCl', lines: ['n = m/M_m', { sub: true }, '= 0.1 "mol"'] },
                { kind: 'work', title: 'Volume in litres', lines: ['V = 500 "mL"', '= 500/1000 "L"', '= 0.5 "L"'] },
                { kind: 'work', title: 'Molarity', lines: ['M = n/V', { sub: { n: '0.1 "mol"', V: '0.5 "L"' } }, '= 0.2 "mol L^-1"'],
                    maths: { longdiv: [1, 5], caption: '0.1 ÷ 0.5 is the same as 1 ÷ 5' } },
                { kind: 'answer', math: 'M = 0.2 "mol L^-1"', say: 'Option **B**: a $0.2 "M"$ solution.' }
            ]
        },
        {
            id: 'CHEM11_HBOND', subject: 'Chemistry · Class 11', source: 'Chemical Bonding · theory',
            title: 'Why is water a liquid but H₂S a gas?',
            question: 'H₂O is a liquid at room temperature while H₂S, a heavier molecule, is a gas. The main reason is',
            options: ['H₂S has a larger molar mass', 'hydrogen bonding between H₂O molecules', 'H₂O has a bent shape', 'S is more electronegative than O'], answer: 1,
            q: {},
            steps: [
                { kind: 'text', label: 'Notice', title: 'The heavier molecule boils lower',
                    compare: { cols: ['H₂O', 'H₂S'], rows: [['Molar mass', '18 g mol⁻¹', '34 g mol⁻¹'], ['Boiling point', '100 °C', '−60 °C'], ['At room temperature', 'liquid', 'gas']] },
                    say: 'Heavier molecules usually boil higher. Here it is the other way round, so something extra holds water together.' },
                { kind: 'text', label: 'Compare', title: 'Oxygen pulls electrons much harder than sulphur',
                    compare: { cols: ['O–H bond', 'S–H bond'], rows: [['Electronegativity', 'O 3.5, H 2.1', 'S 2.5, H 2.1'], ['Bond', 'very polar', 'nearly non-polar'], ['H-bond to the next molecule', 'strong', 'none']] } },
                { kind: 'text', label: 'Reason', title: 'Hydrogen bonds link water molecules',
                    points: ['Each H of one water molecule is attracted to an O of the next molecule.', 'Breaking these hydrogen bonds needs extra energy, so water boils at a much higher temperature.', 'H₂S has only weak van der Waals forces between molecules.'] },
                { kind: 'answer', say: 'Option **B**: hydrogen bonding between H₂O molecules.' }
            ]
        }
    ];
    root.QX_STUDIO_EXAMPLES = EXAMPLES;
    if (typeof module !== 'undefined' && module.exports) module.exports = EXAMPLES;
})(typeof window !== 'undefined' ? window : globalThis);
