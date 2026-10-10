"""Offline editorial conversion of five families. Browser never runs this code."""
import copy,json,math,sys
from pathlib import Path
HERE=Path(__file__).resolve().parent
ROOT=HERE.parents[3]
sys.path.insert(0,str(ROOT/'experiments/qb/case_authoring'))
from trace import trace_value
DEST=ROOT/'frontend/notes/data/qb/case-pilot/redesign/phase1-bank.v2.json'
OLD=ROOT/'frontend/notes/data/qb/case-pilot'
selected={'components','projectile','core_obstacle','core_motion_reasoning','core_feasibility'}
families=[copy.deepcopy(f) for fn in ['bank.json','core-bank.json'] for f in json.loads((OLD/fn).read_text())['families'] if f['id'] in selected]
def num(n):return format(n,'.8g')
def fill(s,values):
 import re
 return re.sub(r'\{\{(\w+)\}\}',lambda m:num(values[m[1]]),s)
def formula(choices,key,reasons):return {'choices':choices,'answer':key,'reasons':reasons}
def step(id,target,title,prompt,worked,hints,formula_choice=None,figure=False):
 return {'id':id,'target':target,'title':title,'prompt':prompt,'worked':worked,'hints':hints,'formula':formula_choice,'figure_from_case':figure}
def mistake(tex,reason,values,qs,target):
 return {'value':trace_value(tex,values,qs,degrees=True),'trace':tex,'reason':reason,'target':target}
changes=[]
for f in families:
 old=f['version'];f['version']+=1;f['schema_version']=2
 f.setdefault('provenance',{}).update({'redesign':'Guided Solve Phase 1; originally worded editorial revision','previous_version':old,'subject_approval':'pending','paid_model_calls':0})
 if f.get('kind')=='decision':
  for item in f['items']:
   item['presentation']={'asked_phrase':'','given_phrases':[], 'steps':[]}
   if f['id']=='core_feasibility':
    r=item['reference'];item['problem']=f"A ball is launched at ${num(r['u'])}\\,\\mathrm{{m/s}}$ and lands at its launch level. Take $g={num(r['g'])}\\,\\mathrm{{m/s^2}}$ and ignore air resistance. The launch angle must be between $0^\\circ$ and $90^\\circ$. Can it reach a target ${num(r['R'])}\\,\\mathrm{{m}}$ away?"
    s=item['steps'][0];s.update({'prompt':'How many launch angles reach the target?','choices':['No launch angle','One launch angle','Two complementary launch angles'],'choice_tags':['none','one','two'],'reasons':['Compare the requested range with the maximum; below it, a positive range is reachable.','One angle occurs only at the maximum range, where the angle is 45°.','Two angles occur only for a positive range below the maximum.'],'hint':'Compare the target distance with the greatest possible range.','working':f"$R_{{\\max}}=u^2/g={num(r['u'])}^2/{num(r['g'])}={num(r['u']**2/r['g'])}\\,\\mathrm{{m}}$. A positive smaller range has two complementary angles; the maximum has one; a larger range is unreachable."})
    fraction=r['R']*r['g']/r['u']**2
    s['reasons']=(['The requested range exceeds the maximum, so no angle reaches it.','Even the largest possible range falls short of this target.','Complementary angles cannot exceed the maximum range.'] if fraction>1 else ['The maximum range is reachable at a launch angle of 45°.','At the maximum range, the two complementary angles coincide at 45°.','At the maximum range the two angles coincide, so there is only one.'] if math.isclose(fraction,1) else ['A positive range below the maximum is reachable.','Below the maximum, a second complementary angle gives the same range.','Two complementary angles give this range below the maximum.'])
    item['presentation']['steps']=[{'id':s['id'],'title':'Reach the target?','figure_from_case':False}]
    changes.append({'family':f['id'],'item':item['id'],'change':'Removed Every angle; retained the three physically meaningful outcomes.'})
   else:
    circle=item['id']=='circle';vy=item.get('reference',{}).get('velocity',[0,0])[1]
    item['problem']='A bead moves anticlockwise at constant speed on a circular wire. It is at the rightmost point of the circle.' if circle else 'A ball is '+('rising' if vy>0 else 'at the highest point of its flight' if vy==0 else 'falling')+' after being thrown to the right. Ignore air resistance.'
    for s in item['steps']:
     if s['id']=='velocity' and not circle:
      s['choices']=['To the right and upward','Horizontally to the right','To the right and downward']
      s['choice_tags']=['right_up','right','right_down'];s['reasons']=['Upward vertical velocity applies only while the ball is rising.','Only the highest point has zero vertical velocity.','Downward vertical velocity applies only while the ball is falling.']
      if vy==0:
       s['choices'].append('Zero, because it stops at the highest point.');s['choice_tags'].append('zero');s['reasons'].append('Only vertical velocity is zero at the top; the horizontal component remains.')
     elif s['id']=='acceleration' and not circle:
      s['choices']=['Upward','Downward','Along the direction of motion'];s['choice_tags']=['up','down','tangent'];s['reasons']=['Upward velocity does not mean upward acceleration; gravity acts downward.','Gravity gives downward acceleration throughout the flight.','Acceleration is set by gravity, rather than by the direction of velocity.']
     elif s['id']=='speed':
      s['choice_tags']=['increasing','decreasing','stationary'];s['reasons']=['Speed increases when acceleration has a component along velocity.','Speed decreases when acceleration has a component opposing velocity.','An instant with no speed change occurs when velocity is perpendicular to acceleration.']
     elif circle and s['id']=='velocity':
      s['choices']=['Upward, along the tangent','Downward, along the tangent','Left, towards the centre'];s['answer']=[0];s['choice_tags']=['up','down','left'];s['reasons']=['At the rightmost point, anticlockwise travel is upward.','Downward travel here would be clockwise.','Towards the centre is the acceleration direction, not the velocity direction.']
     elif circle and s['id']=='acceleration':
      s['choices']=['Upward, along the tangent','Right, away from the centre','Left, towards the centre'];s['answer']=[2];s['choice_tags']=['up','right','left'];s['reasons']=['Tangential acceleration changes speed; the stated speed is constant.','An outward acceleration would not keep the bead on this circle.','Uniform circular motion has inward acceleration.']
     elif circle and s['id']=='why':
      s['choices']=['The direction of velocity changes.','Constant speed means acceleration is zero.','Acceleration points along the tangent because the bead keeps moving.'];s['answer']=[0];s['choice_tags']=['direction','zero','tangent'];s['reasons']=['Acceleration includes changes in the direction of velocity.','Constant speed fixes the magnitude of velocity, but not its direction.','Acceleration along the tangent would change the speed.']
     s['hint']={'velocity':'Follow the direction of travel along the path.','acceleration':'Consider what changes the velocity in the stated motion.','speed':'Compare the directions of velocity and acceleration.','why':'Velocity has both a magnitude and a direction.'}[s['id']]
     item['presentation']['steps'].append({'id':s['id'],'title':{'velocity':'Velocity','acceleration':'Acceleration','speed':'Speed change','why':'Why acceleration?'}[s['id']],'figure_from_case':False})
    changes.append({'family':f['id'],'item':item['id'],'change':'Replaced zero-velocity/zero-acceleration fillers with direction or speed misconceptions; three or four plausible options per tab and one-line reasons.'})
  continue
 if f['id']=='core_obstacle':
  next(q for q in f['quantities'] if q['id']=='margin')['label']=r'\Delta h'
  next(q for q in f['quantities'] if q['id']=='margin')['name']='clearance'
  for s in f['variants'][0]['steps']:
   for key in ['formula_choices','working']:s[key]=[x.replace('M=',r'\Delta h=') for x in s[key]] if isinstance(s[key],list) else s[key].replace('M=',r'\Delta h=')
 for v in f['variants']:
  if f['id']=='components':
   v['stem']=r'A rope pulls a crate with a force of ${{F}}\,\mathrm{N}$ at ${{theta}}^\circ$ anticlockwise from the positive $x$-axis.'
   axis='x' if v['id']=='x' else 'y';v['ask']=f'Find the signed ${axis}$-component of the force.'
   target=v['targets'][0];oldstep=v['steps'][0]
   reasons=['Use the adjacent component for x and the opposite component for y.','Check which component the angle is measured from.','A tangent relates the two components; it does not project the force.']
   # Reasons belong to the authored option, not to its shuffled position.
   reasons=[('The cosine gives the horizontal component.' if 'cos' in t else 'The sine gives the vertical component.' if 'sin' in t else 'Tangent is a ratio of components, not a force projection.') for t in oldstep['formula_choices']]
   plan=[step('component',target,'Horizontal component' if axis=='x' else 'Vertical component','Resolve the force along the requested axis, keeping its sign.',[{'target':target,'tex':oldstep['working'],'degrees':False}],[oldstep['hint']],formula(oldstep['formula_choices'],oldstep['correct_formula_index'],reasons),True)]
   phrases={'F':r'${{F}}\,\mathrm{N}$','theta':r'${{theta}}^\circ$'}
  elif f['id']=='projectile':
   v['stem']=r'A ball is thrown from level ground at ${{u}}\,\mathrm{m/s}$ at an angle $\theta$ above the horizontal, with $\sin\theta={{sine}}$ and $\cos\theta={{cosine}}$. It lands at its launch level. Ignore air resistance and take $g={{g}}\,\mathrm{m/s^2}$.'
   phrases={'u':r'${{u}}\,\mathrm{m/s}$','sine':r'$\sin\theta={{sine}}$','cosine':r'$\cos\theta={{cosine}}$','g':r'$g={{g}}\,\mathrm{m/s^2}$'}
   if v['id']=='flight_time':
    v['ask']='Find the time the ball spends in the air.'
    plan=[step('vertical','uy','Vertical launch speed','Resolve the launch velocity vertically.',[{'target':'uy','tex':r'u_y={{u}}\times {{sine}}={{uy}}'}],['The angle is measured above the horizontal.'],formula([r'u_y=u \sin\theta',r'u_y=u \cos\theta',r'u_y=u/\sin\theta'],0,['Sine gives the vertical component when the angle is measured from the horizontal.','Cosine gives the horizontal component for this angle.','Divide only when recovering a magnitude from a known component.'])),step('flight','T','Time in the air','The ball returns to its launch height.',[{'target':'T','tex':r'T=2\times {{uy}}/{{g}}={{T}}'}],['The upward and downward parts take equal times.'])]
   else:
    v['ask']='Find the horizontal range of the ball.'
    plan=[step('flight','T','Time in the air','First find how long the vertical motion lasts.',[{'target':'uy','tex':r'u_y={{u}}\times {{sine}}={{uy}}'},{'target':'T','tex':r'T=2\times {{uy}}/{{g}}={{T}}'}],['Use the vertical launch component and the return to the launch height.']),step('range','R','Horizontal range','During this time the horizontal velocity stays constant.',[{'target':'ux','tex':r'u_x={{u}}\times {{cosine}}={{ux}}'},{'target':'R','tex':r'R={{ux}}\times {{T}}={{R}}'}],['Use horizontal velocity throughout the full flight.'])]
  else:
   v['stem']=r'A ball leaves level ground with horizontal velocity $u_x={{ux}}\,\mathrm{m/s}$ and upward velocity $u_y={{uy}}\,\mathrm{m/s}$. A wall is $d={{d}}\,\mathrm{m}$ away and $h={{wall}}\,\mathrm{m}$ high. Ignore air resistance and take $g={{g}}\,\mathrm{m/s^2}$.'
   v['ask']='Find the signed clearance above the wall. A positive clearance means the ball clears it; a negative clearance means it hits it.'
   v['targets']=['margin']
   phrases={'ux':r'$u_x={{ux}}\,\mathrm{m/s}$','uy':r'$u_y={{uy}}\,\mathrm{m/s}$','d':r'$d={{d}}\,\mathrm{m}$','wall':r'$h={{wall}}\,\mathrm{m}$','g':r'$g={{g}}\,\mathrm{m/s^2}$'}
   plan=[step('time','t','Time to the wall','Locate the wall using the horizontal motion.',[{'target':'t','tex':r't={{d}}/{{ux}}={{t}}'}],['Horizontal velocity does not change in this model.'],figure=True),step('height','y','Height there','Use that same time in the vertical motion.',[{'target':'y','tex':r'y={{uy}}\times {{t}}-{{g}}\times {{t}}^2/2={{y}}'}],['Take upward as positive; gravity reduces the height.'],formula([r'y=u_y \times t-g \times t^2/2',r'y=u_y \times t+g \times t^2/2',r'y=u_y \times t-g \times t^2'],0,['The downward acceleration contributes minus one half g t squared.','Gravity acts downward, so its contribution is negative.','The displacement term contains a factor of one half.'])),step('clearance','margin','Clearance','Compare the ball’s height with the top of the wall.',[{'target':'margin','tex':r'\Delta h={{y}}-{{wall}}={{margin}}'}],['Clearance is measured from the top of the wall.'])]
  v['presentation']={'precision_note':'Give numerical answers to two decimal places.','asked_phrase':('signed $'+axis+'$-component' if f['id']=='components' else 'time the ball spends in the air' if f['id']=='projectile' and v['id']=='flight_time' else 'horizontal range' if f['id']=='projectile' else 'signed clearance'),'givens':[{'quantity':id,'phrase':phrases[id]} for id in v['givens']],'steps':plan,'distractor_cards':[]}
 for c in f['cases']:
  c['presentation']={'steps':{}}
  vals=c['values'];qs=f['quantities']
  for v in f['variants']:
   for s in v['presentation']['steps']:
    target=s['target'];oldstep=next(x for x in v['steps'] if x['target']==target)
    # Offline, generate stored wrong-method values; this is not browser calculation.
    probes=[]
    for j,tex in enumerate(oldstep['formula_choices']):
     if j!=oldstep['correct_formula_index']:
      probes.append(mistake(tex,'This value follows a different relation; check the direction or motion being used.',vals,qs,target))
    if f['id']=='projectile' and target=='R':
     probes.append(mistake(r'{{u}}\times {{T}}','This uses the full launch speed instead of its horizontal component.',vals,qs,target))
    if f['id']=='core_obstacle' and target=='margin':
     probes=[mistake(r'{{wall}}-{{y}}','This reverses the clearance: subtract the wall height from the ball’s height.',vals,qs,target),mistake(r'{{y}}+{{wall}}','The wall height must be subtracted, not added.',vals,qs,target),mistake(r'{{y}}','This is the height above the ground, before subtracting the wall height.',vals,qs,target)]
    entry={'mistakes':probes,'figures':c.get('figures',[]) if s['figure_from_case'] else []}
    if f['id']=='core_obstacle' and s['id']=='time':
     entry['figures']=[{'tool':'graph','params':{'x':{'label':'horizontal distance (m)','min':0,'max':vals['d']*1.25,'ticks':vals['d']/2},'y':{'label':'height (m)','min':0,'max':vals['wall']*1.5,'ticks':vals['wall']/2},'grid':False,'items':[{'id':'wall','type':'line','from':[vals['d'],0],'to':[vals['d'],vals['wall']],'label':'wall'},{'id':'launch','type':'point','at':[0,0],'label':'launch'}]}}]
    c['presentation']['steps'][v['id']+'/'+s['id']]=entry
   # Repair synthetic multiplier options only in the new obstacle family version.
   if f['id']=='core_obstacle':
    target='margin';traces=[r'{{wall}}-{{y}}',r'{{y}}+{{wall}}',r'{{y}}',r'{{y}}-{{wall}}'];reasons=['The subtraction is reversed.','The two heights were added.','The wall height was not subtracted.','Subtract the wall height from the ball’s height.']
    c['options'][v['id']]=[{'value':round(trace_value(tex,vals,qs),2),'working':tex+' = '+format(round(trace_value(tex,vals,qs),2),'.2f'),'reason':reason} for tex,reason in zip(traces,reasons)];c['correct_option_index'][v['id']]=3
   else:
    for o in c['options'][v['id']]:
     text=o['working']
     flat=text.replace(' ','')
     if f['id']=='components':
      o['reason']=('The angle is in degrees; this calculation treats it as radians.' if '^\\circ' not in text else 'The sign of the component was reversed.' if flat.startswith('-') else 'Tangent is a ratio of components, not a force projection.' if '\\tan' in text else 'This is the perpendicular component.' if ('\\sin' in text and v['id']=='x') or ('\\cos' in text and v['id']=='y') else 'Resolve the force along the requested axis, keeping its sign.')
     elif v['id']=='range':
      o['reason']=('This uses the full launch speed instead of the horizontal component.' if '{{u}}' in text else 'This uses the vertical component and only half the flight time.' if '{{uy}}' in text and '/2' in flat else 'This uses vertical velocity for a horizontal distance.' if '{{uy}}' in text else 'This stops at the highest point, halfway through the full flight.' if '/2' in flat else 'Use horizontal velocity throughout the full flight.')
     else:
      o['reason']=('This uses the horizontal component for a duration determined by vertical motion.' if '{{ux}}' in text else 'This is the time to the highest point, rather than the full flight.' if '{{uy}}' in text and '2\\times' not in flat else 'This uses the full launch speed and omits the return from the highest point.' if '{{u}}' in text else 'Use the vertical component and include both the upward and downward parts.')
 if f['id']=='projectile':
  for v in f['variants']:
   v['presentation']['steps'][0]['figure_from_case']=True
   for c in f['cases']:
    vals=c['values'];entry=c['presentation']['steps'][v['id']+'/'+v['presentation']['steps'][0]['id']]
    entry['figures']=[{'tool':'vectors','params':{'vectors':[{'label':'u','magnitude':vals['u'],'angle':math.degrees(math.atan2(vals['sine'],vals['cosine'])),'color':'v'}],'show_angles':False,'show_components':False,'show_resultant':False,'unit':'m/s'}}]
 # New component/obstacle grades stay as authored; projectile tolerance is only on final answers.
 changes.append({'family':f['id'],'change':'Removed all substitution-choice actions; shorter physics plan, literal highlights, single asked quantity and stored worked values.'})
bank={'schema':'qx-guided-cases/v2','status':'in_review','chapter':'Motion in a Plane','families':families}
DEST.write_text(json.dumps(bank,ensure_ascii=False,indent=2)+'\n')
(HERE/'option-changes.json').write_text(json.dumps(changes,ensure_ascii=False,indent=2)+'\n')
print(json.dumps({'families':len(families),'questions':sum(len(f.get('items',f.get('cases',[])))*(1 if f.get('kind')=='decision' else len(f['variants'])) for f in families),'paid_calls':0}))
