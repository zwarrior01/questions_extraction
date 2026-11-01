"""Conservative 3.2 → scene draft. Preserves source; never certifies correctness.
Usage: python3 convert.py input.json output.json
"""
import json,sys,copy,re

def convert(old):
 if old.get('schema')!='qx-solution' or str(old.get('schema_version'))!='3.2':raise ValueError('Expected qx-solution 3.2')
 scenes=[]; warnings=['Human review required: question type, physics, quantity identities and diagram bindings.']
 base=old.get('figure')
 for step in old.get('steps',[]):
  # Legacy overrides are each relative to the base, never cumulatively merged.
  fig=copy.deepcopy(base)
  if step.get('figure'):
   if fig is None:fig=copy.deepcopy(step['figure'])
   else:
    fig.update({k:v for k,v in step['figure'].items() if k!='params'})
    fig['params']={**fig.get('params',{}),**copy.deepcopy(step['figure'].get('params',{}))}
  lines=[]; maths=[]
  for b in step.get('blocks',[]):
   if b['tool']=='text':lines.extend(b['data'].get('lines',[]))
   elif b['tool']=='maths':maths.append(copy.deepcopy(b['data']))
   else:warnings.append('Unmapped block retained in legacy source: '+b['tool'])
  links=[]
  for line in lines:links.extend(re.findall(r'\[\[([^|]+)\|',line))
  for m in maths or [None]:
   scenes.append(dict(title=step['title'],phase=step['title'] if step['title'] in ['Given','Find'] else 'Review',lines=lines,math=m,figure=fig,legacy_parts=list(dict.fromkeys(links)),review_required=True))
 for i,s in enumerate(scenes):s['id']=old['question_id']+':s'+str(i)
 return dict(schema='qx-scene-draft',version=1,id=old['question_id'],question=copy.deepcopy(old['question']),legacy_source=copy.deepcopy(old),scenes=scenes,review_required=True,warnings=warnings)
if __name__=='__main__':
 if len(sys.argv)!=3:raise SystemExit(__doc__)
 with open(sys.argv[1]) as f:result=convert(json.load(f))
 with open(sys.argv[2],'w') as f:json.dump(result,f,ensure_ascii=False,indent=2);f.write('\n')
 print(f'{len(result["scenes"])} draft scenes; human review required; source preserved.')
