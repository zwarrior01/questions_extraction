"""Contextual keyword-to-part links. Only ids present in this chapter's source bank."""
import re

MAP = {
    's-definition': [('s-block','3-3','s_block'),('Group 1 alkali metals','3-3','group-1'),('Group 2 alkaline earth metals','3-3','group-2')],
    'p-definition': [('p-Block','3-3','p_block'),('p-block','3-3','p_block')],
    'main-group': [('s-','3-3','s_block'),('p-block','3-3','p_block')],
    'p-trends': [('Halogens','3-3','group-17'),('chalcogens','3-3','group-16')],
    'd-definition': [('transition elements','3-3','d_block'),('d-Block','3-3','d_block'),('d-block','3-3','d_block')],
    'd-exceptions': [('d-block','3-3','d_block')],
    'f-definition': [('inner-transition elements','3-3','f_block'),('f-Block','3-3','f_block'),('f-block','3-3','f_block'),('lanthanoids','3-3','lanthanoids'),('actinoids','3-3','actinoids')],
    'actinoid-chemistry': [('actinoid','3-3','actinoids'),('lanthanoids','3-3','lanthanoids')],
    'ionization-definition': [('Ionization enthalpy','3-5','line-1')],
    'ie-across': [('first-ionization enthalpy','3-6a','line-1')],
    'be-b-exception': [('Beryllium','3-6a','pt-be'),('boron','3-6a','pt-b')],
    'n-o-exception': [('Nitrogen','3-6a','pt-n'),('Oxygen','3-6a','pt-o')],
    'electron-gain-definition': [('Electron gain enthalpy','3-7','electron_gain_enthalpy')],
    'gain-signs': [('electron gain enthalpy','3-7','electron_gain_enthalpy')],
    'gain-trends': [('Electron gain enthalpy','3-7','electron_gain_enthalpy')],
    'electronegativity-definition': [('electronegativity','3-7','electronegativity')],
    'en-scales': [('electronegativity','3-7','electronegativity')],
    'en-character': [('electronegativity','3-7','electronegativity'),('non-metallic character','3-7','nonmetallic_character'),('metallic character','3-7','metallic_character')],
    'reactivity-electrons': [('ionization enthalpy','3-7','ionization_enthalpy'),('electron gain enthalpy','3-7','electron_gain_enthalpy')],
    'metallic-reactivity': [('Metallic character','3-7','metallic_character'),('non-metallic character','3-7','nonmetallic_character')],
}

# These are the same elements, not a claim that the historical table draws triads.
SYMBOLS = {'Li','Na','K','Ca','Sr','Ba','Cl','Br','I','Be','Mg','B','Al','C','Si','N','P','O','S','F'}


def link_text(text, phrase, figure, part):
    spans = re.split(r'(\{\{.*?\}\})', text)
    rx = re.compile(r'(?<![A-Za-z])'+re.escape(phrase)+r'(?![A-Za-z])', re.I)
    for k, span in enumerate(spans):
        if span.startswith('{{'):
            continue
        if rx.search(span):
            spans[k] = rx.sub(lambda m: '{{chem11-03-fig-'+figure+'.'+part+'|'+m[0]+'}}', span, count=1)
            break
    return ''.join(spans)


def apply(block):
    pairs = MAP.get(block['id'], [])
    if block['id'] in ('triad-values','octave-values'):
        pairs = [(s,'3-1','el-'+s.lower()) for s in sorted(SYMBOLS)]
    if not pairs:
        return block
    def change(value):
        if isinstance(value,str):
            for phrase,figure,part in pairs:
                value = link_text(value,phrase,figure,part)
            return value
        if isinstance(value,list):
            return [change(x) for x in value]
        return value
    for key in ('text','term','rows','items'):
        if key in block:
            block[key] = change(block[key])
    return block
