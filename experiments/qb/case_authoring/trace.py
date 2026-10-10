"""Small restricted authoring checker for the arithmetic in this pilot's TeX.
Rejects unsupported syntax; does not run generated Python/JS. Never served to students.
"""
import ast,math,re

def group(s,pos):
 while pos<len(s) and s[pos].isspace():pos+=1
 if pos>=len(s) or s[pos]!='{':raise ValueError('Expected a TeX group')
 depth=1;start=pos+1;pos+=1
 while pos<len(s) and depth:
  if s[pos]=='{':depth+=1
  elif s[pos]=='}':depth-=1
  pos+=1
 if depth:raise ValueError('Unclosed TeX group')
 return s[start:pos-1],pos

def tex_expression(tex,values,quantities=(),degrees=False):
 # All substituted numbers are grouped, so 2{{h}} means 2*(h), not concatenation.
 s=re.sub(r'\{\{(\w+)\}\}',lambda m:'('+repr(values[m[1]])+')',tex)
 if 'sine' in values and 'cosine' in values and isinstance(values['sine'],(int,float)):
  s=s.replace(r'\tan\theta','('+repr(values['sine']/values['cosine'])+')')
 for q in sorted(quantities,key=lambda q:-len(q['label'])):
  label=q['label'];s=re.sub(r'(?<![A-Za-z])'+re.escape(label)+r'(?![A-Za-z])','('+repr(values[q['id']])+')',s)
 s=s.replace('\\left','').replace('\\right','').replace('\\,','').replace('\\times','*').replace('\\cdot','*')
 def convert(t):
  out='';i=0
  while i<len(t):
   if t.startswith('\\frac',i) or t.startswith('\\dfrac',i) or t.startswith('\\tfrac',i):
    token=next(x for x in ['\\dfrac','\\tfrac','\\frac'] if t.startswith(x,i));a,j=group(t,i+len(token));b,i=group(t,j);out+='(('+convert(a)+')/('+convert(b)+'))'
   elif t.startswith('\\sqrt',i):
    a,i=group(t,i+5);out+='sqrt('+convert(a)+')'
   else:out+=t[i];i+=1
  return out
 s=convert(s).replace('\\arccos','acosd')
 for name in ['sin','cos','tan']:
  s=s.replace('\\'+name,name)
 # Degree markers are handled by converting trig argument calls to degree functions.
 s=re.sub(r'(sin|cos|tan)\s*\(([^()]*(?:\([^()]*\)[^()]*)*)\^\s*\\circ\)',lambda m:m[1]+'d('+m[2]+')',s)
 s=re.sub(r'(sin|cos|tan)\s*\(([^()]*(?:\([^()]*\)[^()]*)*)\)\s*\^\s*\\circ',lambda m:m[1]+'d('+m[2]+')',s)
 if degrees:s=re.sub(r'\b(sin|cos|tan)(?!d)',lambda m:m[1]+'d',s)
 s=s.replace('^','**').replace('{','(').replace('}',')')
 if '\\' in s:raise ValueError('Unsupported TeX command in '+tex)
 # Restricted implicit multiplication. Function calls stay calls.
 s=re.sub(r'(?<=[\d)])\s*(?=\()','*',s)
 s=re.sub(r'(?<=[\d)])\s*(?=(?:sin|cos|tan|sqrt))','*',s)
 s=re.sub(r'(?<=\))\s*(?=\d)','*',s)
 return s

def evaluate(expr):
 funcs={'acosd':lambda x:math.degrees(math.acos(x)),'sqrt':math.sqrt,'sin':math.sin,'cos':math.cos,'tan':math.tan,'sind':lambda x:math.sin(math.radians(x)),'cosd':lambda x:math.cos(math.radians(x)),'tand':lambda x:math.tan(math.radians(x))}
 def run(n):
  if isinstance(n,ast.Constant) and type(n.value) in [int,float]:return n.value
  if isinstance(n,ast.UnaryOp) and isinstance(n.op,(ast.UAdd,ast.USub)):return run(n.operand)*(1 if isinstance(n.op,ast.UAdd) else -1)
  if isinstance(n,ast.BinOp):
   a,b=run(n.left),run(n.right)
   if isinstance(n.op,ast.Add):return a+b
   if isinstance(n.op,ast.Sub):return a-b
   if isinstance(n.op,ast.Mult):return a*b
   if isinstance(n.op,ast.Div):return a/b
   if isinstance(n.op,ast.Pow) and abs(b)<=4:return a**b
  if isinstance(n,ast.Call) and isinstance(n.func,ast.Name) and n.func.id in funcs and len(n.args)==1 and not n.keywords:return funcs[n.func.id](run(n.args[0]))
  raise ValueError('Unsupported arithmetic expression')
 return run(ast.parse(expr.strip(),mode='eval').body)

def trace_value(tex,values,quantities=(),degrees=False):
 pieces=tex.split('=')
 lhs=pieces[0].strip()
 assignment=bool(re.fullmatch(r'(?:[A-Za-z]\w*(?:_\{[^}]+\})?|\{\{\w+\}\})',lhs)) or lhs in {q['label'] for q in quantities}
 expression=pieces[1] if len(pieces)>1 and assignment else pieces[0]
 return evaluate(tex_expression(expression,values,quantities,degrees))

def validate_trace(tex,values,quantities=(),degrees=False,target=None):
 """Check the calculation AND every displayed equality, rejecting self references."""
 pieces=[s.strip() for s in tex.split('=')]
 assignment=bool(re.fullmatch(r'(?:[A-Za-z]\w*(?:_\{[^}]+\})?|\{\{\w+\}\})',pieces[0])) or pieces[0] in {q['label'] for q in quantities}
 expression=pieces[1] if len(pieces)>1 and assignment else pieces[0]
 if target:
  if '{{'+target+'}}' in expression:raise ValueError('Target used to compute itself')
  label=next((q['label'] for q in quantities if q['id']==target),None)
  symbolic=re.sub(r'\{\{\w+\}\}',' ',expression)
  for q in sorted(quantities,key=lambda q:-len(q['label'])):
   if q['id']!=target:symbolic=re.sub(r'(?<![A-Za-z])'+re.escape(q['label'])+r'(?![A-Za-z0-9_])',' ',symbolic)
  if label and re.search(r'(?<![A-Za-z])'+re.escape(label)+r'(?![A-Za-z0-9_])',symbolic):raise ValueError('Target used to compute itself')
 value=evaluate(tex_expression(expression,values,quantities,degrees))
 if not math.isfinite(value):raise ValueError('Non-finite trace')
 for displayed in pieces[2 if assignment else 1:]:
  stated=evaluate(tex_expression(displayed,values,quantities,degrees))
  if abs(stated-value)>.0052:raise ValueError('Printed equality disagrees with calculated value')
 return value

def trace_dimensions(tex,quantities):
 """Authoring check: numeric option workings must have the requested dimensions."""
 units={'1':(0,0,0),'deg':(0,0,0),'m':(0,1,0),'m^-1':(0,-1,0),'s':(0,0,1),'rad/s':(0,0,-1),'m/s':(0,1,-1),'m/s^2':(0,1,-2),'N':(1,1,-2)}
 dimensions={q['id']:units[q['unit']] for q in quantities}
 class Symbol:
  def __init__(self,name):self.name=name
  def __repr__(self):return self.name
 expression=tex.split('=')[0]
 code=tex_expression(expression,{k:Symbol(k) for k in dimensions},quantities)
 def run(n):
  if isinstance(n,ast.Constant) and type(n.value) in [int,float]:return (0,0,0)
  if isinstance(n,ast.Name) and n.id in dimensions:return dimensions[n.id]
  if isinstance(n,ast.UnaryOp):return run(n.operand)
  if isinstance(n,ast.BinOp):
   a,b=run(n.left),run(n.right)
   if isinstance(n.op,(ast.Add,ast.Sub)):
    if a!=b:raise ValueError('Adding quantities with different units')
    return a
   if isinstance(n.op,ast.Mult):return tuple(x+y for x,y in zip(a,b))
   if isinstance(n.op,ast.Div):return tuple(x-y for x,y in zip(a,b))
   if isinstance(n.op,ast.Pow) and isinstance(n.right,ast.Constant):return tuple(x*n.right.value for x in a)
  if isinstance(n,ast.Call) and isinstance(n.func,ast.Name) and len(n.args)==1:
   a=run(n.args[0])
   if n.func.id=='sqrt':return tuple(x/2 for x in a)
   if n.func.id in ['sin','cos','tan','sind','cosd','tand','acosd'] and a==(0,0,0):return a
  raise ValueError('Unsupported dimensional expression')
 return run(ast.parse(code,mode='eval').body)
