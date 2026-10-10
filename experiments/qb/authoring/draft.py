"""Small offline-first blueprint-to-wording pilot. At most one Muse call; never reads source question text.
Usage: python experiments/qb/authoring/draft.py --call-muse
       python experiments/qb/authoring/draft.py --draft experiments/qb/authoring/pilot/muse-response.json
Only registered wording paths can change. This is authoring, never runtime student grading.
"""
import argparse,copy,hashlib,json,os,re,time,urllib.request,urllib.error
from pathlib import Path
from datetime import datetime,timezone
ROOT=Path(__file__).resolve().parents[3]
HERE=Path(__file__).resolve().parent
MODEL='muse-spark-1.3-contributor'
PRICE_IN,PRICE_OUT=.10,.20  # User-confirmed project prices, USD per million tokens.
RULES='''Draft original Class 11 physics teaching wording from the supplied abstract blueprint. Return only a JSON object mapping field IDs to strings. Keep each required placeholder verbatim. Use short clear sentences. Put LaTeX in $...$ with correct JSON escaping. Give no final answer, coefficient formula or numerical result in a stem, ask or first hint. No copyrighted source questions, websites or exam wording are supplied or requested. Do not invent data, options, equations or precision requirements. Follow each field instruction. Keep the output below 1800 tokens.'''

def read(path):return json.loads(Path(path).read_text())
def write(path,obj):Path(path).parent.mkdir(parents=True,exist_ok=True);Path(path).write_text(json.dumps(obj,indent=2,ensure_ascii=False)+'\n')
def pattern_key(p):
 """Different conditions, reasoning or representation remain distinct; source associations do not form identity."""
 fields=['concept','given','ask','assumptions','reasoning_steps','representation']
 key={k:(sorted(p[k]) if isinstance(p[k],list) and k in ['given','ask','assumptions'] else p[k]) for k in fields}
 return hashlib.sha256(json.dumps(key,sort_keys=True).encode()).hexdigest()
def deduplicate(patterns):
 """Exact semantic-key merge; differing wording still requires a human concept/role reconciliation."""
 merged={}
 for p in patterns:
  validate_blueprint(p);key=pattern_key(p)
  if key not in merged:merged[key]=copy.deepcopy(p)
  else:
   refs=merged[key].setdefault('source_refs',[])
   for ref in p.get('source_refs',[]):
    if ref not in refs:refs.append(copy.deepcopy(ref))
 return list(merged.values())

def get(node,path):
 for k in path:node=node[k]
 return node
def put(node,path,v):
 for k in path[:-1]:node=node[k]
 node[path[-1]]=v

def validate_blueprint(b):
 for key in ['id','version','concept','given','ask','relations','reasoning_steps','assumptions','representation','misconceptions','variations','status']:
  if not b.get(key):raise ValueError('Missing blueprint field: '+key)
 if b['status']!='in_review':raise ValueError('Pilot blueprints must remain in_review')
 if b.get('question_copy_used') is not False:raise ValueError('This workflow expects an abstract specification, without source question copies')

def payload(b,slots):
 validate_blueprint(b)
 # Source registry, citations and source question text never enter the model request.
 return {'blueprint':{k:b[k] for k in ['concept','given','ask','relations','reasoning_steps','assumptions','representation','misconceptions','variations']},'fields':{f'field{i}':{'instruction':f['instruction'],'required_placeholders':f['required_placeholders']} for i,f in enumerate(slots['fields'])}}

def merge(template,slots,draft):
 keys={f'field{i}' for i in range(len(slots['fields']))}
 if not isinstance(draft,dict) or set(draft)!=keys:raise ValueError('Draft fields must exactly match the requested wording fields')
 out=copy.deepcopy(template)
 for i,f in enumerate(slots['fields']):
  v=draft[f'field{i}']
  if not isinstance(v,str) or not v.strip() or len(v)>1200:raise ValueError('Missing or oversized wording field')
  if re.search(r'[\x00-\x08\x0b\x0c\x0e-\x1f]',v):raise ValueError('Control character in wording')
  if v.count('$')%2:raise ValueError('Unbalanced math delimiters')
  placeholders=set(re.findall(r'(?<!\{)\{[A-Za-z][\w.:]*\}(?!\})',v))
  if placeholders!=set(f['required_placeholders']):raise ValueError('Wording changed or invented placeholders')
  put(out,f['path'],v)
 # Restore all editable paths and compare the whole result, rather than trusting the model.
 protected=copy.deepcopy(out)
 for f in slots['fields']:put(protected,f['path'],get(template,f['path']))
 if protected!=template:raise ValueError('Protected physics fields changed')
 return out

def call_muse(data,out):
 key=os.environ.get('META_API_KEY','').strip('"\' ')
 if not key:raise ValueError('META_API_KEY is not configured')
 base=os.environ.get('META_BASE_URL','https://api.meta.ai/v1').rstrip('/')
 if base!='https://api.meta.ai/v1':raise ValueError('Use the configured Meta endpoint; no arbitrary forwarding URL')
 body={'model':MODEL,'messages':[{'role':'system','content':RULES},{'role':'user','content':json.dumps(data,ensure_ascii=False)}],'temperature':.4,'max_tokens':12000}
 encoded=json.dumps(body).encode();req=urllib.request.Request(base+'/chat/completions',encoded,{'Content-Type':'application/json','Authorization':'Bearer '+key})
 t=time.monotonic()
 try:
  with urllib.request.urlopen(req,timeout=90) as r:resp=json.load(r)
 except urllib.error.HTTPError as e:raise RuntimeError('Muse HTTP '+str(e.code)+'; no automatic paid retry') from None
 except urllib.error.URLError:raise RuntimeError('Muse connection failed; no automatic paid retry') from None
 text=(resp['choices'][0]['message'].get('content') or '').strip()
 # Strict parse; no further model call for repairs. Preserve original response for offline review.
 write(out/'muse-response-raw.json',{'content':text})
 usage=resp.get('usage',{});pin=usage.get('prompt_tokens');pout=usage.get('completion_tokens')
 log={'model':MODEL,'at':datetime.now(timezone.utc).isoformat(),'calls':1,'seconds':round(time.monotonic()-t,2),'prompt_tokens':pin,'completion_tokens':pout,'cost_usd':None if pin is None or pout is None else round((pin*PRICE_IN+pout*PRICE_OUT)/1e6,6),'request_sha256':hashlib.sha256(encoded).hexdigest(),'input_policy':'Original abstract blueprint and six wording tasks only; no source text, student data or secrets.','runtime_calls':0}
 log['finish_reason']=resp['choices'][0].get('finish_reason');log['returned_content']=bool(text)
 write(out/'usage.json',log)
 if not text:raise ValueError('Muse returned no draft; usage was recorded. No automatic paid retry.')
 if text.startswith('```'):text='\n'.join(text.splitlines()[1:-1])
 draft=json.loads(text);write(out/'muse-response.json',draft);return draft

def main():
 ap=argparse.ArgumentParser();ap.add_argument('--blueprint',type=Path,default=HERE/'trajectory-eliminate-time.blueprint.json');ap.add_argument('--slots',type=Path,default=HERE/'trajectory-wording-slots.json');ap.add_argument('--draft',type=Path);ap.add_argument('--call-muse',action='store_true');ap.add_argument('--out',type=Path,default=HERE/'pilot');args=ap.parse_args()
 if args.call_muse==bool(args.draft):ap.error('Choose exactly one of --call-muse or --draft')
 b,slots=read(args.blueprint),read(args.slots);data=payload(b,slots);write(args.out/'request.json',data)
 template=read(ROOT/b['template_path']);draft=call_muse(data,args.out) if args.call_muse else read(args.draft)
 merged=merge(template,slots,draft);merged['id']=b['draft_namespace'];merged['version']=1;merged['status']='in_review'
 merged['provenance']={'origin':'original','derived_from_bank':False,'exemplar_text_used':False,'exemplar_consulted':True,'basis':'Generic mathematical relations and an independently authored teaching plan; no source question wording or diagrams were supplied to the model.','blueprint_id':b['id'],'blueprint_version':b['version'],'pattern_key':pattern_key(b),'base_template':template['id']+'@'+str(template['version']),'draft_model':MODEL,'source_text_sent':False,'source_refs':b['source_refs'],'subject_review':'pending','permission_claim':'No reproduction permission inferred from source access.'}
 write(args.out/'template.draft.json',merged)
 print(json.dumps({'wording_fields':len(slots['fields']),'status':'in_review','template':merged['id'],'protected_physics_unchanged':True}))
if __name__=='__main__':main()
