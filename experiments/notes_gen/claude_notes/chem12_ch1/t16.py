from author import *

REL=[
 D('colligative','Colligative properties','Colligative properties depend on the number of dissolved particles relative to the amount of solvent, rather than on the chemical identity of the solute.',quick='Colligative properties depend on dissolved particle number relative to solvent amount.'),
 L('four-properties',['Relative lowering of vapour pressure.','Depression of freezing point.','Elevation of boiling point.','Osmotic pressure.'],title='The four colligative properties'),
 P('relative-start',r'For a binary solution with a nonvolatile solute, only the solvent contributes vapour pressure. Raoult’s law gives $p_1=x_1p_1^0$. The difference between pure-solvent and solution pressures is the lowering $\Delta p_1=p_1^0-p_1$.'),
 DER('relative-derivation','Relative lowering of vapour pressure','Use the solvent label 1 and solute label 2.',[
 (r'\Delta p_1=p_1^0-p_1=p_1^0(1-x_1)','Substitute Raoult’s law for solution pressure.'),
 (r'\Delta p_1=p_1^0x_2','In a binary solution, the mole fractions sum to one.'),
 (r'\frac{p_1^0-p_1}{p_1^0}=x_2=\frac{n_2}{n_1+n_2}','Divide by the pure-solvent pressure and express mole fraction using moles.')],
 r'\frac{p_1^0-p_1}{p_1^0}=x_2','For a binary nonvolatile-solute solution, relative pressure lowering equals solute mole fraction.'),
 P('multiple-solutes','With several nonvolatile solutes, the sum of their mole fractions gives the relative lowering. The particle amounts add because all of these solutes reduce the solvent fraction.'),
 DER('relative-mass','Molar mass from dilute vapour-pressure lowering',r'Let $w_1,w_2$ be solvent and solute masses; $M_1,M_2$ their molar masses. Assume $n_2\ll n_1$.',[
 (r'\frac{n_2}{n_1+n_2}\approx\frac{n_2}{n_1}','Neglect solute moles only for a dilute solution.'),
 (r'\frac{p_1^0-p_1}{p_1^0}\approx\frac{w_2/M_2}{w_1/M_1}=\frac{w_2M_1}{M_2w_1}','Replace each mole amount by mass divided by molar mass.'),
 (r'M_2\approx\frac{w_2M_1p_1^0}{w_1(p_1^0-p_1)}','Rearrange to obtain solute molar mass.')],
 r'M_2\approx\frac{w_2M_1p_1^0}{w_1\Delta p_1}','Use the dilute approximation only when solute moles are much smaller than solvent moles.'),
 EX('example-1-6',r'Example 1.6: 0.5 g nonvolatile nonelectrolyte in 39.0 g benzene lowers vapour pressure from 0.850 to 0.845 bar. Benzene molar mass is $78\,\mathrm{g\,mol^{-1}}$. Find solute molar mass using the dilute relation.',[
 r'$\Delta p_1=0.850-0.845=0.005\,\mathrm{bar}$.',r'$(p_1^0-p_1)/p_1^0=0.005/0.850=0.00588$.',r'$M_2=0.5(78)(0.850)/[39.0(0.005)]=170\,\mathrm{g\,mol^{-1}}$.']),
 T('exact-dilute',['Relation','Expression','Condition'],[
 ['Exact mole fraction','$n_2/(n_1+n_2)$','Binary solution obeying Raoult’s law'],['Dilute approximation','$n_2/n_1$',r'$n_2\ll n_1$'],['Mass form','$w_2M_1/(M_2w_1)$','Same dilute approximation']],title='Do not drop solute moles without the dilute assumption'),
 CHK('check-relative',[
 ('For a binary nonvolatile-solute solution obeying Raoult’s law, relative lowering equals',['Solvent mole fraction','Solute mass fraction','Solute mole fraction','Pure-solvent pressure'],2,'Subtracting $p_1=x_1p_1^0$ from $p_1^0$ gives the relative lowering $1-x_1=x_2$.'),
 ('When may $n_2/(n_1+n_2)$ be replaced by $n_2/n_1$?',[r'When $n_2\ll n_1$','Whenever the solute is a solid','Only when both liquids are volatile','When solute and solvent masses are equal'],0,'The solute mole amount must be negligible in the denominator.')],
 ('Derive the relative lowering and its dilute molar-mass relation.', ['Start from $p_1=x_1p_1^0$ and subtract from pure-solvent pressure.','Divide by $p_1^0$ to obtain $x_2=n_2/(n_1+n_2)$.','For a dilute solution, replace the denominator by $n_1$.','Use $n=w/M$ to relate lowering to solute molar mass.']))
]
BOIL=[
 D('boiling-definition','Elevation of boiling point','The elevation of boiling point is the boiling temperature of the solution minus that of the pure solvent at the same external pressure.',latex=r'\Delta T_b=T_b-T_b^0',quick='Boiling elevation is $T_b-T_b^0$ at the same external pressure.'),
 P('boiling-reason','A liquid boils when its vapour pressure reaches external pressure. Pure water reaches 1.013 bar at 373.15 K. The {{chem12-01-fig-1-7.solution|solution vapour pressure}} is lower than the {{chem12-01-fig-1-7.solvent|pure-solvent vapour pressure}} at the same temperature, so more heating is needed. The resulting {{chem12-01-fig-1-7.delta|boiling-point elevation}} is positive.'),
 F('1.6',0,'Slide molality and compare the boiling temperatures where each vapour-pressure curve reaches one atmosphere. Tap water, benzene or cyclohexane to compare solvent constants.'),
 FX('boiling-law','Molal boiling-point elevation',r'\Delta T_b=K_bm','For dilute solutions, boiling elevation is proportional to molality.',where=[('$K_b$',r'Molal elevation or ebullioscopic constant, in $\mathrm{K\,kg\,mol^{-1}}$'),('$m$',r'Molality in $\mathrm{mol\,kg^{-1}}$')]),
 DER('boiling-molar-mass','Molar mass from boiling elevation','Use solute mass $w_2$ and solvent mass $w_1$, both in grams.',[
 (r'm=\frac{w_2/M_2}{w_1/1000}=\frac{1000w_2}{M_2w_1}','Convert solvent mass from grams to kilograms.'),
 (r'\Delta T_b=\frac{1000K_bw_2}{M_2w_1}','Substitute molality into the elevation relation.'),
 (r'M_2=\frac{1000K_bw_2}{\Delta T_bw_1}','Rearrange for solute molar mass.')],
 r'M_2=\frac{1000K_bw_2}{\Delta T_bw_1}','The factor 1000 converts solvent grams to kilograms.'),
 EX('example-1-7',r'Example 1.7: 18 g glucose of molar mass $180\,\mathrm{g\,mol^{-1}}$ dissolves in one kilogram of water. Use $K_b=0.52\,\mathrm{K\,kg\,mol^{-1}}$ and a pure-water boiling point of 373.15 K at 1.013 bar.',[
 r'$n=18/180=0.1\,\mathrm{mol}$ and $m=0.1/1=0.1\,\mathrm{mol\,kg^{-1}}$.',r'$\Delta T_b=0.52(0.1)=0.052\,\mathrm K$.',r'$T_b=373.15+0.052=373.202\,\mathrm K$.']),
 EX('example-1-8',r'Example 1.8: 1.80 g nonvolatile solute in 90 g benzene raises boiling temperature from 353.23 to 354.11 K. Use $K_b=2.53\,\mathrm{K\,kg\,mol^{-1}}$.',[
 r'$\Delta T_b=354.11-353.23=0.88\,\mathrm K$.',r'$M_2=1000K_bw_2/(\Delta T_bw_1)$.',r'$M_2=1000(2.53)(1.80)/(0.88\times90)=57.5\approx58\,\mathrm{g\,mol^{-1}}$.']),
 L('boiling-method',['Keep external pressure the same for pure-solvent and solution boiling temperatures.','Find the positive difference $T_b-T_b^0$.','Use the solvent’s $K_b$ and molality; if determining molar mass, use solvent mass in the denominator.'],style='number',title='Use boiling elevation correctly'),
 CHK('check-boiling',[
 ('Why does a nonvolatile solute raise boiling temperature?',['It raises vapour pressure at each temperature','It makes the external pressure vanish','It changes solvent mass into volume','It lowers vapour pressure, requiring more heating to reach external pressure'],3,'Boiling requires vapour pressure to equal external pressure.'),
 ('Which mass enters the denominator in the gram-mass boiling relation?',['Total solution mass','Solvent mass','Solute mass only','Mass of the vapour'],1,'Molality is defined using kilograms of solvent.')],
 ('Explain boiling-point elevation and how it gives molar mass.', ['Boiling occurs when vapour pressure equals external pressure.','A nonvolatile solute lowers vapour pressure, so the solution boils at a higher temperature.',r'For dilute solutions, $\Delta T_b=K_bm$.',r'Substituting gram masses into molality gives $M_2=1000K_bw_2/(\Delta T_bw_1)$.']))
]
FREEZE=[
 D('freezing-definition','Depression of freezing point','The depression of freezing point is the freezing temperature of the pure solvent minus that of the solution.',latex=r'\Delta T_f=T_f^0-T_f',quick='Freezing depression is $T_f^0-T_f$, a positive temperature difference.'),
 P('freezing-reason','Freezing occurs when solid and liquid solvent are in dynamic equilibrium, equivalently when their vapour pressures match. The {{chem12-01-fig-1-8.solution|solution’s liquid-phase vapour pressure}} is below the {{chem12-01-fig-1-8.solvent|pure liquid solvent’s vapour pressure}}. Its intersection with the solid-solvent pressure therefore occurs at a lower temperature. The {{chem12-01-fig-1-8.delta|freezing-point depression}} measures this fall.'),
 F('1.6',1,'Slide molality. Follow the lower-temperature intersection with the solid-solvent pressure and compare the freezing depression for different solvents.'),
 FX('freezing-law','Molal freezing-point depression',r'\Delta T_f=K_fm','For dilute ideal solutions, freezing depression is proportional to molality.',where=[('$K_f$',r'Molal freezing-point-depression or cryoscopic constant, in $\mathrm{K\,kg\,mol^{-1}}$')]),
 DER('freezing-molar-mass','Molar mass from freezing depression','Use gram masses $w_2$ for solute and $w_1$ for solvent.',[
 (r'\Delta T_f=K_f\frac{1000w_2}{M_2w_1}','Substitute the gram-mass expression for molality.'),
 (r'M_2=\frac{1000K_fw_2}{\Delta T_fw_1}','Rearrange to obtain solute molar mass.')],
 r'M_2=\frac{1000K_fw_2}{\Delta T_fw_1}','Use the positive freezing depression and solvent mass.'),
 FX('solvent-constants','Solvent phase-change constants',r'K_f=\frac{RM_1(T_f^0)^2}{1000\Delta_{\rm fus}H},\qquad K_b=\frac{RM_1(T_b^0)^2}{1000\Delta_{\rm vap}H}','The constants depend on the solvent’s phase-change temperatures, molar mass and enthalpies.',where=[('$R$','Gas constant in compatible units'),('$M_1$',r'Solvent molar mass in $\mathrm{g\,mol^{-1}}$'),('$T_f^0,T_b^0$','Pure-solvent freezing and boiling temperatures in K'),(r'$\Delta_{\rm fus}H,\Delta_{\rm vap}H$','Molar enthalpies of fusion and vaporisation')]),
 T('solvent-values',['Solvent','$T_b^0$ / K','$K_b$','$T_f^0$ / K','$K_f$'],[
 ['Water','373.15','0.52','273.0','1.86'],['Ethanol','351.5','1.20','155.7','1.99'],['Cyclohexane','353.74','2.79','279.55','20.00'],['Benzene','353.3','2.53','278.6','5.12'],['Chloroform','334.4','3.63','209.6','4.79'],['Carbon tetrachloride','350.0','5.03','250.5','31.8'],['Carbon disulfide','319.4','2.34','164.2','3.83'],['Diethyl ether','307.8','2.02','156.9','1.79'],['Acetic acid','391.1','2.93','290.0','3.90']],title='Solvent constants',caption=r'Both $K_b$ and $K_f$ have units $\mathrm{K\,kg\,mol^{-1}}$. Values retain the stated precision.'),
 EX('example-1-9',r'Example 1.9: 45 g ethylene glycol of molar mass $62\,\mathrm{g\,mol^{-1}}$ is mixed with 600 g water. Use $K_f=1.86\,\mathrm{K\,kg\,mol^{-1}}$ and pure-water freezing temperature 273.15 K.',[
 r'$n=45/62\approx0.73\,\mathrm{mol}$, retaining the stated rounding.',r'$m\approx0.73/0.600\approx1.2\,\mathrm{mol\,kg^{-1}}$.',r'$\Delta T_f\approx1.86(1.2)\approx2.2\,\mathrm K$.',r'$T_f\approx273.15-2.2=270.95\,\mathrm K$, using the rounded depression.']),
 EX('example-1-10',r'Example 1.10: 1.00 g nonelectrolyte in 50 g benzene gives 0.40 K freezing depression. Use $K_f=5.12\,\mathrm{K\,kg\,mol^{-1}}$.',[
 r'$M_2=1000K_fw_2/(\Delta T_fw_1)$.',r'$M_2=1000(5.12)(1.00)/(0.40\times50)=256\,\mathrm{g\,mol^{-1}}$.']),
 TRAP('temperature-sign','Using $T_f-T_f^0$ gives a negative freezing change and the wrong sign in the molar-mass formula. Freezing depression is $T_f^0-T_f$; boiling elevation is $T_b-T_b^0$. Both defined magnitudes are positive.',quick='Freezing: pure minus solution. Boiling: solution minus pure.'),
 CHK('check-freezing',[
 ('Why does freezing occur at a lower temperature after adding a nonvolatile solute?',['Solid and liquid can no longer equilibrate','The solid must become volatile','The lower solution vapour pressure meets the solid pressure at a lower temperature','The solution vapour pressure rises'],2,'The equilibrium pressure match shifts to a lower temperature.'),
 ('Which expression gives a positive freezing depression?',['$T_f^0-T_f$','$T_f-T_f^0$','$T_f+T_f^0$','$T_b-T_f$'],0,'The pure solvent freezes at a higher temperature than the solution under the stated conditions.')],
 ('Explain freezing-point depression and its use for molar mass.', ['Freezing requires solid–liquid equilibrium and equal vapour pressures.','A nonvolatile solute lowers the liquid-solvent vapour pressure and shifts the equality to a lower temperature.','Define the positive depression as $T_f^0-T_f$.',r'Use $\Delta T_f=K_fm$ and the solvent mass to calculate solute molar mass.']))
]
OSMOSIS=[
 D('osmosis-definition','Osmosis','Osmosis is the flow of solvent through a semipermeable membrane from pure solvent or a more dilute solution toward a more concentrated solution, until equilibrium is reached.',quick='Osmosis moves solvent through a semipermeable membrane toward the more concentrated solution.'),
 P('thistle-experiment',r'A {{chem12-01-fig-1-9.membrane|semipermeable membrane}} passes solvent while hindering solute. Natural animal or plant membranes and synthetic cellophane can have this property through microscopic pores. The {{chem12-01-fig-1-9.flow|solvent flow}} enters the {{chem12-01-fig-1-9.solution|solution in the thistle funnel}} and raises the {{chem12-01-fig-1-9.column|solution column}}. At equilibrium its hydrostatic pressure balances the osmotic tendency: $\Pi=h\rho g$, where $h$ is column height, $\rho$ is density and $g$ is gravitational acceleration.'),
 F('1.6',2,'Press Play. Follow solvent entering through the membrane and the rising solution column until its hydrostatic pressure balances osmotic pressure.'),
 D('osmotic-pressure','Osmotic pressure','Osmotic pressure is the excess pressure on a solution just sufficient to prevent solvent flow through a semipermeable membrane into that solution.',quick='Osmotic pressure is the excess pressure on solution that just stops osmosis.'),
 P('counterpressure',r'Across a {{chem12-01-fig-1-10.membrane|semipermeable membrane}}, {{chem12-01-fig-1-10.solvent|pure solvent}} enters the {{chem12-01-fig-1-10.solution|solution}} when there is insufficient opposing pressure. Applying excess pressure equal to $\Pi$ on the solution side stops the net {{chem12-01-fig-1-10.flow|solvent flow}}. The pressure is applied to the solution side because it opposes solvent entry there.'),
 F('1.6',3,r'Slide the extra pressure on the solution side and press Play. Below $\Pi$, solvent enters solution; at $\Pi$, net flow stops; above $\Pi$, flow reverses.'),
 FX('osmotic-law','Dilute-solution osmotic pressure',r'\Pi=CRT=\frac{n_2RT}{V}','Osmotic pressure measures dissolved particle concentration.',where=[('$C$','Solute molar concentration'),('$n_2$','Solute mole amount'),('$V$','Solution volume'),('$T$','Absolute temperature'),('$R$','Gas constant in units compatible with pressure and volume')]),
 DER('osmotic-mass','Molar mass from osmotic pressure','Use solute mass $w_2$ and solution volume $V$.',[
 (r'\Pi V=n_2RT=\frac{w_2RT}{M_2}','Replace solute moles by solute mass divided by molar mass.'),
 (r'M_2=\frac{w_2RT}{\Pi V}','Rearrange for molar mass using compatible units.')],
 r'M_2=\frac{w_2RT}{\Pi V}','Use solution volume and absolute temperature in compatible units.'),
 P('osmotic-advantages','Osmotic pressure is appreciable even in very dilute solutions and can be measured at room temperature. It is therefore particularly useful for proteins and polymers, including heat-sensitive biomolecules and poorly soluble polymers. Their molar masses can be determined without requiring large temperature changes.'),
 D('isotonic','Isotonic solutions','Isotonic solutions have equal osmotic pressure at the same temperature and show no net osmosis across a suitable membrane.',quick='Isotonic solutions have equal osmotic pressures at the same temperature.'),
 T('tonicity',['Medium relative to blood cells','Water movement','Effect'],[
 ['Isotonic comparison: 0.9% mass/volume $NaCl$','No net osmosis','No net osmotic size change'],['More concentrated saline: hypertonic','Water leaves cells','Cells shrink'],['Less concentrated saline: hypotonic','Water enters cells','Cells swell']],title='Tonicity and solvent movement'),
 EX('example-1-11',r'Example 1.11: 1.26 g protein forms 200 cubic centimetres of solution at 300 K. Osmotic pressure is $2.57\times10^{-3}$ bar; use $R=0.083\,\mathrm{L\,bar\,mol^{-1}\,K^{-1}}$. Find molar mass.',[
 r'$V=200\,\mathrm{cm^3}=0.200\,\mathrm L$.',r'$M_2=w_2RT/(\Pi V)$.',r'$M_2=1.26(0.083)(300)/[(2.57\times10^{-3})(0.200)]\approx61039\,\mathrm{g\,mol^{-1}}$.',r'The stated result is about $61022\,\mathrm{g\,mol^{-1}}$; both represent approximately $6.10\times10^4\,\mathrm{g\,mol^{-1}}$ at the given precision.']),
 L('osmosis-applications',[
 '**Brine and fruit:** pickled mangoes lose water in brine and shrivel.',
 '**Fresh water:** wilted flowers and limp carrots regain water; cells swell in a sufficiently dilute medium.',
 '**Water retention:** retained water can produce tissue puffiness, called edema; high salt intake is linked to water retention.',
 '**Plants:** root water uptake and transport through plants partly involve osmosis.',
 '**Preservation:** salt in meat and sugar in preserved fruit draw water from microbes and inhibit them.'],title='Consequences of osmosis'),
 TRAP('osmotic-pressure-trap','The pressure that just stops osmosis acts on the **solution** side. Hypertonic surroundings draw water out of cells; hypotonic surroundings draw water in. Reversing either direction gives the wrong prediction.',quick='Oppose solvent entry by applying pressure on the solution side.'),
 CHK('check-osmosis',[
 ('Where is the excess pressure applied to just stop osmosis?',['On pure solvent only','On the solution side','Only on the membrane edge','Equally as extra pressure on both sides'],1,'The excess solution-side pressure opposes solvent flow into solution.'),
 ('A cell in a hypertonic saline medium tends to',['Take in water and swell','Show no net water movement','Become a semipermeable membrane','Lose water and shrink'],3,'The more concentrated surrounding medium draws solvent out of the cell.')],
 ('Explain osmosis, osmotic pressure and its usefulness for molar-mass measurement.', ['A semipermeable membrane passes solvent while hindering solute.','Solvent tends to move toward the more concentrated solution.','The excess pressure on solution just sufficient to stop flow is osmotic pressure.',r'For dilute solutions, $\Pi=CRT$; appreciable pressure at room temperature permits measurement of large molar masses.']))
]
REVERSE=[
 D('reverse-definition','Reverse osmosis','Reverse osmosis is solvent flow from solution toward the pure-solvent side through a semipermeable membrane when the applied pressure on solution exceeds its osmotic pressure.',quick='Reverse osmosis requires solution-side pressure greater than osmotic pressure.'),
 P('reverse-mechanism',r'A {{chem12-01-fig-1-11.piston|piston}} applies pressure greater than $\Pi$ to the {{chem12-01-fig-1-11.solution|salt-water solution}}. Water is forced through the {{chem12-01-fig-1-11.membrane|semipermeable membrane}} toward the pure-water side. The reversed {{chem12-01-fig-1-11.flow|solvent flow}} supplies the fresh-water outlet while the salt water left behind becomes more concentrated.'),
 F('1.6',4,r'Press Play with applied pressure above $\Pi$ to force water toward the fresh-water outlet. Slide pressure below $\Pi$ and play again to compare the return of ordinary osmosis.'),
 P('purification','Reverse osmosis is used to **desalinate sea water**. Supported cellulose-acetate and other polymer membranes pass water while restricting dissolved ions and impurities. The required pressure can be high because it must exceed osmotic pressure.'),
 T('pressure-directions',['Excess pressure on solution','Net solvent behaviour'],[
 [r'Below $\Pi$','Ordinary osmosis toward solution'],[r'Equal to $\Pi$','Osmosis just prevented'],[r'Greater than $\Pi$','Reverse osmosis toward pure-solvent side']],title='Pressure determines the direction'),
 CHK('check-reverse',[
 ('Which condition produces reverse osmosis?',['No pressure on either side',r'Solution-side excess pressure below $\Pi$',r'Solution-side excess pressure above $\Pi$',r'Solution-side excess pressure equal to $\Pi$'],2,'Pressure greater than osmotic pressure reverses solvent flow.'),
 ('What does the desalination membrane pass preferentially?',['Water','Dissolved ions only','Salt particles only','All solution components equally'],0,'The membrane passes water while restricting dissolved ions and impurities.')],
 ('Explain reverse osmosis in sea-water purification.', ['Apply excess pressure greater than osmotic pressure to salt water.','This reverses the ordinary direction of solvent flow.','Water passes through a suitable membrane while dissolved ions and impurities are restricted.','Fresh water is collected and the remaining salt water becomes more concentrated.']))
]
NOTES=[topic('1.6',[REL,BOIL,FREEZE,OSMOSIS,REVERSE],[
 [('particle-number','Four colligative properties','colligative','Compare particle amount relative to the solvent.'),('relative','Relative pressure lowering','relative-derivation','Divide pressure lowering by the pure-solvent pressure.'),('dilute','Exact versus dilute mole fraction','relative-mass',r'Dropping solute moles requires $n_2\ll n_1$.')],
 [('reason','Why boiling temperature rises','boiling-reason','More heating is needed to reach the same external pressure.'),('law','Boiling elevation and molality','boiling-law','Use the solvent constant and molality.'),('mass','Molar mass from boiling elevation','boiling-molar-mass','Use solvent mass, with the correct gram-to-kilogram conversion.')],
 [('equilibrium','Freezing equilibrium','freezing-reason','Lower liquid vapour pressure shifts the solid–liquid match to a lower temperature.'),('mass','Molar mass from freezing depression','freezing-molar-mass','Use the positive depression $T_f^0-T_f$.'),('constants','Solvent constants','solvent-constants','Use kelvin and compatible phase-change enthalpy units.'),('calculation','Freezing calculation','example-1-10','Keep solvent grams in the denominator and include the factor 1000.')],
 [('flow','Semipermeable membrane and flow','thistle-experiment','The membrane passes solvent while hindering solute.'),('pressure','Pressure needed to stop osmosis','osmotic-pressure','Apply the excess pressure on the solution side.'),('mass','Molar mass from osmotic pressure','osmotic-mass','Use solution volume, absolute temperature and compatible units.'),('tonicity','Tonicity and water movement','tonicity','Hypertonic surroundings draw water out; hypotonic surroundings draw water in.')],
 [('threshold','Pressure threshold','reverse-definition','Applied excess pressure must be greater than osmotic pressure.'),('purification','Membrane water purification','purification','Water passes preferentially while ions and impurities are restricted.')]],
 ['Colligative properties depend on dissolved particle number relative to solvent amount.','For a binary nonvolatile-solute solution, $(p_1^0-p_1)/p_1^0=x_2$.',r'In the dilute limit, $x_2\approx n_2/n_1$.',r'Boiling elevation is $\Delta T_b=K_bm$; freezing depression is $\Delta T_f=K_fm$.','Both temperature differences are positive as defined.','Osmosis moves solvent through a semipermeable membrane toward a more concentrated solution.',r'Osmotic pressure obeys $\Pi=CRT$ for dilute solutions and enables molar-mass determination.',r'Reverse osmosis requires excess solution-side pressure greater than $\Pi$.'])]
