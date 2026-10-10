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
 s=convert(s)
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
 funcs={'sqrt':math.sqrt,'sin':math.sin,'cos':math.cos,'tan':math.tan,'sind':lambda x:math.sin(math.radians(x)),'cosd':lambda x:math.cos(math.radians(x)),'tand':lambda x:math.tan(math.radians(x))}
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
 assignment=bool(re.fullmatch(r'(?:[A-Za-z]\w*(?:_\{[^}]+\})?|\{\{\w+\}\})',lhs))
 expression=pieces[1] if len(pieces)>1 and assignment else pieces[0]
 return evaluate(tex_expression(expression,values,quantities,degrees))
