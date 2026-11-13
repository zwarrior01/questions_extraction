# Executed by write_drafts.py in the authoring helper context.
import copy

def add(code,name,form,nature,difficulty):
 if code in V:return
 levelcode=code.split('.')[0]
 level=next(l for m in tree['models'] for l in m['levels'] if l['code']==levelcode)
 v=copy.deepcopy(level['variants'][0]);v.update(code=code,name=name,form=form,nature=nature,difficulty=difficulty,role='challenge' if difficulty>=4 else 'practice',refs=[],figure=False,figure_idea=None)
 level['variants'].append(v);V[code]=v
for row in [
 ('A1.4','Heat and temperature','Distinguish temperature from thermal energy and energy transfer','concept',1),
 ('A2.4','Volume and density scaling','Infer volume or density change from measured linear strain','numerical',2),
 ('A3.4','Tape correction','Find actual length from a contracted or expanded measuring tape','numerical',3),
 ('A4.4','Free expansion and modulus','Distinguish stress-free expansion from constraints and temperature dependence of elasticity','concept',2),
 ('A5.4','Two apparent coefficients','Eliminate liquid expansion to infer a vessel linear expansion coefficient','numerical',3),
 ('B1.4','Gas heat capacities','Distinguish specific and molar capacities; use Mayer relation for ideal gas','concept',3),
 ('B2.4','Collision heat after recoil','Subtract final translational kinetic energy using momentum conservation before fusion','numerical',5),
 ('B3.4','Calorimeter construction','Select low-capacity conducting inner vessel and insulating outer jacket','concept',1),
 ('B4.4','Steam–ice phase endpoint','Test latent-energy budgets to establish final phase coexistence','concept',4),
 ('B5.4','Heating curve stages','Identify solid warming, fusion, liquid warming and boiling on a supplied graph','graph',2),
 ('C1.4','Steady temperature profile','Interpolate temperature along a uniform side-insulated rod','numerical',2),
 ('C2.4','Series equivalent conductivity','Equal-area serial layers; harmonic mean and total length','concept',3),
 ('C3.4','Steady current conservation','Separate constant heat current from varying temperature gradient in nonuniform conductor','concept',3),
 ('C4.4','Temperature-dependent conductivity','Integrate Fourier law with conductivity proportional to temperature; infer profile','concept',5),
 ('D1.4','Kirchhoff and surface finish','Use equilibrium absorptivity–emissivity equality and distinguish good reflectors','concept',2),
 ('D2.4','Radiation constant dimensions','Determine units of Stefan constant from power per area and temperature','concept',1),
 ('D3.4','Concentric radiating shells','Balance inner–outer exchange and outer radiation into cold space','concept',5),
 ('E1.4','Wien wavelength ratio','Infer a new peak wavelength after a change of absolute temperature','numerical',2),
 ('E2.4','Mean-temperature cooling','Use explicitly requested average-excess approximation for short intervals','numerical',3),
 ('E3.4','Thin-shell cooling','Compare surface area and heat capacity for thin shells at fixed wall thickness','concept',4),
]:add(*row)

c('A1.4','A small metal bead and a large water bath have reached thermal equilibrium. Which statement must be true, regardless of their masses and materials?',
 ['Their temperatures are equal','Their internal energies are equal','They contain equal amounts of heat','Their specific heat capacities are equal'],
 ['Thermal equilibrium means no net heat transfer caused by a temperature difference.','The criterion is equal temperature; total energy and heat capacity depend on material and amount.','Their temperatures are equal.'],
 ['Equal temperatures do not require equal internal energies.','Heat denotes energy in transfer, not a stored amount in a body.','Specific heat is a material property and need not match.'],'Thermal equilibrium fixes temperature, not total thermal energy.')
n('A2.4','A uniform isotropic solid expands freely. Its length increases by 0.030%. To first order, the magnitude of the fractional decrease in its mass density is',
 [('strain',.030,'%','0.030%')],[('fraction','','fraction=3*strain','isotropic expansion')],('',''),['fraction','strain','2*strain','strain/3'],
 ['Density responds to volume expansion rather than just one length change.','The factor two describes area expansion.','The volume strain is three times, not one-third, the linear strain.'],
 ['Mass is unchanged, so Δρ/ρ ≈ −ΔV/V.','For isotropic expansion, volume strain is three times the measured linear strain.','The magnitude of the fractional density decrease is {answer}.'],'A fractional change is dimensionless; a percentage must first be divided by one hundred.')
n('A3.4','A metal tape is calibrated at 30 °C and used at 10 °C. It reads 2.00 m for a rigid object. With α = 2.0 × 10⁻⁵ K⁻¹, the magnitude of the length overestimate is',
 [('caltemp',30,'°C','30 °C'),('usetemp',10,'°C','10 °C'),('reading',2.00,'m','2.00 m'),('alpha',2e-5,'K^-1','2.0 × 10⁻⁵ K⁻¹')],[('error','m','error=reading*alpha*(caltemp-usetemp)','tape correction')],('m','m'),['error','error/2','2*error','error/10'],
 ['The correction uses the full measured length.','There is no area-expansion factor in a length measurement.','This is a factor-ten error in applying the expansion coefficient.'],
 ['A cooled tape has shorter divisions, so it reports too large a length.','The actual length is L_read[1 + α(T_use − T_cal)].','The reading exceeds the true length by {answer}.'],'A contracted measuring scale overestimates a fixed length.')
c('A4.4','A uniform rod rests freely on a frictionless surface and is heated uniformly. Which claim about the rod is incorrect?',
 ['Its expansion necessarily produces axial compressive stress','Its length generally changes','It can expand without an axial constraint force','Its Young’s modulus may depend on temperature'],
 ['Uniform free expansion needs no axial reaction force.','Thermal stress appears when a constraint opposes the free thermal strain.','The claim that expansion necessarily produces axial compressive stress is incorrect.'],
 ['A freely heated rod generally increases in length.','A frictionless support permits unconstrained axial expansion.','Elastic moduli are material properties that may vary with temperature.'],'Free thermal expansion alone does not require axial stress.')
n('A5.4','A liquid has apparent volume expansion coefficients 4.6 × 10⁻⁴ K⁻¹ in vessel P and 4.9 × 10⁻⁴ K⁻¹ in vessel Q. If α_P = 2.0 × 10⁻⁵ K⁻¹, then α_Q is',
 [('bp',4.6e-4,'K^-1','4.6 × 10⁻⁴ K⁻¹'),('bq',4.9e-4,'K^-1','4.9 × 10⁻⁴ K⁻¹'),('ap',2e-5,'K^-1','2.0 × 10⁻⁵ K⁻¹')],[('aq','K^-1','bp+3*ap=bq+3*aq','apparent expansion')],('K^-1','K⁻¹'),['aq','3*aq','ap','aq/3'],
 ['The vessel’s volume expansion coefficient is three times its linear coefficient.','Different apparent coefficients require different vessel coefficients.','The conversion from volume to linear coefficient is made once.'],
 ['For an isotropic vessel, the liquid’s real coefficient is β_app + 3α_vessel.','Equate the real liquid coefficients in the two vessels.','The linear expansion coefficient of Q is {answer}.'],'The same liquid has the same real expansion coefficient in both vessels.')
c('B1.4','For an ideal gas: I. Molar C_p − C_v = R. II. Along an adiabatic path with changing temperature, heat capacity δQ/dT is zero. III. Specific heat per kilogram equals molar heat capacity multiplied by molar mass. Which statements are correct?',
 ['I and II only','II and III only','I and III only','I, II and III'],
 ['Mayer’s relation makes the difference of molar heat capacities equal to R.','Along an adiabatic path, δQ = 0; for nonzero dT this gives path heat capacity zero.','Specific heat per kilogram is molar heat capacity divided by molar mass, so III is false.','I and II only are correct.'],
 ['Multiplying by molar mass does not convert a molar quantity to a quantity per kilogram.','The adiabatic statement is also correct, while the mass-conversion statement is false.','The mass-conversion statement is false.'],'Heat capacity depends on the process; distinguish molar and mass-based units.')
items['B1.4']['nature']='statements';V['B1.4']['nature']='statements';V['B1.4']['form']='Compare molar and mass capacities and recognize zero path heat capacity for an adiabatic process'
n('B2.4','A 0.010 kg pellet at 0 °C embeds in 0.990 kg ice at 0 °C on a frictionless floor. Its initial speed is 100 m s⁻¹. Half the lost kinetic energy melts ice. With L = 3.3 × 10⁵ J kg⁻¹, the melted ice mass is',
 [('m',.010,'kg','0.010 kg'),('M',.990,'kg','0.990 kg'),('zero',0,'°C','0 °C'),('u',100,'m s^-1','100 m s⁻¹'),('fraction',.5,'','Half'),('latent',3.3e5,'J kg^-1','3.3 × 10⁵ J kg⁻¹')],[('v','m s^-1','(m+M)*v=m*u','momentum conservation'),('lost','J','lost=m*u^2/2-(m+M)*v^2/2','kinetic energy loss'),('melt','kg','melt*latent=fraction*lost','fusion')],('kg','kg'),['melt','2*melt','melt/2','melt*10'],
 ['Only half of the dissipated energy is assigned to melting.','The useful fraction has already been applied once.','This is a power-of-ten error in converting latent energy into mass.'],
 ['Momentum conservation determines the final speed of the combined system.','Subtract final translational kinetic energy from the initial kinetic energy.','Half of this loss supplies latent heat; the melted ice mass is {answer}.'],'Only dissipated kinetic energy becomes available for heating in an inelastic collision.')
c('B3.4','Which construction best suits a mixing calorimeter intended to reach a uniform measured temperature quickly while exchanging little energy with the room?',
 ['A thin conducting inner vessel inside an insulating jacket','A thick conducting vessel directly exposed to room air','An insulating inner vessel with a massive metal outer wall','A thin conducting vessel continuously clamped to a room-temperature heat sink'],
 ['The inner vessel should rapidly equilibrate with its contents while contributing a small heat capacity.','An insulating outer jacket reduces heat exchange with the surroundings.','A thin conducting inner vessel inside an insulating jacket meets both requirements.'],
 ['A massive exposed vessel absorbs more energy and loses more to the surroundings.','An insulating inner vessel delays thermal equilibration with its contents.','A heat sink promotes the very energy exchange that the calorimeter should suppress.'],'Good internal thermal contact and good external insulation serve different purposes.')
c('B4.4','Ice of mass 3m at 0 °C and steam of mass 2m at 100 °C mix in an insulated constant-pressure vessel at 1 atm. Take c_water = 4.2 kJ kg⁻¹ K⁻¹, L_f = 336 kJ kg⁻¹ and L_v = 2260 kJ kg⁻¹. The final state is',
 ['Water and steam at 100 °C','Only water below 100 °C','Ice and water at 0 °C','Only water at 100 °C'],
 ['Melting and warming the ice requires 3m(336 + 4.2 × 100) kJ, with m measured in kg.','Condensing all the steam could supply 2m × 2260 kJ, greater than the ice requires; only some steam condenses.','Some steam remains, in equilibrium with water at 100 °C.'],
 ['There is sufficient condensation energy to bring the liquid to the boiling point.','The large condensation energy is enough to melt all the ice.','Condensing all the steam would release more energy than the water can absorb while remaining liquid at this pressure.'],'Test phase endpoints before assuming that all the steam condenses.')
c('B5.4','A pure substance, initially solid, is heated at constant power and fixed pressure. The graph shows its temperature history. Which segment corresponds to melting?',
 ['BC','AB','CD','DE'],
 ['The first rising segment warms the solid.','The first plateau follows solid warming and absorbs latent heat of fusion.','Melting occurs along BC.'],
 ['AB has a rising temperature, so it represents solid warming.','CD is the liquid-warming segment after fusion.','DE is the later plateau, corresponding to boiling.'],'A phase change at fixed pressure appears as a constant-temperature interval.',graph(dict(label='t / min',min=0,max=7,ticks=1),dict(label='T / °C',min=0,max=120,ticks=20),[{'id':'heating','type':'points','data':[[0,20],[1,40],[3,40],[5,100],[6,100]],'color':'ink'},{'id':'AB','type':'line','from':[0,20],'to':[1,40]},{'id':'BC','type':'line','from':[1,40],'to':[3,40]},{'id':'CD','type':'line','from':[3,40],'to':[5,100]},{'id':'DE','type':'line','from':[5,100],'to':[6,100]},{'id':'A','type':'text','at':[.2,12],'text':'A'},{'id':'B','type':'text','at':[.8,50],'text':'B'},{'id':'C','type':'text','at':[3.1,31],'text':'C'},{'id':'D','type':'text','at':[4.8,111],'text':'D'},{'id':'E','type':'text','at':[6.2,108],'text':'E'}]))
n('C1.4','A uniform rod with insulated sides has ends at 420 K and 300 K. Its length is 0.80 m and conductivity is constant. The steady temperature 0.30 m from the hotter end is',
 [('hot',420,'K','420 K'),('cold',300,'K','300 K'),('length',.80,'m','0.80 m'),('x',.30,'m','0.30 m')],[('T','K','T=hot-(hot-cold)*x/length','linear temperature profile')],('K','K'),['T','cold+(hot-cold)*x/length','(hot+cold)/2','hot'],
 ['This measures the specified distance from the cold end.','The midpoint temperature applies at half the rod length.','The rod temperature falls continuously away from the hot reservoir.'],
 ['Steady current, constant conductivity and constant area give a uniform temperature gradient.','T(x) = T_hot − (T_hot − T_cold)x/L.','The temperature at the stated point is {answer}.'],'A uniform insulated rod has a linear steady temperature profile.')
c('C2.4','Slabs of thickness d and 2d and conductivities k and 4k are joined in series with equal cross-sectional areas. The equivalent conductivity of the full thickness is',
 ['k_eq = 2k','k_eq = 3k','k_eq = 5k/2','k_eq = 2k/3'],
 ['Add the slab resistances: R = d/(kA) + 2d/(4kA) = 3d/(2kA).','The equivalent slab has thickness 3d, so R = 3d/(k_eq A).','Equating resistances gives k_eq = 2k.'],
 ['An arithmetic thickness-weighted mean applies to neither this series resistance nor equal-area parallel slabs.','This averages the two conductivities while ignoring their series thicknesses.','This confuses a reciprocal resistance factor with conductivity.'],'Use the full combined length when defining equivalent conductivity.')
c('C3.4','A rod has varying cross-section, insulated sides and no internal heat sources. Its end temperatures are fixed. In steady state, which quantity must be independent of position?',
 ['Total heat current through a cross-section','Heat current per unit cross-sectional area','Temperature gradient','Temperature itself'],
 ['No element stores energy in the steady state, and none loses energy through its sides.','Energy entering an element per second equals energy leaving it per second.','The total heat current is independent of position.'],
 ['Heat flux is total current divided by the varying area.','Fourier’s law allows the gradient to vary when area varies.','Different end temperatures require a temperature variation along the rod.'],'Steady current conservation does not imply a uniform local heat flux.')
c('C4.4','A uniform-area rod has k(T) = aT, with T measured in kelvin and a constant. Its insulated sides lose no heat. Between fixed end temperatures, which quantity varies linearly with distance in steady state?',
 ['T²','T','ln(T)','1/T'],
 ['The constant heat current is H = −AaT dT/dx.','Thus d(T²)/dx = −2H/(Aa), a constant.','Temperature squared, T², varies linearly with distance.'],
 ['A linear T profile requires constant conductivity.','A logarithmic profile does not follow from conductivity proportional to T.','An inverse-temperature profile corresponds to a different conductivity dependence.'],'Integrate k(T)dT when conductivity depends on temperature.')
c('D1.4','At a fixed temperature and wavelength, which claim about opaque surfaces in thermal equilibrium is incorrect?',
 ['Better reflectors are necessarily better emitters','Better absorbers are better emitters','Emissivity equals absorptivity','Absorptivity plus reflectivity equals unity'],
 ['Kirchhoff’s law equates spectral emissivity and absorptivity at equilibrium.','For an opaque surface, increased reflection reduces absorption and therefore reduces emission at the same temperature.','The claim that better reflectors are necessarily better emitters is incorrect.'],
 ['This is the correct absorption–emission correspondence at the stated temperature and wavelength.','This equality is Kirchhoff’s law at thermal equilibrium.','An opaque surface has no transmission, so its absorption and reflection fractions sum to one.'],'Compare emission and absorption at the same temperature and wavelength.')
c('D2.4','The Stefan–Boltzmann constant relates a black body’s radiant emission per unit area to its absolute temperature. Its SI unit is',
 ['W m⁻² K⁻⁴','W m² K⁻⁴','J m⁻² K⁻⁴','W m⁻² K⁴'],
 ['Power per unit area has units W m⁻².','Divide these units by K⁴ to obtain the constant’s units.','The SI unit is W m⁻² K⁻⁴.'],
 ['Area belongs in the denominator of power per unit area.','Joules describe energy, whereas the law uses emitted power.','The fourth power of temperature belongs in the denominator of the constant’s unit.'],'Stefan’s constant converts a fourth-power temperature into radiant power per area.')
c('D3.4','Concentric thin black spherical shells have radii a and b (a < b). The inner shell is maintained at T. The outer shell radiates from its outside into space at 0 K. Its equilibrium temperature θ satisfies',
 ['θ⁴ = a²T⁴/(a² + b²)','θ⁴ = a²T⁴/b²','θ⁴ = b²T⁴/(a² + b²)','θ⁴ = a⁴T⁴/b⁴'],
 ['The inner shell’s net delivery is 4πa²σ(T⁴ − θ⁴), including radiation returned by the outer shell.','The outer surface loses 4πb²σθ⁴ to space.','Equating these currents gives θ⁴ = a²T⁴/(a² + b²).'],
 ['This neglects radiation returned to the inner shell by the outer shell.','This would make the outer shell too hot when b is much greater than a.','This uses a fourth power of the radius ratio rather than balancing spherical surface areas.'],'A radiative exchange balance includes the energy returned to the hotter object.')
n('E1.4','A black body has a peak emission wavelength of 720 nm at 4000 K. If its temperature rises to 6000 K, its new peak wavelength is',
 [('lam1',720,'nm','720 nm'),('t1',4000,'K','4000 K'),('t2',6000,'K','6000 K')],[('lam2','nm','lam2*t2=lam1*t1','Wien displacement law')],('nm','nm'),['lam2','lam1*t2/t1','lam1','lam2/2'],
 ['Peak wavelength decreases rather than increases with temperature.','The peak moves when temperature changes.','Wien’s law uses the stated temperature ratio without another factor two.'],
 ['The product of peak wavelength and absolute temperature is constant.','λ₂ = λ₁T₁/T₂.','The new peak wavelength is {answer}.'],'Hotter black bodies peak at shorter wavelengths.',mode='as_given')
n('E2.4','A liquid cools from 329 K to 327 K in 60 s in surroundings at 300 K. Using the mean-temperature approximation to Newton’s law, its time to cool from 315 K to 313 K is',
 [('a',329,'K','329 K'),('b',327,'K','327 K'),('time1',60,'s','60 s'),('room',300,'K','300 K'),('c',315,'K','315 K'),('d',313,'K','313 K')],[('time2','s','time2=time1*(c-d)/(a-b)*((a+b)/2-room)/((c+d)/2-room)','mean-temperature Newton cooling')],('s','s'),['time2','time1','time1/2','time2*2'],
 ['Equal temperature drops take different times because the mean excess changes.','The smaller temperature excess makes cooling slower, not faster.','The mean excess is halved, so the interval time doubles only once.'],
 ['Approximate each short-interval cooling rate by K times the mean temperature excess.','The mean excesses are 28 K and 14 K, while the temperature drops are equal.','The second cooling interval takes {answer}.'],'For equal small temperature falls, time is inversely proportional to mean excess temperature.')
c('E3.4','Two thin spherical shells have radii R and 2R, equal wall thickness, density, specific heat and emissivity. In vacuum at the same initial temperature and surroundings, how do their initial temperature-fall rates compare?',
 ['They are equal to leading order in wall thickness','The smaller shell cools twice as fast','The larger shell cools twice as fast','The smaller shell cools four times as fast'],
 ['For a thin shell, mass ≈ 4πR²tρ, so heat capacity scales as R².','Its external radiative heat loss also scales as R² at the same temperature and emissivity.','The area cancels against heat capacity; their temperature-fall rates are equal to leading order.'],
 ['Inverse-radius cooling applies to solid spheres, not equal-thickness thin shells.','The extra area is accompanied by the same factor in heat capacity.','This uses area alone and omits the shell’s increased mass.'],'At fixed shell thickness, both radiating area and heat capacity scale with radius squared.')

# Move reference assignments to the more specific newly separated forms.
move={
 'A1.4':['aakash:1','aakash:19'],
 'A2.4':['aakash:7','pyq_jee_main_pyq:1','pyq_jee_main_pyq:14','pyq_jee_main_pyq:17','pyq_jee_main_pyq:22'],
 'A3.4':['pyq_curated_anchors:3','aakash:15','aakash:51'],
 'A4.4':['aakash:10','pyq_jee_main_pyq:7','pyq_jee_main_pyq:16'],
 'A5.4':['aakash:12'],
 'B1.4':['aakash:54','aakash:55','pyq_jee_main_pyq:30','pyq_jee_main_pyq:32'],
 'B2.4':['aakash:56'],
 'B3.4':['aakash:17'],
 'B4.4':['pyq_curated_anchors:11','aakash:102'],
 'B5.4':['aakash:20','aakash:87','pyq_jee_main_pyq:8','pyq_neet_pyq:15'],
 'C1.4':['aakash:48','pyq_curated_anchors:23'],
 'C2.4':['pyq_curated_anchors:20','pyq_jee_main_pyq:61','pyq_neet_pyq:27','aakash:108'],
 'C3.4':['aakash:27'],
 'C4.4':['pyq_jee_advanced_pyq:15'],
 'D1.4':['pyq_curated_anchors:33','aakash:35','aakash:37','aakash:38','aakash:124'],
 'D2.4':['aakash:107'],
 'D3.4':['pyq_jee_advanced_pyq:19'],
 'E1.4':['pyq_curated_anchors:37','pyq_curated_anchors:39','pyq_neet_pyq:40','pyq_neet_pyq:42','pyq_neet_pyq:45','aakash:66','aakash:98','aakash:115','aakash:117','aakash:118'],
 'E2.4':['pyq_curated_anchors:38','pyq_curated_anchors:42','pyq_jee_advanced_pyq:22'],
 'E3.4':['aakash:76'],
}
for code,refs in move.items():
 for ref in refs:
  rec=next(x for x in tree['reference_map'] if x['ref']==ref)
  old=V[rec['variant']]
  if ref in old['refs']:old['refs'].remove(ref)
  if ref not in V[code]['refs']:V[code]['refs'].append(ref)
  rec.update(variant=code,note=V[code]['name'])
