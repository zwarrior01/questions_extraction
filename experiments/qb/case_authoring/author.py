"""Measured case-bank experiment: Muse supplies all values, answers and working.
Source text never enters this request. One explicit provider call per invocation.
"""
import argparse, hashlib, json, os, time, urllib.request, urllib.error
from datetime import datetime, timezone
from pathlib import Path

HERE = Path(__file__).resolve().parent
MODEL = 'muse-spark-1.3-contributor'
PROFILES = {
 'components': {'stage':1, 'variants':{'x':['Fx'], 'y':['Fy']}, 'given':['F','theta'], 'values':['F','theta','Fx','Fy'], 'relations':'Fx=F cos(theta); Fy=F sin(theta). Theta is anticlockwise from positive x. Signed components.', 'constraints':'Three cases: theta=30,120,210 degrees respectively; F between 10 and 40 N. Use true trigonometry, rounded outputs to 4 decimal places.', 'steps':{'x':['Fx'], 'y':['Fy']}, 'units':{'F':'N','theta':'deg','Fx':'N','Fy':'N'}},
 'circular': {'stage':1, 'variants':{'acceleration':['ac']}, 'given':['v','r'], 'values':['v','r','ac'], 'relations':'ac=v^2/r, magnitude of centripetal acceleration.', 'constraints':'Uniform circular motion; v between 2 and 8 m/s; r between 2 and 10 m; acceleration at most 15 m/s^2. Three distinct sensible cases.', 'steps':{'acceleration':['ac']}, 'units':{'v':'m/s','r':'m','ac':'m/s^2'}},
 'projectile': {'stage':2, 'variants':{'flight_time':['T'], 'range':['R']}, 'given':['u','sine','cosine','g'], 'values':['u','sine','cosine','g','ux','uy','T','R'], 'relations':'ux=u*cosine; uy=u*sine; T=2uy/g; R=ux*T.', 'constraints':'Same launch/landing level; no air resistance; g=10 m/s^2. Use exact sine/cosine pairs (0.6,0.8),(0.8,0.6),(0.28,0.96), one per case; u between 8 and 25 m/s. State sine/cosine values, not approximate degree angles.', 'steps':{'flight_time':['uy','T'], 'range':['ux','uy','T','R']}, 'units':{'u':'m/s','sine':'1','cosine':'1','g':'m/s^2','ux':'m/s','uy':'m/s','T':'s','R':'m'}},
 'range_comparison': {'stage':3, 'variants':{'new_range':['R2']}, 'given':['R1','s1','c1','s2','c2'], 'values':['R1','s1','c1','s2','c2','ratio','R2'], 'relations':'At the same launch speed and g on level ground: ratio=(s2*c2)/(s1*c1); R2=R1*ratio. Unknown launch speed cancels.', 'constraints':'No air resistance; same speed, gravity and launch/landing level in both trials. R1 between 10 and 45 m. Sine/cosine exact pairs chosen from (0.6,0.8),(0.8,0.6),(0.28,0.96); include one equal-range case and two unequal-range cases, including an increase and a decrease.', 'steps':{'new_range':['ratio','R2']}, 'units':{'R1':'m','s1':'1','c1':'1','s2':'1','c2':'1','ratio':'1','R2':'m'}},
 'horizontal_release': {'stage':2, 'variants':{'landing_distance':['t','x']}, 'given':['u','h','g'], 'values':['u','h','g','t','x'], 'relations':'Initially vertical speed=0. t=sqrt(2h/g), positive root; x=u*t.', 'constraints':'Release horizontally from height h above a level landing surface; no air resistance; g=10 m/s^2; h between 5 and 45 m, u between 3 and 12 m/s. Choose h=5,20,45 for three cases with different horizontal speeds. Original laboratory or simulation context; no military context.', 'steps':{'landing_distance':['t','x']}, 'units':{'u':'m/s','h':'m','g':'m/s^2','t':'s','x':'m'}},
 'river': {'stage':3, 'variants':{'drift':['td','drift'], 'opposite_time':['cross_speed','to']}, 'given':['vb','vr','width'], 'values':['vb','vr','width','td','drift','cross_speed','to'], 'relations':'Heading perpendicular to banks: td=width/vb; drift=vr*td. Heading to land directly opposite: cross_speed=sqrt(vb^2-vr^2); to=width/cross_speed.', 'constraints':'Motor boat, not swimmer. Parallel banks, steady current downstream, constant speed vb relative to water. Require 2<=vb<=8 m/s, 0<vr<vb, width 30..200 m. Include a current much slower than the boat and one closer to its speed. For opposite_time, the boat is steered upstream to cancel drift. Distinct cases; never imply that heading straight across lands directly opposite.', 'steps':{'drift':['td','drift'], 'opposite_time':['cross_speed','to']}, 'units':{'vb':'m/s','vr':'m/s','width':'m','td':'s','drift':'m','cross_speed':'m/s','to':'s'}}
}

RULES = r'''You are authoring ORIGINAL physics questions from abstract mathematical specifications, not rewriting any source question. Return only valid JSON, no markdown. All values, step answers, MCQ answers, wrong options and working must be supplied by you; presentation code will not solve physics. Round derived values to 4 decimal places, but choose good data that avoid rounding inconsistencies. Each final question asks for 2 decimal places. Use {{value_id}} placeholders in all reusable text. Use plain text for stems/asks/hints; use correctly escaped LaTeX without dollar delimiters for math-only strings. Do not insert numeric answers into a question or first hint. Short teaching, no long option explanations: option working is a calculation only. Do not produce executable code or HTML. Each family has exactly 3 case sets, and exactly the requested variants and steps. Output:
{"families":[{"id":ID,"title":short_title,"quantities":[{"id":value_id,"label":LaTeX_symbol,"name":plain_name,"unit":unit}],"variants":[{"id":variant_id,"stem":original_reusable_question,"ask":what_to_find_and_precision,"givens":[given_value_ids],"targets":[final_value_ids],"steps":[{"target":step_value_id,"formula_choices":[3 DIFFERENT LaTeX equations],"correct_formula_index":0_to_2,"substitution_choices":[3 LaTeX expressions USING PLACEHOLDERS, with units omitted],"correct_substitution_index":0_to_2,"working":LaTeX_equation_with_placeholders_showing_result,"hint":one_short_neutral_hint}]}],"cases":[{"id":short_id,"values":{ALL_required_value_ids:NUMBERS},"options":{variant_id:[{"value":number,"working":short_LaTeX_calculation_with_result_using_placeholders} x4]},"correct_option_index":{variant_id:0_to_3},"figures":[]}]}]}.
Every requested value_id must have one quantity definition, with the supplied unit. The four options must be distinct at two decimal places, exactly one correct. Use plausible calculation slips, not arbitrary random nearby numbers. Shuffle correct formula/substitution/MCQ positions across variants/cases. Even when a variant asks for two quantities, the final MCQ is for its LAST target; the guided/independent numeric answers ask all targets. Cases share a reusable stem per variant: change values, not the basic situation. No need to create a new stem for every case. Never use an unknown answer placeholder in a stem, ask, or its own hint: use quantity names there. Formula choices use symbolic variable labels, not value placeholders. Substituted trig angles must show degrees. State every given unit explicitly. Hints may refer only to givens or answers already obtained in earlier steps. For components ONLY, provide one figure in every case: {"tool":"vectors","params":{"vectors":[{"label":"F","magnitude":F,"angle":theta,"color":"v"}],"show_angles":true,"show_components":false,"show_resultant":false,"unit":"N"}}. No answer components in the drawing. For other families, figures may be [].'''

def write(path, data):
 path.parent.mkdir(parents=True,exist_ok=True)
 path.write_text(json.dumps(data,indent=2,ensure_ascii=False)+'\n')

def call(ids, out):
 key=os.environ.get('META_API_KEY','').strip('"\' ')
 if not key: raise RuntimeError('Configured META_API_KEY is unavailable')
 request={'families':{k:PROFILES[k] for k in ids},'cases_per_family':3}
 write(out/'request.json', request)
 body={'model':MODEL,'messages':[{'role':'system','content':RULES},{'role':'user','content':json.dumps(request)}],'temperature':.3,'max_tokens':32000}
 encoded=json.dumps(body).encode()
 req=urllib.request.Request('https://api.meta.ai/v1/chat/completions',encoded,{'Content-Type':'application/json','Authorization':'Bearer '+key})
 started=time.monotonic()
 try:
  with urllib.request.urlopen(req,timeout=180) as r: response=json.load(r)
 except urllib.error.HTTPError as e:
  write(out/'usage.json',{'model':MODEL,'http_status':e.code,'seconds':round(time.monotonic()-started,2),'prompt_tokens':None,'completion_tokens':None,'cost_usd':None,'automatic_retry':False})
  raise RuntimeError('Muse HTTP '+str(e.code)) from None
 except urllib.error.URLError:
  raise RuntimeError('Muse connection failed; no automatic retry') from None
 usage=response.get('usage',{}); pin=usage.get('prompt_tokens');pout=usage.get('completion_tokens')
 text=response['choices'][0]['message'].get('content') or ''
 write(out/'raw.json',{'content':text})
 write(out/'usage.json',{'model':MODEL,'completed_at':datetime.now(timezone.utc).isoformat(),'seconds':round(time.monotonic()-started,2),'prompt_tokens':pin,'completion_tokens':pout,'cost_usd':None if pin is None or pout is None else (pin*.1+pout*.2)/1e6,'finish_reason':response['choices'][0].get('finish_reason'),'returned_content':bool(text),'request_sha256':hashlib.sha256(encoded).hexdigest(),'price_usd_per_million':{'input':.1,'output':.2},'source_text_sent':False,'runtime_calls':0})
 if not text.strip():raise RuntimeError('Muse returned no content; usage preserved')
 if text.strip().startswith('```'):text='\n'.join(text.strip().splitlines()[1:-1])
 draft=json.loads(text)
 if sorted(f['id'] for f in draft['families'])!=sorted(ids):raise ValueError('Wrong family IDs')
 write(out/'draft.json',draft)
 print(json.dumps({'families':ids,'seconds':round(time.monotonic()-started,2),'input':pin,'output':pout,'cost_usd':None if pin is None or pout is None else (pin*.1+pout*.2)/1e6}))

if __name__=='__main__':
 ap=argparse.ArgumentParser();ap.add_argument('--families',nargs='+',choices=list(PROFILES),required=True);ap.add_argument('--out',type=Path,required=True);args=ap.parse_args();call(args.families,args.out)
