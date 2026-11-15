from build import *

FIGS = {'phy11-06-fig-6-7': ('centre_of_mass',
                      {'masses': [{'at': 2, 'm': 2, 'label': 'm_1'}, {'at': 5, 'm': 3, 'label': 'm_2'}],
                       'line': True,
                       'build': True}),
 'phy11-06-fig-6-8': ('centre_of_mass', {'mode': 'rod'}),
 'phy11-06-fig-6-9': ('centre_of_mass',
                      {'masses': [{'at': [0, 0], 'm': 100, 'label': '100 g', 'name': 'O'},
                                  {'at': [0.5, 0],
                                   'm': 150,
                                   'label': '150 g',
                                   'name': 'A',
                                   'coord': '(0.5, 0)'},
                                  {'at': [0.25, 0.433],
                                   'm': 200,
                                   'label': '200 g',
                                   'name': 'B',
                                   'coord': '(0.25, 0.25√3)'}],
                       'edges': [[0, 1], [1, 2], [2, 0]],
                       'cm_coord': '(5/18, 1/(3√3))',
                       'build': True}),
 'phy11-06-fig-6-10': ('centre_of_mass', {'mode': 'triangle'}),
 'phy11-06-fig-6-11': ('centre_of_mass',
                       {'mode': 'lamina',
                        'letters': [{'at': [0, 2], 'name': 'F', 'coord': '(0,2)'},
                                    {'at': [1, 2], 'name': 'E', 'coord': '(1,2)'},
                                    {'at': [1, 1], 'name': 'D', 'coord': '(1,1)'},
                                    {'at': [2, 1], 'name': 'B', 'coord': '(2,1)'},
                                    {'at': [2, 0], 'name': 'A', 'coord': '(2,0)'},
                                    {'at': [0, 0], 'name': 'O', 'coord': '(0,0)'}],
                        'build': True})}

def fig(k, caption):
    return F(k, *FIGS[k], caption)

b1=[
 D('cm-definition','Centre of mass',r'For two particles on the $x$-axis, the centre of mass is the point $C$ whose coordinate is $X=\dfrac{m_1x_1+m_2x_2}{m_1+m_2}$.',quick=r'The centre of mass coordinate is the mass-weighted mean of particle coordinates.'),
 P('two-particles',r'Take the line joining the {{phy11-06-fig-6-7.masses|masses}} $m_1,m_2$ as the {{phy11-06-fig-6-7.axes|$x$-axis}}. Their {{phy11-06-fig-6-7.dims|positions}} $x_1,x_2$ and the {{phy11-06-fig-6-7.cm|centre of mass}} $X$ are measured from the same origin $O$. The expression is the mass-weighted mean; equal masses place $C$ at the midpoint.'),
 fig('phy11-06-fig-6-7','Press Play to add the second mass and watch the centre of mass move.'),
 P('n-particles',r'For $n$ particles on a line, $X=\dfrac{\sum_{i=1}^n m_ix_i}{\sum_{i=1}^n m_i}=\dfrac{\sum m_ix_i}{M}$, where $M=\sum m_i$ is total mass and the sigma denotes summation over the particles. The positions and $X$ use the same origin.'),
 P('space-particles',r'For three particles in a plane, $X=\dfrac{m_1x_1+m_2x_2+m_3x_3}{M}$ and $Y=\dfrac{m_1y_1+m_2y_2+m_3y_3}{M}$. For equal masses these are the means of the coordinates, so the centre of mass is the centroid of the triangle formed by the particles.'),
 L('vector-coordinates',[r'For $n$ particles in space, $X=\dfrac{\sum m_ix_i}{M}$, $Y=\dfrac{\sum m_iy_i}{M}$ and $Z=\dfrac{\sum m_iz_i}{M}$.',r'With $\mathbf r_i=x_i\hat{\mathbf i}+y_i\hat{\mathbf j}+z_i\hat{\mathbf k}$ and $\mathbf R=X\hat{\mathbf i}+Y\hat{\mathbf j}+Z\hat{\mathbf k}$, the vector sum is $\mathbf R=\dfrac{\sum m_i\mathbf r_i}{M}$.',r'If the origin is at the centre of mass, $\sum m_i\mathbf r_i=0$.']),
 CHK('particles-check',[(r'The centre of mass of two equal masses is:',['At their midpoint','At either mass','Always at the origin','Outside the line joining them'],0,'Equal weights give the mean position.'),(r'Three equal masses at triangle vertices have their centre of mass at:',['The centroid','Any vertex','The origin in every coordinate system','The midpoint of any side'],0,'Each coordinate is the mean of the three vertex coordinates.')],explain=('Explain the centre of mass of a particle system.',['Each coordinate is a mass-weighted mean.','All positions use the same origin.','The vector expression combines all three coordinates.']))]
b2=[
 P('continuous',r'A rigid body such as a metre stick or flywheel has so many closely packed particles that it can be treated as a continuous mass distribution. Divide it into small elements $\Delta m_i$ at $(x_i,y_i,z_i)$. The weighted sums approximate its centre of mass; making the elements smaller turns the sums into integrals.'),
 L('integral-form',[r'$M=\int dm$; $X=\dfrac1M\int x\,dm$, $Y=\dfrac1M\int y\,dm$ and $Z=\dfrac1M\int z\,dm$.',r'The equivalent vector form is $\mathbf R=\dfrac1M\int\mathbf r\,dm$.',r'With the origin at the centre of mass, $\int\mathbf r\,dm=0$ and each coordinate integral is zero.']),
 D('homogeneous','Homogeneous body','A homogeneous body has uniformly distributed mass.',quick='A homogeneous body has uniformly distributed mass.'),
 P('rod-symmetry',r'For a thin uniform {{phy11-06-fig-6-8.rod|rod}}, put the origin at its geometric centre and the {{phy11-06-fig-6-8.axes|$x$-axis}} along its length. Each {{phy11-06-fig-6-8.elements|element}} $dm$ at $x$ has an equal element at $-x$; their contributions to $\int x\,dm$ cancel. Its centre of mass is at the geometric centre.'),
 fig('phy11-06-fig-6-8','Press Play to pair equal mass elements on opposite sides of the rod centre.'),
 P('other-symmetry',r'The thin rod has width and breadth, or radius, much smaller than its length. The same reflection symmetry places the centre of mass at the geometric centre of homogeneous rings, discs, spheres and thick rods of circular or rectangular cross section: each element at $(x,y,z)$ has an equal element at $(-x,-y,-z)$.'),
 P('triangle-example',r'For an equilateral triangle of side $0.5\ \mathrm m$, choose the {{phy11-06-fig-6-9.axes|axes}} with vertices $O=(0,0)$, $A=(0.5,0)$ and $B=(0.25,0.25\sqrt3)$. Its {{phy11-06-fig-6-9.edges|sides}} join {{phy11-06-fig-6-9.masses|masses}} $100$, $150$ and $200\ \mathrm g$ at $O,A,B$. Their {{phy11-06-fig-6-9.cm|centre of mass}} is not the geometric centre because the masses differ.'),
 fig('phy11-06-fig-6-9','Press Play to add the three masses and locate their centre of mass.'),
 EXS('example-61',1,{'problem':r'Find the centre of mass of particles $100$, $150$ and $200\ \mathrm g$ at $O$, $A$ and $B$ of an equilateral triangle of side $0.5\ \mathrm m$.', 'ask':r'Find $X$ and $Y$ from $O$.', 'steps':[
 ('Total mass',[r'$100+150=250$',{'tool':'decimal_column','params':{'a':'100','b':'150','op':'add'},'in':'100','out':'$250$'},r'$250+200=450$',{'tool':'decimal_column','params':{'a':'250','b':'200','op':'add'},'in':'250','out':'$450$'}]),
 ('First moment',[r'$150\times0.5=7.5\times10^{1}$',{'tool':'sci_notation','params':{'op':'mul','a':'150','b':'0.5'},'in':'150','out':r'$7.5\times10^{1}$'},r'$200\times0.25=5\times10^{1}$',{'tool':'sci_notation','params':{'op':'mul','a':'200','b':'0.25'},'in':'200','out':r'$5\times10^{1}$'}]),
 ('Sum the moments',[r'$75+50=125$',{'tool':'decimal_column','params':{'a':'75','b':'50','op':'add'},'in':'75','out':'$125$'},r'$X=\dfrac{125}{450}\ \mathrm m$.']),
 ('Coordinates',[r'$X=\dfrac{5}{18}\ \mathrm m$.',r'$Y=\dfrac{50\sqrt3}{450}\ \mathrm m=\dfrac{1}{3\sqrt3}\ \mathrm m$.'])], 'model':[r'$(X,Y)=(\dfrac5{18},\dfrac1{3\sqrt3})\ \mathrm m$.']}),
 P('triangle-lamina',r'Example 6.2: divide a triangular {{phy11-06-fig-6-10.lamina|lamina}} $LMN$ into narrow {{phy11-06-fig-6-10.strips|strips}} parallel to $MN$. Each strip has its centre of mass at its midpoint by symmetry. These midpoints lie on median $LP$; similarly the centre of mass lies on the other {{phy11-06-fig-6-10.medians|medians}} and therefore at their common {{phy11-06-fig-6-10.points|point}} $G$, the centroid.'),
 fig('phy11-06-fig-6-10','Press Play to follow the strips and locate the intersection of the medians.'),
 P('l-lamina',r'A uniform L-shaped lamina of mass $3\ \mathrm{kg}$ consists of three {{phy11-06-fig-6-11.squares|squares}}, each of side $1\ \mathrm m$ and mass $1\ \mathrm{kg}$. With the {{phy11-06-fig-6-11.axes|axes}} shown, the {{phy11-06-fig-6-11.parts|square centres}} are $(\frac12,\frac12)$, $(\frac32,\frac12)$ and $(\frac12,\frac32)$. Treat the masses as concentrated there to find the whole {{phy11-06-fig-6-11.cm|centre of mass}}.'),
 fig('phy11-06-fig-6-11','Press Play to replace each square by its centre and locate the combined centre of mass.'),
 EXS('example-63',3,{'problem':r'Find the centre of mass of a uniform $3\ \mathrm{kg}$ L-shaped lamina made of three $1\ \mathrm m$ squares, with centres $(\frac12,\frac12)$, $(\frac32,\frac12)$ and $(\frac12,\frac32)$.', 'ask':r'Find $X,Y$.', 'steps':[
 ('Equal masses',[r'Each square has mass $1\ \mathrm{kg}$.',r'$1+1=2$',{'tool':'decimal_column','params':{'a':'1','b':'1','op':'add'},'in':'1','out':'$2$'},r'$2+1=3$',{'tool':'decimal_column','params':{'a':'2','b':'1','op':'add'},'in':'2','out':'$3$'}]),
 ('First coordinates',[r'$0.5+1.5=2$',{'tool':'decimal_column','params':{'a':'0.5','b':'1.5','op':'add'},'in':'0.5','out':'$2$'}]),
 ('Coordinate sum',[r'$2+0.5=2.5$',{'tool':'decimal_column','params':{'a':'2','b':'0.5','op':'add'},'in':'2','out':'$2.5$'},r'$X=Y=\dfrac{\frac12+\frac32+\frac12}{3}=\dfrac56\ \mathrm m$.',r'The point lies on $OD$ by reflection symmetry.'])], 'model':[r'$X=Y=\dfrac56\ \mathrm m$.']}),
 P('unequal-squares',r'If the three squares had different masses, use those masses as weights at their respective centres in the centre-of-mass formula.'),
 CHK('continuous-check',[(r'Where is the centre of mass of a homogeneous sphere?',['At its geometric centre','At its surface','Outside it','At an arbitrary origin'],0,'Opposite equal elements cancel about the centre.'),(r'Where is the centre of mass of a uniform triangular lamina?',['At the intersection of its medians','At a vertex','At the midpoint of any side','At its base'],0,'The midpoint of each parallel strip lies on a median.')],explain=('Explain how symmetry locates a uniform rod’s centre of mass.',['Place the origin at its geometric centre.','Pair equal elements at opposite positions.','Their first moments cancel.']))]
concepts={
 'centre-of-mass-of-two-particle-and-n-par-mean':con('cm-definition','Mass-weighted mean','Weight each coordinate by its particle mass.'),
 'centre-of-mass-of-two-particle-and-n-par-vector':con('vector-coordinates','Vector centre of mass','Sum mass times position as vectors.'),
 'centre-of-mass-of-continuous-mass-distri-integral':con('continuous','Continuous distribution','Take the limit of small mass elements.'),
 'centre-of-mass-of-continuous-mass-distri-symmetry':con('rod-symmetry','Reflection symmetry','Opposite equal elements cancel.')}
NOTE=note('6.2','ea360f7f-b43d-4f13-9b5d-bcff843ab69f','Centre of mass',[sub('centre-of-mass-of-two-particle-and-n-par','dbc792fd-b3ec-4a20-a281-e4ac4806b946','Centre of Mass of Two-Particle and N-Particle Systems',b1),sub('centre-of-mass-of-continuous-mass-distri','d5f0b30b-c317-440e-b43b-fd6d093209d4','Centre of Mass of Continuous Mass Distributions',b2)],concepts,[r'$\mathbf R=\dfrac{\sum m_i\mathbf r_i}{M}$.',r'For a continuous body $\mathbf R=\dfrac1M\int\mathbf r\,dm$.','Equal masses at triangle vertices have their centre of mass at the centroid.','A homogeneous rod has its centre of mass at its geometric centre.','A uniform triangular lamina has its centre of mass at its centroid.'])
