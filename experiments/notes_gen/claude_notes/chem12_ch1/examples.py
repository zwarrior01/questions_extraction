"""Fifteen source examples, retaining their written lines and adding linked arithmetic.

Scaled integer long division avoids the decimal parser limitation in the shared equation
engine. Decimal scaling and rounding stay written and are requested separately.
No model API and no database access. All solution specs pass the shared build.
"""
from fractions import Fraction
from pathlib import Path
import sys
sys.path.insert(0,str(Path(__file__).resolve().parent.parent))
from solved_example import solved_example

def q(a,b,source,meaning):
    """The decimal is made by actual long division, never a precomputed answer."""
    whole,rem=divmod(a,b); digits=[];seen={};cycle=None
    while rem and len(digits)<6:
        seen[rem]=len(digits)
        digit,rem=divmod(rem*10,b);digits.append(str(digit))
        if rem and rem in seen:
            cycle=seen[rem];break
    tail=''.join(digits)
    if cycle is not None:
        tail=tail[:cycle]+r'\overline{'+tail[cycle:]+'}'
    elif rem:tail+=r'\ldots'
    out=str(whole)+('.'+tail if digits else '')
    return [rf'Using ${source}$, {meaning[0].lower()+meaning[1:]}: $\frac{{{a}}}{{{b}}}={out}$.',
            {'longdiv':[a,b],'places':6,'in':str(a),'out':'$'+out+'$','caption':'Follow the quotient digits and remainders; the decimal returns to the written line.'}]

def mul(a,b,source,meaning):
    # double_line supports these exact products with at most three decimal places.
    out=f'{a*b:.3f}'.rstrip('0').rstrip('.')
    return [rf'{meaning}: ${a}\times {b}={out}$.',
            {'tool':'double_line','params':{'a':1,'b':a,'target':b,'on':'top','top':'multiplier','bottom':'product','at':0},'in':str(source),'out':'$'+out+'$','caption':'The same scale change on both lines gives the product.'}]

def step(title,old,*pictures,extra=()):
    return (title,old+list(extra)+[v for pic in pictures for v in pic])

def rebuild_example(i,problem,lines,chapter,c=None,level='core'):
    l=lines
    if i=='oxygen-ppm':
        ss=[step('Find the oxygen mass fraction',[l[0]],q(6,1030000,'1030','Write the scaled mass ratio')),
            step('Convert the fraction to mass ppm',[l[1]],q(6000,1030,'1030','After multiplying by one million, the ppm value is'))]
    elif i=='example-1-1':
        ss=[step('Choose the solution mass',[l[0]]),
            step('Convert glycol mass to moles',[l[1]],q(20,62,'20','The exact glycol amount before source rounding')),
            step('Convert water mass to moles',[],q(80,18,'80','The water amount')),
            step('Add the source-rounded mole amounts',[l[2]]),
            step('Divide glycol moles by total moles',[l[3]],q(322,4766,'0.322','Using the retained rounded amounts, the glycol mole fraction'))]
    elif i=='example-1-2':
        ss=[step('Convert solute mass to moles',[l[0]],q(5,40,'5','Solute amount')),
            step('Convert final solution volume to litres',[l[1]],q(450,1000,'450','Solution volume in litres')),
            step('Divide moles by litres',[l[2]],q(125,450,'0.125','Scale numerator and denominator equally to divide'))]
    elif i=='example-1-3':
        ss=[step('Convert acid mass to moles',[l[0]],q(25,600,'2.5','Scale both numbers by ten')),
            step('Convert solvent mass to kilograms',[l[1]],q(75,1000,'75','Solvent mass in kilograms')),
            step('Divide by solvent kilograms',[l[2]],q(417,750,'0.0417','Using the source-rounded mole amount'))]
    elif i=='example-1-4':
        ss=[step('Apply Henry’s law',[l[0]],q(987,76480,'0.987','The mantissa ratio before the additional factor of one thousand'),extra=[r'Write $k=K_H$. From $p=kx$, obtain $x=\dfrac{p}{k}$.',{'eq':'p = kx','solve':'x','in':'0.987','out':r'$x=\dfrac{p}{k}$'},r'$x=\dfrac{0.987}{76480}=\dfrac{987}{76480}\times10^{-3}$.']),
            step('Use the dilute dissolved-mole approximation',[l[1]]),
            step('Find dissolved nitrogen',[l[2]],mul(55.5,1.29,'55.5','Mantissa product'),extra=[r'$55.5\times1.29=7.1595\times10$. The factor $10^{-5}$ gives $7.1595\times10^{-4}$ mol.'])]
    elif i=='example-1-5':
        ss=[step('Find chloroform mole amount',[l[0]],q(255,1195,'25.5','Chloroform moles')),
            step('Find dichloromethane mole amount',[],q(40,85,'40','Dichloromethane moles')),
            step('Find liquid mole fractions',[l[1]],q(213,683,'0.213','Chloroform fraction from the rounded mole amounts')),
            step('Calculate the total pressure',[l[2]],mul(215,0.688,'0.688','Pressure increment'),extra=[r'$415-200=215$ mmHg; add the increment to 200 mmHg.']),
            step('Find chloroform partial pressure',[l[3]],mul(200,0.312,'0.312','Chloroform partial pressure')),
            step('Find dichloromethane partial pressure',[],mul(415,0.688,'0.688','Dichloromethane partial pressure')),
            step('Find chloroform vapour fraction',[l[4]],q(624,3479,'62.4','Chloroform vapour fraction')),
            step('Find dichloromethane vapour fraction',[],q(2855,3479,'285.5','Dichloromethane vapour fraction using the retained rounded pressure'))]
    elif i=='example-1-6':
        ss=[step('Calculate the pressure lowering',[l[0]]),
            step('Divide by pure-solvent pressure',[l[1]],q(5,850,'0.005','Relative lowering')),
            step('Multiply solute mass by solvent molar mass',[],mul(0.5,78,'0.5','First numerator product')),
            step('Multiply by pure-solvent pressure',[],mul(39,0.850,'0.850','Complete numerator')),
            step('Multiply solvent mass by pressure lowering',[],mul(39,0.005,'0.005','Denominator')),
            step('Use the dilute molar-mass relation',[l[2]],q(33150,195,'33.15','After decimal scaling, molar mass in grams per mole'),extra=[r'Let $s=w_1$, $d=\Delta p_1$, $w=w_2$, $m=M_1$, $p=p_1^0$. From $Msd=wmp$, obtain $M=\dfrac{wmp}{sd}$.',{'eq':'Msd = wmp','solve':'M','in':'0.5','out':r'$M=\dfrac{wmp}{sd}$'}])]
    elif i=='example-1-7':
        ss=[step('Find glucose moles and molality',[l[0]],q(18,180,'18','Glucose amount')),
            step('Find boiling elevation',[l[1]],mul(0.52,0.1,'0.1','Boiling elevation in kelvin')),
            step('Add elevation to pure-water boiling temperature',[l[2]])]
    elif i=='example-1-8':
        ss=[step('Find the temperature elevation',[l[0]]),
            step('Isolate molar mass',[l[1]],extra=[r'Write $D=\Delta T_b$, $k=K_b$, $w=w_2$, $s=w_1$. From $DMs=1000kw$, obtain $M=\dfrac{1000kw}{Ds}$.',{'eq':'DMs = 1000kw','solve':'M','in':'1000','out':r'$M=\dfrac{1000kw}{Ds}$'}]),
            step('Convert the constant’s gram scale',[],mul(2.53,1000,'2.53','First numerator product')),
            step('Include the solute mass',[],mul(2530,1.80,'1.80','Complete numerator')),
            step('Multiply elevation by solvent mass',[],mul(0.88,90,'90','Denominator')),
            step('Substitute the values',[l[2]],q(45540,792,'4554','Scaled substituted ratio in grams per mole'))]
    elif i=='example-1-9':
        ss=[step('Convert glycol mass to moles',[l[0]],q(45,62,'45','Glycol amount before source rounding')),
            step('Convert water mass to kilograms',[],q(600,1000,'600','Solvent mass in kilograms')),
            step('Divide rounded moles by water kilograms',[l[1]],q(73,60,'0.73','Molality before rounding to 1.2')),
            step('Calculate freezing depression',[l[2]],mul(1.86,1.2,'1.2','Depression before rounding to 2.2 K')),
            step('Subtract the source-rounded depression',[l[3]])]
    elif i=='example-1-10':
        ss=[step('Isolate solute molar mass',[l[0]],extra=[r'Let $D=\Delta T_f$, $k=K_f$, $w=w_2$, $s=w_1$. Then $DMs=1000kw$, so $M=\dfrac{1000kw}{Ds}$.',{'eq':'DMs = 1000kw','solve':'M','in':'1000','out':r'$M=\dfrac{1000kw}{Ds}$'}]),
            step('Include the gram-to-kilogram scale',[],mul(5.12,1000,'5.12','Numerator for one gram of solute')),
            step('Multiply freezing depression by solvent mass',[],mul(0.40,50,'50','Denominator')),
            step('Evaluate the substituted ratio',[l[1]],q(5120,20,'5120','Molar mass in grams per mole'))]
    elif i=='example-1-11':
        ss=[step('Convert solution volume',[l[0]],q(200,1000,'200','Solution volume in litres')),
            step('Rearrange the osmotic-pressure relation',[l[1]],extra=[r'Use $p=\Pi$, $v=V$, $w=w_2$, $r=R$, $t=T$. From $Mpv=wrt$, obtain $M=\dfrac{wrt}{pv}$.',{'eq':'Mpv = wrt','solve':'M','in':'1.26','out':r'$M=\dfrac{wrt}{pv}$'}]),
            step('Multiply protein mass by gas constant',[],mul(126,83,'126','Product of the scaled mass and gas constant'),extra=[r'Scale $1.26$ to $126$ and $0.083$ to $83$; restore the factor $10^{-5}$ after multiplying.']),
            step('Include absolute temperature',[],mul(10458,300,'300','Scaled numerator product'),extra=[r'Restore $10^{-5}$: $3137400\times10^{-5}=31.374$.']),
            step('Multiply pressure mantissa by volume',[],mul(2.57,0.200,'2.57','Denominator mantissa'),extra=[r'$2.57\times10^{-3}\times0.200=0.514\times10^{-3}$.']),
            step('Evaluate with the printed constants',[l[2]],q(31374,514,'31.374','The mantissa quotient; multiply by one thousand for grams per mole'),extra=[r'$M_2=\dfrac{31374}{514}\times1000\,\mathrm{g\,mol^{-1}}$.']),
            step('Retain the stated source result and its precision',[l[3]])]
    elif i=='kcl-dissociation':
        ss=[step('Count particles after complete dissociation',[l[0]]),
            step('Calculate boiling elevation',[l[1]],mul(2,0.52,'2','Elevation in kelvin')),
            step('Infer apparent molar mass if dissociation is ignored',[l[2]],q(745,20,'74.5','Apparent molar mass in grams per mole'))]
    elif i=='example-1-12':
        ss=[step('Scale the freezing constant',[],mul(4.9,1000,'4.9','First numerator product')),
            step('Include the solute mass',[],mul(4900,2,'2','Complete numerator')),
            step('Multiply solvent mass by freezing depression',[],mul(25,1.62,'25','Denominator')),
            step('Calculate apparent molar mass',[l[0]],q(980000,4050,'9800','Apparent molar mass in grams per mole')),
            step('Calculate the van’t Hoff factor',[l[1]],q(12200,24198,'122','Factor from the retained rounded molar mass')),
            step('Count monomer and dimer particles',[l[2],l[3]]),
            step('Solve for associated fraction',[l[4]],mul(2,0.496,'0.496','Associated fraction'),extra=[r'$1-0.504=0.496$. Multiply $i=1-\alpha/2$ by two to get $2i=2-\alpha$. With $a=\alpha$, $a=2-2i$.',{'eq':'2i = 2 - a','solve':'a','in':'2','out':'$a=2-2i$'}])]
    elif i=='example-1-13':
        ss=[step('Find acid mass',[l[0]],mul(1.06,0.6,'0.6','Acid mass in grams')),
            step('Convert acid mass to moles',[],q(636,60000,'0.636','Acid amount')),
            step('Use one kilogram of solvent',[l[1]]),
            step('Calculate the nonelectrolyte depression',[l[2]],mul(186,106,'106','Product of the scaled factors'),extra=[r'Scale $1.86$ to $186$ and $0.0106$ to $106$; $19716\times10^{-6}=0.019716$ K before rounding.']),
            step('Compare observed and calculated depression',[l[3]],q(205,197,'0.0205','Van’t Hoff factor')),
            step('Count particles and isolate dissociated fraction',[l[4],l[5]],extra=[r'With $a=\alpha$, $i=1+a$ gives $a=i-1$.',{'eq':'i = 1 + a','solve':'a','in':'1','out':'$a=i-1$'}]),
            step('Calculate the dissociation-constant numerator',[l[6]],mul(41,41,'41','Square of the scaled dissociated fraction'),mul(106,1681,'106','Scaled numerator product'),extra=[r'Scale $0.041$ to $41$ and $0.0106$ to $106$; restore $10^{-10}$ after the products. $0.0106\times(0.041)^2=\dfrac{178186}{10^{10}}$.']),
            step('Divide by the undissociated fraction',[],q(178186,959,'0.959','Mantissa quotient before its power-of-ten scale'),extra=[r'$1-0.041=0.959$ and $K_a=\dfrac{178186}{959}\times10^{-7}\approx1.86\times10^{-5}$.'])]
    else:
        raise ValueError('Unmapped example '+i)
    n=14 if i=='oxygen-ppm' else 15 if i=='kcl-dissociation' else int(i.split('-')[-1])
    ex={'title':i.replace('-',' ').title(),'problem':problem,'ask':{'oxygen-ppm':'Find the oxygen concentration in mass ppm.','kcl-dissociation':'Find particle amount, boiling elevation and apparent molar mass.', 'example-1-1':'Find both mole fractions.','example-1-2':'Find molarity.','example-1-3':'Find molality.','example-1-4':'Find the amount of dissolved nitrogen.','example-1-5':'Find total vapour pressure and vapour composition.','example-1-6':'Find solute molar mass.','example-1-7':'Find the solution boiling point.','example-1-8':'Find solute molar mass.','example-1-9':'Find the freezing point.','example-1-10':'Find solute molar mass.','example-1-11':'Find protein molar mass.','example-1-12':'Find the fraction of benzoic acid molecules associated.','example-1-13':'Find the van’t Hoff factor, dissociated fraction and acid dissociation constant.'}[i], 'steps':ss,'model':[lines[-1]]}
    b=solved_example(i,chapter,'SOLN',n,ex,level)
    if c:b['concepts']=c
    return b
