from author import *

LIQ=[
 P('volatile-equilibrium','Liquid solutions can contain gaseous, liquid or solid solutes; the solvent is generally volatile. Two volatile liquids in a closed vessel establish **liquid–vapour equilibrium**. Each liquid component contributes a partial pressure, and its contribution depends on its mole fraction in the liquid.'),
 D('raoult-law','Raoult’s law','At a fixed temperature, the partial vapour pressure of each component of a solution is equal to the vapour pressure of the pure component multiplied by its mole fraction in the liquid.',latex=r'p_i=x_ip_i^0',quick='Raoult’s law uses the component’s liquid-phase mole fraction.'),
 P('partial-total',r'The {{chem12-01-fig-1-3.p1|partial pressure of component 1}} is $p_1=x_1p_1^0$, and the {{chem12-01-fig-1-3.p2|partial pressure of component 2}} is $p_2=x_2p_2^0$. Dalton’s law gives the {{chem12-01-fig-1-3.total|total vapour pressure}} as $p_{\rm total}=p_1+p_2$. The pure-component pressures must be taken at the same temperature as the solution.'),
 F('1.4',0,'Slide $x_2$. Read each partial pressure and their sum. The pure-component values are 200 and 415 mmHg at 298 K for chloroform and dichloromethane.'),
 DER('total-derivation','Total pressure of a binary ideal solution','Use $x_1+x_2=1$ at fixed temperature.',[
 (r'p_{\rm total}=x_1p_1^0+x_2p_2^0','Add the two partial pressures.'),
 (r'p_{\rm total}=(1-x_2)p_1^0+x_2p_2^0','Replace the first liquid mole fraction by one minus the second.'),
 (r'p_{\rm total}=p_1^0+(p_2^0-p_1^0)x_2','Collect terms in the second mole fraction.')],
 r'p_{\rm total}=p_1^0+(p_2^0-p_1^0)x_2','Total vapour pressure varies linearly between the pure-component pressures.'),
 P('volatility','The total pressure lies between the two pure-liquid vapour pressures. It increases as the proportion of the more volatile component increases. A component with higher pure vapour pressure contributes more strongly to the vapour than its liquid mole fraction alone would suggest.'),
 FX('vapour-fractions','Vapour-phase composition',r'p_i=y_ip_{\rm total},\qquad y_i=\frac{p_i}{p_{\rm total}}','Use $x_i$ for liquid composition and $y_i$ for vapour composition.',where=[('$x_i$','Liquid mole fraction'),('$y_i$','Vapour mole fraction'),('$p_i$','Partial vapour pressure')]),
 EX('example-1-5',r'Example 1.5: mix 25.5 g chloroform and 40 g dichloromethane at 298 K. Pure vapour pressures are 200 and 415 mmHg; molar masses are 119.5 and $85\,\mathrm{g\,mol^{-1}}$. Find total pressure and vapour composition.',[
 r'$n_1=25.5/119.5\approx0.213\,\mathrm{mol}$ and $n_2=40/85\approx0.47\,\mathrm{mol}$.',
 r'$x_1=0.213/(0.213+0.47)\approx0.312$ and $x_2=0.688$.',
 r'$p_{\rm total}=200+(415-200)(0.688)=347.9\,\mathrm{mmHg}$.',
 r'$p_1=200(0.312)=62.4\,\mathrm{mmHg}$; $p_2=415(0.688)=285.5\,\mathrm{mmHg}$.',
 r'$y_1=62.4/347.9\approx0.18$ and $y_2=285.5/347.9\approx0.82$. The vapour is enriched in the more volatile dichloromethane.']),
 T('liquid-vapour',['Quantity','Liquid phase','Vapour phase'],[
 ['Composition symbol','$x_i$','$y_i$'],['Relation to partial pressure','$p_i=x_ip_i^0$',r'$p_i=y_ip_{\rm total}$'],['Chloroform fraction in Example 1.5','0.312','0.18'],['Dichloromethane fraction in Example 1.5','0.688','0.82']],title='Liquid and vapour compositions differ'),
 TRAP('phase-trap','Substituting the vapour mole fraction into $p_i=x_ip_i^0$ confuses two phases. Raoult’s law uses liquid mole fraction; Dalton’s law gives vapour mole fraction from partial pressure divided by total pressure.',quick=r'Liquid: $p_i=x_ip_i^0$; vapour: $p_i=y_ip_{\rm total}$.'),
 CHK('check-liquid',[
 ('Which fraction is used in Raoult’s law $p_i=x_ip_i^0$?',['The mass fraction in vapour','The liquid mole fraction','The vapour mole fraction','The solvent volume fraction'],1,'Raoult’s law relates a component’s partial pressure to its liquid mole fraction.'),
 ('Why is dichloromethane enriched in the vapour in Example 1.5?',['Its pure vapour pressure is lower','Its liquid fraction must be one','It contributes no vapour','Its pure vapour pressure is higher'],3,'Its pure vapour pressure is 415 mmHg, compared with 200 mmHg for chloroform.')],
 ('Derive total vapour pressure and explain how vapour composition is found.', ['Raoult’s law gives each partial pressure as liquid mole fraction times pure-component vapour pressure.','Dalton’s law adds the partial pressures.','Using $x_1=1-x_2$ gives a linear expression for total pressure.','Divide each partial pressure by total pressure to obtain its vapour mole fraction.']))
]
SPECIAL=[
 P('law-comparison','Henry’s law and Raoult’s law both make the partial pressure proportional to the dissolved component’s mole fraction at fixed temperature. Their proportionality constants are written differently.'),
 T('law-table',['Law','Pressure relation','Constant'],[
 ['Henry’s law','$p=K_Hx$','$K_H$'],['Raoult’s law','$p_i=x_ip_i^0$','Pure-component vapour pressure $p_i^0$']],title='The same mathematical form'),
 P('special-case','**Raoult’s law is a special case of Henry’s law** when the Henry’s-law constant equals the pure-component vapour pressure. Substituting $K_H=p_i^0$ into $p=K_Hx$ gives the Raoult form.'),
 CHK('check-special',[
 ('Raoult’s law has the Henry’s-law form when',['$K_H=0$','$K_H=x_i$','$K_H=p_i^0$',r'$K_H=p_{\rm total}$'],2,'The proportionality constant in Raoult’s law is the pure-component vapour pressure.'),
 ('What do both laws relate at fixed temperature?',['Partial pressure and dissolved mole fraction','Solute mass and solvent volume','Total pressure and solution mass','Temperature and molality'],0,'Both laws express proportionality between partial pressure and mole fraction.')],
 ('Explain Raoult’s law as a special case of Henry’s law.', ['Henry’s law is $p=K_Hx$.','Raoult’s law is $p_i=x_ip_i^0$.','Both are proportional relations at fixed temperature.','Setting $K_H=p_i^0$ makes the forms identical.']))
]
SOLID=[
 P('solid-liquid-examples','Solutions of solids in liquids include sodium chloride, glucose, urea or sucrose in water, and iodine or sulfur in carbon disulfide. In the nonvolatile-solute case, the solute contributes no vapour. Only the solvent contributes to the vapour pressure.'),
 P('surface-explanation','At fixed temperature, a {{chem12-01-fig-1-4.solvent|pure solvent}} establishes equilibrium with its {{chem12-01-fig-1-4.escaped|escaped solvent molecules in the vapour}}. Adding a {{chem12-01-fig-1-4.solute|nonvolatile solute}} reduces the {{chem12-01-fig-1-4.solvent|solvent’s escaping tendency}}: {{chem12-01-fig-1-4.solute|solute particles}} occupy some surface positions that would otherwise contain solvent molecules. Fewer {{chem12-01-fig-1-4.escaped|solvent molecules escape}}, so the equilibrium vapour pressure falls.'),
 F('1.4',1,'Press Play. Compare solvent molecules escaping from a pure solvent with the reduced escape from a solution whose surface also contains nonvolatile solute particles.'),
 P('particle-number','Vapour-pressure lowering depends on the quantity of solute particles rather than their chemical identity. Equal moles of urea or sucrose in equal amounts of water produce similar lowering. This dependence on particle number leads to colligative properties.'),
 FX('solvent-law','Vapour pressure with a nonvolatile solute',r'p_1=x_1p_1^0','Only solvent contributes vapour when the solute is nonvolatile.'),
 P('solvent-line','The {{chem12-01-fig-1-5.solvent|solvent partial pressure}} is proportional to solvent mole fraction. The {{chem12-01-fig-1-5.marker|composition–pressure pair}} gives $p_1=x_1p_1^0$ at the selected $x_1$. The {{chem12-01-fig-1-5.solvent|solvent pressure}} is zero at $x_1=0$ and equals $p_1^0$ at $x_1=1$. In the nonvolatile-solute case the solute partial pressure is zero, so total pressure equals solvent pressure.'),
 F('1.4',2,'Slide $x_1$: the marker moves along the solvent-pressure line from zero to the pure-solvent pressure. Only solvent contributes vapour.'),
 L('nonvolatile-steps',['The {{chem12-01-fig-1-4.solute|nonvolatile solute}} contributes no vapour.','The {{chem12-01-fig-1-4.solvent|solvent}} mole fraction is reduced.','The {{chem12-01-fig-1-5.marker|solvent pressure at the selected composition}} is $x_1p_1^0$, below the pure-solvent value.'],style='number',title='Why vapour pressure is lowered'),
 CHK('check-nonvolatile',[
 ('For a binary solution with a nonvolatile solute, what contributes to vapour pressure?',['Only solute','Equal contributions from both components','Neither component','Only solvent'],3,'The nonvolatile solute contributes no vapour; pressure is $p_1=x_1p_1^0$.'),
 ('Equal moles of urea and sucrose in separate equal water amounts produce similar lowering because',['Their molecular identities are identical','The dissolved particle amounts are equal','Their masses must be equal','Their pure vapour pressures are equal'],1,'The lowering depends on particle quantity rather than solute identity.')],
 ('Explain why a nonvolatile solute lowers solvent vapour pressure.', ['The nonvolatile solute does not contribute vapour.','Its presence reduces solvent escaping tendency.','Solvent pressure follows $p_1=x_1p_1^0$.','The lowering depends on dissolved particle amount rather than chemical identity.']))
]
NOTES=[topic('1.4',[LIQ,SPECIAL,SOLID],[
 [('partial','Partial and total vapour pressures','partial-total','Apply Raoult’s law separately, then add partial pressures.'),('composition','Liquid versus vapour composition','vapour-fractions','Use liquid mole fractions in Raoult’s law and vapour fractions in Dalton’s law.'),('calculation','Binary mixture calculation','example-1-5','Convert masses to moles before calculating liquid composition.')],
 [('forms','Common pressure–composition form','law-table','Both laws are proportional relations at fixed temperature.'),('constant','Special-case constant','special-case','Raoult’s law has $K_H=p_i^0$.')],
 [('nonvolatility','Only solvent contributes vapour','solvent-law','Set solute vapour contribution to zero for a nonvolatile solute.'),('lowering','Solvent escape and pressure lowering','surface-explanation','Adding solute reduces solvent escaping tendency.'),('number','Particle quantity rather than identity','particle-number','Compare equal moles in equal solvent amounts, not equal masses.')]],
 ['For each volatile component, $p_i=x_ip_i^0$ at fixed temperature.','Total vapour pressure is the sum of component partial pressures.','A binary ideal solution has total pressure linear in liquid composition.',r'Vapour fractions follow $y_i=p_i/p_{\rm total}$.','The more volatile component is enriched in the vapour.','Raoult’s law is the Henry’s-law case $K_H=p_i^0$.','A nonvolatile solute lowers solvent vapour pressure; only solvent contributes vapour.','Pressure lowering depends on dissolved particle amount rather than solute identity.'])]
