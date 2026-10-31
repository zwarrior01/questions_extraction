"""Fifteen source examples with one written calculation before each linked picture.

Keep the existing 66 picture specifications. Lines use the stated precision;
integer rescaling for long division is explained before the picture.
No model API or database access.
"""
from pathlib import Path
import sys
sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from solved_example import solved_example


def Q(a, b, line, out):
    return [line, {'longdiv': [a, b], 'places': 6, 'in': str(a), 'out': '$'+out+'$',
                   'caption': 'Follow the quotient digits and remainders; the decimal returns to the written line.'}]


def M(a, b, source, line, out):
    return [line, {'tool': 'double_line', 'params': {'a': 1, 'b': a, 'target': b,
                   'on': 'top', 'top': 'multiplier', 'bottom': 'product', 'at': 0},
                   'in': str(source), 'out': '$'+out+'$',
                   'caption': 'The same scale change on both lines gives the product.'}]


def E(eq, solve, source, line, out):
    return [line, {'eq': eq, 'solve': solve, 'in': source, 'out': '$'+out+'$'}]


def S(title, *items):
    return title, [v for item in items for v in (item if isinstance(item, list) else [item])]


def rebuild_example(i, problem, lines, chapter, c=None, level='core'):
    if i == 'oxygen-ppm':
        ss = [
            S('Find the oxygen mass fraction', Q(6, 1030000,
              r'Multiply numerator and denominator by 1000 to remove the decimal in the oxygen mass: $\dfrac{6\times10^{-3}}{1030}=\dfrac{6}{1030000}\approx5.83\times10^{-6}$.', r'5.83\times10^{-6}')),
            S('Convert the fraction to mass ppm', Q(6000, 1030,
              r'$\text{Mass ppm}=\dfrac{6\times10^{-3}}{1030}\times10^6=\dfrac{6000}{1030}\approx5.8$.', '5.8')),
        ]
    elif i == 'example-1-1':
        ss = [
            S('Choose the solution mass', 'Take 100 g solution: 20 g ethylene glycol and 80 g water.'),
            S('Convert glycol mass to moles', Q(20, 62,
              r'$n_{\rm glycol}=\dfrac{20}{62}\approx0.322\,\mathrm{mol}$.', '0.322')),
            S('Convert water mass to moles', Q(80, 18,
              r'$n_{\rm water}=\dfrac{80}{18}\approx4.444\,\mathrm{mol}$.', '4.444')),
            S('Add the mole amounts', r'Total amount is $0.322+4.444=4.766\,\mathrm{mol}$.'),
            S('Find the mole fractions', Q(322, 4766,
              r'Multiply numerator and denominator by 1000 to divide whole numbers: $x_{\rm glycol}=\dfrac{0.322}{4.766}=\dfrac{322}{4766}\approx0.068$.', '0.068'),
              r'$x_{\rm water}=1-0.068=0.932$.'),
        ]
    elif i == 'example-1-2':
        ss = [
            S('Convert solute mass to moles', Q(5, 40, r'$n=\dfrac{5}{40}=0.125\,\mathrm{mol}$.', '0.125')),
            S('Convert solution volume to litres', Q(450, 1000, r'$V=\dfrac{450}{1000}=0.450\,\mathrm L$.', '0.450')),
            S('Divide moles by litres', Q(125, 450,
              r'Multiply numerator and denominator by 1000 so the divisor is a whole number: $M=\dfrac{0.125}{0.450}=\dfrac{125}{450}\approx0.278\,\mathrm{mol\,L^{-1}}$.', '0.278')),
        ]
    elif i == 'example-1-3':
        ss = [
            S('Convert acid mass to moles', Q(25, 600,
              r'Multiply numerator and denominator by 10 to remove the decimal: $n=\dfrac{2.5}{60}=\dfrac{25}{600}\approx0.0417\,\mathrm{mol}$.', '0.0417')),
            S('Convert solvent mass to kilograms', Q(75, 1000,
              r'$w_{\rm solvent}=\dfrac{75}{1000}=0.075\,\mathrm{kg}$.', '0.075')),
            S('Divide by solvent kilograms', Q(417, 750,
              r'Multiply numerator and denominator by 10000 so the divisor is a whole number: $m=\dfrac{0.0417}{0.075}=\dfrac{417}{750}=0.556\,\mathrm{mol\,kg^{-1}}$.', '0.556')),
        ]
    elif i == 'example-1-4':
        ss = [
            S('Apply Henry’s law', E('p = kx', 'x', '0.987',
              r'Write $k=K_H$. Henry’s law $p=kx$ gives $x=\dfrac{p}{k}$.', r'x=\dfrac{p}{k}'),
              Q(987, 76480,
              r'To divide with a whole-number numerator, write $0.987=987\times10^{-3}$. Then $\dfrac{987}{76480}\approx0.0129$.', '0.0129')),
            S('Use the dilute dissolved-mole approximation',
              r'Restore $10^{-3}$: $x\approx0.0129\times10^{-3}=1.29\times10^{-5}$.',
              r'Take the amount of water as $55.5\,\mathrm{mol}$. Since dissolved nitrogen is very small, $x=\dfrac{n_{N_2}}{55.5+n_{N_2}}\approx\dfrac{n_{N_2}}{55.5}$.'),
            S('Find dissolved nitrogen', M(55.5, 1.29, '55.5',
              r'$55.5\times1.29=71.595$.', '71.595'),
              r'Restore the factor $10^{-5}$: $n_{N_2}\approx55.5\times1.29\times10^{-5}\approx7.16\times10^{-4}\,\mathrm{mol}=0.716\,\mathrm{mmol}$.'),
        ]
    elif i == 'example-1-5':
        ss = [
            S('Find chloroform mole amount', Q(255, 1195,
              r'Multiply numerator and denominator by 10 so the divisor is a whole number: $n_1=\dfrac{25.5}{119.5}=\dfrac{255}{1195}\approx0.2134\,\mathrm{mol}$.', '0.2134')),
            S('Find dichloromethane mole amount', Q(40, 85,
              r'$n_2=\dfrac{40}{85}\approx0.47\,\mathrm{mol}$.', '0.47')),
            S('Find liquid mole fractions',
              r'At the retained precision, total amount is $0.213+0.47=0.683\,\mathrm{mol}$.', Q(213, 683,
              r'Multiply numerator and denominator by 1000 to divide whole numbers: $x_1=\dfrac{0.213}{0.683}=\dfrac{213}{683}\approx0.312$.', '0.312'),
              r'$x_2=1-0.312=0.688$.'),
            S('Calculate the total pressure', r'$415-200=215\,\mathrm{mmHg}$.',
              M(215, 0.688, '0.688', r'$215\times0.688=147.92\approx147.9\,\mathrm{mmHg}$.', '147.92'),
              r'$p_{\rm total}=200+147.9=347.9\,\mathrm{mmHg}$.'),
            S('Find chloroform partial pressure', M(200, 0.312, '0.312',
              r'$p_1=200\times0.312=62.4\,\mathrm{mmHg}$.', '62.4')),
            S('Find dichloromethane partial pressure', M(415, 0.688, '0.688',
              r'$p_2=415\times0.688=285.52\approx285.5\,\mathrm{mmHg}$.', '285.52')),
            S('Find chloroform vapour fraction', Q(624, 3479,
              r'Multiply numerator and denominator by 10 so the divisor is a whole number: $y_1=\dfrac{62.4}{347.9}=\dfrac{624}{3479}\approx0.18$.', '0.18')),
            S('Find dichloromethane vapour fraction', Q(2855, 3479,
              r'Multiply numerator and denominator by 10 so the divisor is a whole number: $y_2=\dfrac{285.5}{347.9}=\dfrac{2855}{3479}\approx0.82$.', '0.82'),
              'The vapour is enriched in the more volatile dichloromethane.'),
        ]
    elif i == 'example-1-6':
        ss = [
            S('Calculate the pressure lowering', r'$\Delta p_1=0.850-0.845=0.005\,\mathrm{bar}$.'),
            S('Divide by pure-solvent pressure', Q(5, 850,
              r'Multiply numerator and denominator by 1000 so the divisor is a whole number: $\dfrac{\Delta p_1}{p_1^0}=\dfrac{0.005}{0.850}=\dfrac{5}{850}\approx0.00588$.', '0.00588')),
            S('Multiply solute mass by solvent molar mass', M(0.5, 78, '0.5', r'$0.5\times78=39$.', '39')),
            S('Multiply by pure-solvent pressure', M(39, 0.850, '0.850', r'$39\times0.850=33.15$.', '33.15')),
            S('Multiply solvent mass by pressure lowering', M(39, 0.005, '0.005', r'$39\times0.005=0.195$.', '0.195')),
            S('Use the dilute molar-mass relation', E('Msd = wmp', 'M', '0.5',
              r'Let $s=w_1$, $d=\Delta p_1$, $w=w_2$, $m=M_1$ and $p=p_1^0$. The mass relation $Msd=wmp$ gives $M=\dfrac{wmp}{sd}$.', r'M=\dfrac{wmp}{sd}'),
              Q(33150, 195, r'Multiply numerator and denominator by 1000 so the divisor is a whole number: $M_2=\dfrac{33.15}{0.195}=\dfrac{33150}{195}=170\,\mathrm{g\,mol^{-1}}$.', '170')),
        ]
    elif i == 'example-1-7':
        ss = [
            S('Find glucose moles and molality', Q(18, 180,
              r'$n=\dfrac{18}{180}=0.1\,\mathrm{mol}$.', '0.1'), r'$m=\dfrac{0.1}{1}=0.1\,\mathrm{mol\,kg^{-1}}$.'),
            S('Find boiling elevation', M(0.52, 0.1, '0.1', r'$\Delta T_b=0.52\times0.1=0.052\,\mathrm K$.', '0.052')),
            S('Find the solution boiling temperature', r'$T_b=373.15+0.052=373.202\,\mathrm K$.'),
        ]
    elif i == 'example-1-8':
        ss = [
            S('Find the temperature elevation', r'$\Delta T_b=354.11-353.23=0.88\,\mathrm K$.'),
            S('Isolate molar mass', E('DMs = 1000kw', 'M', '1000',
              r'Write $D=\Delta T_b$, $k=K_b$, $w=w_2$ and $s=w_1$. From $DMs=1000kw$, obtain $M=\dfrac{1000kw}{Ds}$.', r'M=\dfrac{1000kw}{Ds}')),
            S('Include the gram-to-kilogram factor', M(2.53, 1000, '2.53', r'$2.53\times1000=2530$.', '2530')),
            S('Include the solute mass', M(2530, 1.80, '1.80', r'$2530\times1.80=4554$.', '4554')),
            S('Multiply elevation by solvent mass', M(0.88, 90, '90', r'$0.88\times90=79.2$.', '79.2')),
            S('Find solute molar mass', Q(45540, 792,
              r'Multiply numerator and denominator by 10 so the divisor is a whole number: $M_2=\dfrac{4554}{79.2}=\dfrac{45540}{792}=57.5\,\mathrm{g\,mol^{-1}}$.', '57.5'),
              r'To the stated precision, $M_2\approx58\,\mathrm{g\,mol^{-1}}$.'),
        ]
    elif i == 'example-1-9':
        ss = [
            S('Convert glycol mass to moles', Q(45, 62, r'$n=\dfrac{45}{62}\approx0.73\,\mathrm{mol}$.', '0.73')),
            S('Convert water mass to kilograms', Q(600, 1000, r'$w_{\rm water}=\dfrac{600}{1000}=0.600\,\mathrm{kg}$.', '0.600')),
            S('Find molality', Q(73, 60,
              r'Multiply numerator and denominator by 100 so the divisor is a whole number: $m=\dfrac{0.73}{0.600}=\dfrac{73}{60}\approx1.2\,\mathrm{mol\,kg^{-1}}$.', '1.2')),
            S('Calculate freezing depression', M(1.86, 1.2, '1.2', r'$\Delta T_f=1.86\times1.2=2.232\approx2.2\,\mathrm K$.', '2.232')),
            S('Find the freezing point', r'$T_f=273.15-2.2=270.95\,\mathrm K$.'),
        ]
    elif i == 'example-1-10':
        ss = [
            S('Isolate solute molar mass', E('DMs = 1000kw', 'M', '1000',
              r'Let $D=\Delta T_f$, $k=K_f$, $w=w_2$ and $s=w_1$. From $DMs=1000kw$, obtain $M=\dfrac{1000kw}{Ds}$.', r'M=\dfrac{1000kw}{Ds}')),
            S('Include the gram-to-kilogram factor', M(5.12, 1000, '5.12', r'$5.12\times1000=5120$.', '5120')),
            S('Multiply depression by solvent mass', M(0.40, 50, '50', r'$0.40\times50=20$.', '20')),
            S('Find solute molar mass', Q(5120, 20, r'$M_2=\dfrac{5120\times1.00}{20}=256\,\mathrm{g\,mol^{-1}}$.', '256')),
        ]
    elif i == 'example-1-11':
        ss = [
            S('Convert solution volume', Q(200, 1000, r'$V=\dfrac{200}{1000}=0.200\,\mathrm L$.', '0.200')),
            S('Rearrange the osmotic-pressure relation', E('Mpv = wrt', 'M', '1.26',
              r'Write $p=\Pi$, $v=V$, $w=w_2$, $r=R$ and $t=T$. From $Mpv=wrt$, obtain $M=\dfrac{wrt}{pv}$.', r'M=\dfrac{wrt}{pv}')),
            S('Multiply protein mass by gas constant',
              r'Write $1.26=126\times10^{-2}$ and $0.083=83\times10^{-3}$; their product carries a factor $10^{-5}$.',
              M(126, 83, '126', r'$126\times83=10458$.', '10458')),
            S('Include absolute temperature', M(10458, 300, '300', r'$10458\times300=3137400$.', '3137400'),
              r'Restore the factor $10^{-5}$: $1.26\times0.083\times300=31.374$.'),
            S('Calculate the pressure–volume product', M(2.57, 0.200, '2.57', r'$2.57\times0.200=0.514$.', '0.514'),
              r'With the pressure’s factor $10^{-3}$, $\Pi V=0.514\times10^{-3}=0.000514\,\mathrm{bar\,L}$.'),
            S('Evaluate with the printed constants', Q(31374, 514,
              r'Multiply numerator and denominator by $10^6$: $M_2=\dfrac{31.374}{0.000514}=\dfrac{31374000}{514}$. Take a factor of 1000 out of the numerator: $M_2=1000\times\dfrac{31374}{514}$. Divide $\dfrac{31374}{514}\approx61.039$.', '61.039'),
              r'Multiply the quotient by 1000: $M_2\approx61039\,\mathrm{g\,mol^{-1}}$.'),
            S('Compare with the stated result', lines[3]),
        ]
    elif i == 'kcl-dissociation':
        ss = [
            S('Count particles after complete dissociation', lines[0]),
            S('Calculate boiling elevation', M(2, 0.52, '2', r'$\Delta T_b=2\times0.52=1.04\,\mathrm K$.', '1.04')),
            S('Infer apparent molar mass if dissociation is ignored', Q(745, 20,
              r'Multiply numerator and denominator by 10 to remove the decimal: $M_{\rm apparent}=\dfrac{74.5}{2}=\dfrac{745}{20}=37.25\,\mathrm{g\,mol^{-1}}$.', '37.25')),
        ]
    elif i == 'example-1-12':
        ss = [
            S('Include the gram-to-kilogram factor', M(4.9, 1000, '4.9', r'$4.9\times1000=4900$.', '4900')),
            S('Include the solute mass', M(4900, 2, '2', r'$4900\times2=9800$.', '9800')),
            S('Multiply solvent mass by freezing depression', M(25, 1.62, '25', r'$25\times1.62=40.5$.', '40.5')),
            S('Calculate apparent molar mass', Q(980000, 4050,
              r'Multiply numerator and denominator by 100 so the divisor is a whole number: $M_{\rm apparent}=\dfrac{9800}{40.5}=\dfrac{980000}{4050}\approx241.98\,\mathrm{g\,mol^{-1}}$.', '241.98')),
            S('Calculate the van’t Hoff factor', Q(12200, 24198,
              r'Multiply numerator and denominator by 100 so the divisor is a whole number: $i=\dfrac{122}{241.98}=\dfrac{12200}{24198}\approx0.504$.', '0.504')),
            S('Count monomer and dimer particles', lines[2], lines[3]),
            S('Find the associated fraction', E('2i = 2 - a', 'a', '2',
              r'Multiplying $i=1-\alpha/2$ by two gives $2i=2-\alpha$. With $a=\alpha$, $a=2-2i$.', 'a=2-2i'),
              M(2, 0.496, '0.496', r'$1-i=1-0.504=0.496$, so $\alpha=2\times0.496=0.992$.', '0.992')),
        ]
    elif i == 'example-1-13':
        ss = [
            S('Find acid mass', M(1.06, 0.6, '0.6', r'Acid mass $=1.06\times0.6=0.636\,\mathrm g$.', '0.636')),
            S('Convert acid mass to moles', Q(636, 60000,
              r'Multiply numerator and denominator by 1000 to remove the decimal: $n=\dfrac{0.636}{60}=\dfrac{636}{60000}=0.0106\,\mathrm{mol}$.', '0.0106')),
            S('Use one kilogram of solvent', lines[1]),
            S('Calculate the nonelectrolyte depression',
              r'Write $1.86=186\times10^{-2}$ and $0.0106=106\times10^{-4}$; their product carries a factor $10^{-6}$.',
              M(186, 106, '106', r'$186\times106=19716$.', '19716'),
              r'Restore that factor: $\Delta T_f=1.86\times0.0106=0.019716\approx0.0197\,\mathrm K$.'),
            S('Compare observed and calculated depression', Q(205, 197,
              r'Multiply numerator and denominator by 10000 so the divisor is a whole number: $i=\dfrac{0.0205}{0.0197}=\dfrac{205}{197}\approx1.041$.', '1.041')),
            S('Find the dissociated fraction', lines[4], E('i = 1 + a', 'a', '1',
              r'With $a=\alpha$, $i=1+a$ gives $a=i-1$.', 'a=i-1'),
              r'$\alpha=1.041-1=0.041$.'),
            S('Calculate the dissociation-constant numerator',
              r'Take $c\approx0.0106\,\mathrm{mol\,L^{-1}}$, since solution volume is approximately one litre. Write $0.041=41\times10^{-3}$ and $0.0106=106\times10^{-4}$; the product $c\alpha^2$ carries $10^{-10}$.',
              M(41, 41, '41', r'$41\times41=1681$.', '1681'),
              M(106, 1681, '106', r'$106\times1681=178186$.', '178186')),
            S('Divide by the undissociated fraction',
              r'$1-\alpha=1-0.041=0.959$. Restore $10^{-10}$ in the numerator. Multiplying numerator and denominator by 1000 gives $K_a=\dfrac{178186\times10^{-10}}{0.959}=\dfrac{178186}{959}\times10^{-7}$.',
              Q(178186, 959, r'$\dfrac{178186}{959}\approx185.8$.', '185.8'),
              r'Hence $K_a\approx185.8\times10^{-7}\approx1.86\times10^{-5}$.'),
        ]
    else:
        raise ValueError('Unmapped example '+i)
    n=14 if i=='oxygen-ppm' else 15 if i=='kcl-dissociation' else int(i.split('-')[-1])
    ex={'title':i.replace('-',' ').title(),'problem':problem,'ask':{'oxygen-ppm':'Find the oxygen concentration in mass ppm.','kcl-dissociation':'Find particle amount, boiling elevation and apparent molar mass.', 'example-1-1':'Find both mole fractions.','example-1-2':'Find molarity.','example-1-3':'Find molality.','example-1-4':'Find the amount of dissolved nitrogen.','example-1-5':'Find total vapour pressure and vapour composition.','example-1-6':'Find solute molar mass.','example-1-7':'Find the solution boiling point.','example-1-8':'Find solute molar mass.','example-1-9':'Find the freezing point.','example-1-10':'Find solute molar mass.','example-1-11':'Find protein molar mass.','example-1-12':'Find the fraction of benzoic acid molecules associated.','example-1-13':'Find the van’t Hoff factor, dissociated fraction and acid dissociation constant.'}[i], 'steps':ss,'model':[lines[-1]]}
    b=solved_example(i,chapter,'SOLN',n,ex,level)
    if c:b['concepts']=c
    return b
