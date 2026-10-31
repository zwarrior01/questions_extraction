"""Explicit links to refreshed bank parts. Never guess figure or part identifiers."""
import re
PREFIX='chem12-01-fig-'
# Block-specific text prevents linking the same word to an unrelated drawing.
MAP={
 'henry-law':('1-2',{'partial pressure':'point'}),
 'henry-temperature':('1-2',{'solubilities':'point'}),
 'raoult-law':('1-3',{'partial vapour pressure':'p1'}),
 'volatility':('1-3',{'total pressure':'total'}),
 'surface-explanation':('1-4',{}),
 'particle-number':('1-4',{'solute particles':'solute'}),
 'solid-liquid-examples':('1-4',{'solute contributes no vapour':'solute','solvent contributes':'solvent'}),
 'nonideal-definition':('1-6',{'vapour pressure above':'total','vapour pressure below':'total'}),
 'positive-examples':('1-6',{'positive deviation':'total'}),
 'boiling-definition':('1-7',{'elevation of boiling point':'delta','boiling temperature of the solution':'solution','pure solvent':'solvent'}),
 'freezing-definition':('1-8',{'depression of freezing point':'delta','freezing temperature of the pure solvent':'solvent','solution':'solution'}),
 'osmosis-definition':('1-9',{'flow of solvent':'flow','semipermeable membrane':'membrane','more concentrated solution':'solution'}),
 'osmotic-pressure':('1-10',{'excess pressure on a solution':'solution','solvent flow':'flow','semipermeable membrane':'membrane'}),
 'reverse-definition':('1-11',{'solvent flow':'flow','semipermeable membrane':'membrane','applied pressure on solution':'piston'}),
 'purification':('1-11',{'membranes':'membrane','pass water':'flow'}),
}
def apply_links(b):
    if b.get('id') not in MAP:return b
    num,words=MAP[b['id']]
    def replace(s):
        # Existing links stay opaque; link the first matching phrase of each plain span.
        chunks=re.split(r'(\{\{.*?\}\})',s)
        for phrase,part in words.items():
            for k,t in enumerate(chunks):
                if t.startswith('{{'):continue
                pattern=re.compile(re.escape(phrase),re.I)
                if pattern.search(t):
                    chunks[k]=pattern.sub(lambda m:'{{'+PREFIX+num+'.'+part+'|'+m[0]+'}}',t,count=1)
                    break
        return ''.join(chunks)
    # Text and definition term are independently displayed and can each teach a part.
    for key in ('text','term'):
        if key in b:b[key]=replace(b[key])
    return b
