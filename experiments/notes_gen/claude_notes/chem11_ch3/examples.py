"""Calculation examples for chapter 3. No generated narration or API requests."""
from pathlib import Path
import sys
sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from solved_example import solved_example


def picture(tool, params, source, out):
    return {'tool': tool, 'params': dict(params, at=0), 'in': source, 'out': '$'+out+'$'}


def rebuild(i, problem, lines, chapter, concepts=None, level='core'):
    if i == 'triad-average':
        steps = [
            ('Add the outer atomic weights', [r'$7+39=46$.', picture('add_sub', {'op':'add','a':7,'b':39}, '7', '46')]),
            ('Find their mean', [r'$\dfrac{46}{2}=23$.', {'longdiv':[46,2],'in':'46','out':'$23$'}, lines[1]]),
        ]
        ask = 'Find the mean of the lithium and potassium atomic weights and compare it with sodium.'
        model = [r'The mean atomic weight is $23$, equal to sodium’s stated atomic weight.']
        number = 11
    elif i == 'problem-3-2':
        steps = [
            ('Identify the subshells filled', [lines[0]]),
            ('Count the s and d orbitals', [r'There is one $5s$ orbital and five $4d$ orbitals: $1+5=6$.', picture('add_sub',{'op':'add','a':1,'b':5},'1','6')]),
            ('Include the p orbitals', [r'There are three $5p$ orbitals: $6+3=9$.', picture('add_sub',{'op':'add','a':6,'b':3},'6','9')]),
            ('Count the electrons accommodated', [r'Two electrons per orbital give $2\times9=18$.', picture('multiply_model',{'a':2,'b':9,'view':'array'},'2','18')]),
        ]
        ask = 'Justify the presence of 18 elements in the fifth period.'
        model = ['Nine orbitals accommodate 18 electrons, so the fifth period contains 18 elements.']
        number = 2
    elif i in ('chlorine-radius', 'copper-radius'):
        chlorine = i == 'chlorine-radius'
        distance, radius, label = (198,99,'covalent') if chlorine else (256,128,'metallic')
        steps = [('Take half the internuclear distance', [
            rf'$r_{{\rm {label}}}=\dfrac{{{distance}}}{{2}}={radius}\,\mathrm{{pm}}$.',
            {'longdiv':[distance,2],'in':str(distance),'out':'$'+str(radius)+'$'}, lines[1]])]
        ask = 'Find the '+label+' radius from the stated internuclear distance.'
        model = [rf'The {label} radius is ${radius}\,\mathrm{{pm}}$.']
        number = 12 if chlorine else 13
    elif i == 'problem-3-8':
        steps = [
            ('Match silicon and bromine valences', [lines[0], r'Four bromine atoms contribute $4\times1=\boxed{4}$, matching silicon’s valence.', picture('multiply_model',{'a':4,'b':1,'view':'array'},'4',r'\boxed{4}'), lines[1]]),
            ('Find the aluminium contribution', [lines[2], r'Two aluminium atoms contribute $2\times3=6$.', picture('multiply_model',{'a':2,'b':3,'view':'array'},'2','6')]),
            ('Match the sulfur contribution', [r'Three sulfur atoms contribute $3\times2=6$.', picture('multiply_model',{'a':3,'b':2,'view':'array'},'3','6'), lines[3]]),
        ]
        ask = 'Predict the formulas formed by silicon with bromine, and aluminium with sulfur.'
        model = [r'Silicon and bromine form $SiBr_4$; aluminium and sulfur form $Al_2S_3$.']
        number = 8
    elif i == 'problem-3-9':
        steps = [
            ('Find the oxidation state', [r'Water is neutral and chloride contributes $-1$. If aluminium’s oxidation state is $x$, then $x-1=+2$, giving $x=+3$.', {'eq':'x - 1 = 2','solve':'x','in':'1','out':'$x=+3$'}]),
            ('Count the bonded ligands', [r'One chloride and five water ligands give covalency $1+5=6$.', picture('add_sub',{'op':'add','a':1,'b':5},'1','6')]),
        ]
        ask = 'Compare aluminium’s oxidation state and covalency in the complex.'
        model = [lines[2]]
        number = 9
    else:
        return None
    result = solved_example(i, chapter, 'PERI', number,
                           {'title': i.replace('-',' ').title(), 'problem':problem,
                            'ask':ask,'steps':steps,'model':model}, level)
    if concepts:
        result['concepts'] = concepts
    return result
