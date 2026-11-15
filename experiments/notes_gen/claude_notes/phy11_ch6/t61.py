from build import *

FIGS = [{'fig_id': 'phy11-06-fig-6-1',
  'book_ref': 'Fig. 6.1',
  'section': '6.1',
  'title': 'Translational (sliding) motion of a block down an inclined plane',
  'caption': 'A block sliding down an incline without turning is in pure translation: any point like P₁ or '
             'P₂ of the block moves with the same velocity at any instant. Press Play: the arrows stay equal '
             'as it speeds up.',
  'tool': 'rigid_motion',
  'params': {'mode': 'slide', 'theta': 28},
  'parts': ['incline', 'body', 'velocities', 'points']},
 {'fig_id': 'phy11-06-fig-6-2',
  'book_ref': 'Fig. 6.2',
  'section': '6.1',
  'title': 'Rolling motion of a cylinder',
  'caption': 'Rolling is not pure translation: the points P₁, P₂, P₃ and P₄ have different velocities at any '
             'instant. The velocity of the point of contact P₃ is zero if the cylinder rolls without '
             'slipping. Press Play.',
  'tool': 'rigid_motion',
  'params': {'mode': 'roll', 'theta': 28},
  'parts': ['incline', 'body', 'velocities', 'points']},
 {'fig_id': 'phy11-06-fig-6-3',
  'book_ref': 'Fig. 6.3',
  'section': '6.1',
  'title': 'Rotation about a fixed axis',
  'caption': "(a) A ceiling fan and (b) a potter's wheel turn about a fixed axis: every particle moves in a "
             'circle about it. Press Play.',
  'tool': 'panels',
  'params': {'columns': 2,
             'panels': [{'tool': 'rotating_objects',
                         'params': {'kind': 'ceiling_fan'},
                         'caption': 'ceiling fan'},
                        {'tool': 'rotating_objects',
                         'params': {'kind': 'potter_wheel'},
                         'caption': "potter's wheel"}]},
  'parts': [],
  'panels': {'a': ['body', 'axis'], 'b': ['body', 'axis']}},
 {'fig_id': 'phy11-06-fig-6-4',
  'book_ref': 'Fig. 6.4',
  'section': '6.1',
  'title': 'A rigid body rotating about the z-axis',
  'caption': 'Each point of the body, such as P₁ or P₂, describes a circle with its centre (C₁ or C₂) on the '
             'axis of rotation; the radius r₁ or r₂ is its perpendicular distance from the axis. A point on '
             'the axis like P₃ stays at rest. Press Play.',
  'tool': 'axis_rotation',
  'params': {'mode': 'circles'},
  'parts': ['body', 'axes', 'circles', 'points']},
 {'fig_id': 'phy11-06-fig-6-5',
  'book_ref': 'Fig. 6.5',
  'section': '6.1',
  'title': 'Rotation about a fixed point: a spinning top and an oscillating table fan',
  'caption': '(a) The point of contact O of a spinning top with the ground is fixed; its axis sweeps out a '
             'cone about the vertical (precession). (b) The pivot O of an oscillating table fan is fixed: '
             'the blades rotate while their axis swings sideways. Press Play.',
  'tool': 'panels',
  'params': {'columns': 2,
             'panels': [{'tool': 'rotating_objects', 'params': {'kind': 'top'}, 'caption': 'spinning top'},
                        {'tool': 'rotating_objects',
                         'params': {'kind': 'table_fan'},
                         'caption': 'oscillating table fan'}]},
  'parts': [],
  'panels': {'a': ['body'], 'b': ['body', 'axis']}},
 {'fig_id': 'phy11-06-fig-6-6',
  'book_ref': 'Fig. 6.6',
  'section': '6.1',
  'title': 'Pure translation, and translation with rotation',
  'caption': 'The same body along the same path at three instants (O its centre of mass, P any point). (a) '
             'Pure translation: OP keeps its direction (α₁ = α₂ = α₃) and O and P have the same velocity. '
             '(b) Translation with rotation: OP turns, and the velocities of O and P differ. Press Play.',
  'tool': 'panels',
  'params': {'columns': 1,
             'sequence': True,
             'panels': [{'tool': 'rigid_motion', 'params': {'mode': 'path'}, 'caption': 'pure translation'},
                        {'tool': 'rigid_motion',
                         'params': {'mode': 'path', 'rotate': True},
                         'caption': 'translation + rotation'}]},
  'parts': [],
  'panels': {'a': ['path', 'body'], 'b': ['path', 'body']}}]

def fig(n, caption):
    f = FIGS[n-1]
    return F(f["fig_id"], f["tool"], f["params"], caption)

rigid = [
    P('rigid-p1', 'A particle is an ideal point mass with no size. Earlier results for particles were also applied to finite bodies by assuming that their motion could be described as the motion of a particle. A real body has finite size; for an extended body this approximation is often inadequate.'),
    P('rigid-p2', 'An extended body is a system of particles. The centre of mass is a key concept for describing the motion of the system as a whole and understanding the motion of extended bodies.'),
    D('rigid-def', 'Rigid body', 'Ideally a rigid body is a body with a perfectly definite and unchanging shape. The distances between all pairs of particles of such a body do not change.', quick='A rigid body has unchanging distances between every pair of particles.'),
    L('rigid-list', ['Real bodies deform under forces, so none is truly rigid.', 'When deformation is negligible, wheels, tops, steel beams, molecules and planets may be treated as rigid: warping, bending or vibration is ignored.']),
    CHK('rigid-check', [
        ('What is the ideal representation of a particle?', ['A point mass with no size', 'A body of fixed finite size', 'A deformable body', 'A system with a fixed axis'], 0, 'A particle is represented ideally by a point mass without size.'),
        ('What remains unchanged in an ideal rigid body?', ['Every particle velocity', 'The distance between each pair of particles', 'The centre of mass position', 'The direction of motion'], 1, 'Unchanging pairwise distances give the rigid body its fixed shape.')],
        explain=('Why can an extended real body sometimes be treated as rigid?', ['A real body has finite size and consists of particles.', 'A real body deforms when forces act.', 'If deformation is negligible, its shape can be treated as fixed.'])),
]
motion = [
    P('motion-slide', r'A rectangular {{phy11-06-fig-6-1.body|rigid block}} slides down an {{phy11-06-fig-6-1.incline|inclined plane}} without sideways movement. Its {{phy11-06-fig-6-1.points|points $P_1$ and $P_2$}} have the same {{phy11-06-fig-6-1.velocities|velocity}} at any instant; in **pure translation**, every particle has that same velocity.'),
    fig(1, 'Press Play and follow the equal velocities of the points as the block slides down the incline.'),
    P('motion-roll', r'A {{phy11-06-fig-6-2.body|cylinder}} rolling down the {{phy11-06-fig-6-2.incline|incline}} changes position, but its {{phy11-06-fig-6-2.points|points $P_1$, $P_2$, $P_3$ and $P_4$}} have different {{phy11-06-fig-6-2.velocities|velocities}}. It is therefore not in pure translation. For rolling without slipping, the contact point $P_3$ has zero velocity at each instant.'),
    fig(2, 'Press Play and compare the velocities of points on the rolling cylinder, including its contact point.'),
    P('motion-fixed', r'Fixing a rigid body along a straight line prevents translation and allows rotation about that line, its **axis of rotation**. A {{phy11-06-fig-6-3-a.body|ceiling fan}} turns about its {{phy11-06-fig-6-3-a.axis|fixed axis}}, as does a {{phy11-06-fig-6-3-b.body|potter’s wheel}} about its {{phy11-06-fig-6-3-b.axis|axis}}; a giant wheel and a merry-go-round are other examples.'),
    fig(3, 'Press Play to watch the ceiling fan and potter’s wheel rotate about their fixed axes.'),
    P('motion-circles', r'For a {{phy11-06-fig-6-4.body|rigid body}} rotating about the fixed {{phy11-06-fig-6-4.axes|$z$-axis}}, each particle moves in a circle in a plane perpendicular to the axis, with its centre on the axis. The {{phy11-06-fig-6-4.points|points $P_1$ and $P_2$}} trace {{phy11-06-fig-6-4.circles|circles}} of radii $r_1$ and $r_2$, centred at $C_1$ and $C_2$; each radius is the perpendicular distance from the axis. Their planes can be different. A point $P_3$ on the fixed axis has $r=0$ and remains stationary.'),
    fig(4, 'Press Play and follow the circular paths and the stationary point on the axis.'),
    P('motion-moving', r'A rotation axis can move. The {{phy11-06-fig-6-5-a.body|spinning top}} has a fixed ground contact $O$ if it does not slip; its axis passes through $O$ and sweeps a cone around the vertical, a motion called **precession**. In an {{phy11-06-fig-6-5-b.body|oscillating table fan}}, the blades rotate while their {{phy11-06-fig-6-5-b.axis|axis}} swings sideways in a horizontal plane about the vertical through fixed pivot $O$.'),
    fig(5, 'Press Play to follow the top’s precession and the sideways motion of the fan’s axis.'),
    P('motion-point', 'In these more general rotations one point, rather than an entire line, is fixed. The moving axis passes through that point. Unless stated otherwise, the rotation considered here is about a fixed axis.'),
    P('motion-path', r'Take $O$ as the centre of mass and $P$ as any other point of a body. At three instants their positions are $O_1,O_2,O_3$ and $P_1,P_2,P_3$; the {{phy11-06-fig-6-6-a.path|trajectory of $O$}} describes the translation. In {{phy11-06-fig-6-6-a.body|pure translation}}, the velocities of $O$ and $P$ agree and the orientation of $OP$ stays fixed: $\alpha_1=\alpha_2=\alpha_3$. With {{phy11-06-fig-6-6-b.body|translation and rotation}}, the {{phy11-06-fig-6-6-b.path|translational trajectory}} can be identical, but the velocities differ and the angles can differ.'),
    fig(6, 'Press Play to compare the orientation of the body during pure translation and translation with rotation.'),
    L('motion-summary', ['A free rigid body can undergo pure translation or a combination of translation and rotation.', 'A body fixed or pivoted in some way rotates; its axis may be fixed, as for a ceiling fan, or moving, as for an oscillating fan.', 'A cylinder rolling down an inclined plane combines translation with rotation about a fixed axis. A heavy book can be used to reproduce the two kinds of motion along the same path.']),
    CHK('motion-check', [
        ('Which statement holds for pure translation of a rigid body?', ['All particles have the same velocity at each instant', 'All particles remain stationary', 'Every particle travels in a circle about a fixed axis', 'The body must change orientation'], 0, 'Equal particle velocities at each instant characterise pure translation.'),
        ('What happens to a point on a fixed rotation axis?', ['It moves in the largest circle', 'It stays stationary', 'It moves with the centre of mass', 'It necessarily moves sideways'], 1, 'Its perpendicular distance from the fixed axis is zero.')],
        explain=('Compare pure translation with translation combined with rotation.', ['In pure translation all particles have the same instantaneous velocity.', 'A line joining two body points retains its orientation in pure translation.', 'When rotation is combined with translation, particle velocities and the orientation can differ.', 'A rolling cylinder combines both motions.'])),
]
concepts = {
 'rigid-bodies-and-extended-systems-particle': con('rigid-p1', 'Particle and extended body', 'An extended body has finite size and consists of particles.'),
 'rigid-bodies-and-extended-systems-rigid': con('rigid-def', 'Rigid body', 'The distance between every pair of particles stays fixed.'),
 '6-1-1-what-kind-of-motion-can-a-rigid-bo-translation': con('motion-slide', 'Pure translation', 'All particles have the same velocity at any instant.'),
 '6-1-1-what-kind-of-motion-can-a-rigid-bo-rotation': con('motion-circles', 'Fixed-axis rotation', 'Particles move in circles centred on the fixed axis, in perpendicular planes.'),
 '6-1-1-what-kind-of-motion-can-a-rigid-bo-combined': con('motion-path', 'Translation with rotation', 'A body can translate while changing its orientation.'),
}
NOTE = note('6.1', '6617c0bd-317e-4c30-ab41-2d190f035a8d', 'Introduction', [
 sub('rigid-bodies-and-extended-systems','a65fc849-0d86-41c7-922a-309ca8580e13','Rigid Bodies and Extended Systems',rigid),
 sub('6-1-1-what-kind-of-motion-can-a-rigid-bo','c8164171-85f5-49a7-96ee-a976c69607fa','6.1.1 What kind of motion can a rigid body have?',motion),
], concepts, ['A particle is an ideal point mass; an extended body has finite size.', 'An ideal rigid body has fixed distances between every pair of particles.', 'In pure translation every particle has the same instantaneous velocity.', 'In fixed-axis rotation each particle travels in a circle about the axis, or stays on the axis.', 'A spinning top can rotate about a moving axis through a fixed point.', 'Rolling combines translation and rotation.'])
