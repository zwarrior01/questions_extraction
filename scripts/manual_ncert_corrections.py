"""Apply source-verified fixes to the three committed manual chapter transcripts.

No network calls. Source book mistakes are deliberately retained. Running twice is safe.
"""
import json
import pathlib
import re

ROOT = pathlib.Path(__file__).resolve().parents[1] / 'experiments/manual_chunks'

FIXES = {
    8: [
        ('| Copper | 8900 |', '| Copper | 8890 |'),
        ('| Glass | 2190 |', '| Glass# | 2190 |'),
        ('| Concrete# | 2320 |', '| Concrete | 2320 |'),
        ('| Tensile strength (10⁶ N m⁻²) | Yield strength (10⁶ N m⁻²) |', '| Ultimate strength, $\\sigma_u$ (10⁶ N m⁻²) | Yield strength $\\sigma_y$ (10⁶ N m⁻²) |'),
        ('(σy)', '($\\sigma_y$)'),
        ('(σu)', '($\\sigma_u$)'),
    ],
    9: [
        ('| Interstellar space | [UNREADABLE] |', '| Interstellar space | $\\approx 10^{-20}$ |'),
        ('| Specific Gravity | No | No | No | [UNREADABLE] |', '| Specific Gravity | No | No | | $\\rho_{substance}/\\rho_{water}$, Scalar |'),
        ('| Pa s or poiseiulle (Pl) |', '| Pa s or poiseiulles (Pl) |'),
        ('P = Pa + ρgh', 'P = Pₐ + ρgh'),
        ('\\frac{2(2\\times10^{-3})^2(8.9\\times10^3-1.5\\times10^3)\\times9.8}{9(6.5\\times10^{-2})}', '\\frac29\\times\\frac{(2\\times10^{-3})^2\\,\\mathrm{m^2}\\times9.8\\,\\mathrm{m\\,s^{-2}}}{6.5\\times10^{-2}\\,\\mathrm{m\\,s^{-1}}}\\times7.4\\times10^3\\,\\mathrm{kg\\,m^{-3}}'),
        ('Strain rate = v/l = (0.085 m s⁻¹)/(0.30 × 10⁻³ m)', 'Strain rate = $v/l=0.085/(0.30\\times10^{-3})$'),
        ('\\eta=\\frac{\\text{stress}}{\\text{strain rate}}\n=', '\\eta=\\frac{\\text{stress}}{\\text{strain rate}}\\ \\mathrm{s^{-1}}\n='),
        ('We can say whenever **external pressure is applied on any part of a fluid contained in a vessel, it is transmitted undiminished and equally in all directions.** This is another form of the Pascal’s law and it has many applications in daily life.', 'We can say **whenever external pressure is applied on any part of a fluid contained in a vessel, it is transmitted undiminished and equally in all directions. This is another form of the Pascal’s law and it has many applications in daily life.**'),
    ],
    10: [
        ('Tᶜ', '$T_C$'), ('Tᴰ', '$T_D$'),
        ('37°°C', '37 °C'), ('28° °C', '28 °C'),
        ('**thermal expansion**', 'thermal expansion'),
        ('**thermal radiation**', 'thermal radiation'),
        ('**coefficient of linear expansion (or linear expansivity)**', '**coefficient of linear expansion** (or linear expansivity)'),
        ('**latent heat**', 'latent heat'),
        ('**latent heat of fusion (Lf)**', '**latent heat of fusion** ($L_f$)'),
        ('**latent heat of vaporisation (Lv)**', '**latent heat of vaporisation** ($L_v$)'),
        ('sₐₗ', '$s_{Al}$'), ('sᵥ', '$s_w$'), ('s𝚌ᵤ', '$s_{cu}$'),
        ('mIsw', '$m_I s_w$'), ('msw', '$m s_w$'),
        ('(θf–θi)w', '$(\\theta_f-\\theta_i)_w$'), ('(θf–θi)I', '$(\\theta_f-\\theta_i)_I$'),
        ('H = –KA ΔT/Δx', '$H=-KA\\,dT/dx$'),
        ('\\frac{\\Delta A}{A}=2\\alpha_l\\Delta T.', '\\left(\\frac{\\Delta A}{A}\\right)\\frac{1}{\\Delta T}\\simeq2\\alpha_l'),
        ('H=\\frac{K_1A(T_1-T_0)}{L}=\\frac{K_2A(T_0-T_2)}{L}', 'H=\\frac{K_1A(T_1-T_0)}{L}=\\frac{K_2A(T_0-T_2)}{L}\n=\\left(\\frac{K_1K_2}{K_1+K_2}\\right)\\frac{A(T_1-T_2)}{L}=\\frac{A(T_1-T_2)}{L\\left(1/K_1+1/K_2\\right)}'),
    ],
}

def correct(text, chapter):
    for old, new in FIXES[chapter]:
        if old.startswith('H=\\frac{K_1A') and new in text:
            continue
        text = text.replace(old, new)
    if chapter == 10:
        text = re.sub(r'\bTC\b', lambda _: '$T_C$', text)
        text = re.sub(r'\bTD\b', lambda _: '$T_D$', text)
        for bare, latex in [('sice','s_{ice}'),('swater','s_{water}'),('Lsteam','L_{steam}'),('Lf','L_f'),('Lv','L_v'),('sw','s_w'),('TA','T_A'),('TB','T_B'),('tC','t_C'),('tF','t_F'),('tc','t_c'),('αsteel',r'\alpha_{steel}')]:
            text = re.sub(r'\b'+bare+r'\b', lambda _, t=latex:'$'+t+'$', text)
    if chapter == 9:
        text=text.replace(r'\eta=\frac{2a^2(\rho-\sigma)g}{9v_t}'+'\n='+r'\frac29',r'\eta=\frac29')
        for base in ['A','v','ρ','Δm']:
            for sup,sub in [('ᴾ','P'),('ᴿ','R'),('ᑫ','Q')]:
                text=text.replace(base+sup, '$'+({'ρ':r'\rho','Δm':r'\Delta m'}.get(base,base))+'_'+sub+'$')
        for base in ['P','F','A']:
            for old,new in [('ᵦ','b'),('𝚌','c')]:
                text=text.replace(base+old, '$'+base+'_'+new+'$')
        for bare,latex in [('Pg','P_g'),('vt','v_t'),('Sla','S_{la}'),('Ssa','S_{sa}'),('Ssl','S_{sl}'),('Pi','P_i'),('Po','P_o')]:
            text=re.sub(r'\b'+bare+r'\b',lambda _,t=latex:'$'+t+'$',text)
        text=text.replace('ηwater',r'$\eta_{water}$')
    if chapter == 8:
        text=text.replace('ΔLc',r'$\Delta L_c$').replace('ΔLs',r'$\Delta L_s$')
        for bare,latex in [('Lc','L_c'),('Ls','L_s'),('Yc','Y_c'),('Ys','Y_s'),('σs',r'\sigma_s')]:
            text=re.sub(r'\b'+bare+r'\b',lambda _,t=latex:'$'+t+'$',text)
    # Adjacent inline maths must not accidentally become a display delimiter.
    text=re.sub(r'(?<=[A-Za-z}])\$\$(?=[A-Za-z\\])',' ',text)
    return text

BOLD = {
 8:{3:['elastic limit','ultimate tensile strength','brittle','ductile'],4:['Young’s modulus'],8:['lateral strain','Poisson’s ratio']},
 9:{2:['average pressure'],4:['hydrostatic paradox'],6:['hydraulic lift','hydraulic brakes'],7:['So far we have studied fluids at rest.','steady','streamline'],8:['turbulent'],9:['Bernoulli’s equation'],10:['Torricelli’s law','Magnus effect']},
 10:{3:['ideal-gas equation','absolute zero'],7:['molar specific heat capacity at constant pressure','molar specific heat capacity at constant volume'],9:['melting','freezing','both the solid and the liquid states of the substance coexist in thermal equilibrium during the change of states from solid to liquid.','normal melting point'],10:['vaporisation','boiling point','fusion curve','vaporisation curve','sublimation curve','triple point'],16:['trade wind'],17:['Wien’s Displacement Law'],18:['Stefan-Boltzmann law']},
}

def contextual(text, chapter, pages):
    for page, phrases in BOLD.get(chapter,{}).items():
        if page not in pages:continue
        for phrase in phrases:
            at=text.find(phrase)
            if at<0 or text[:at].count('**')%2:continue
            # Book headers already express weight; no extra markup inside one.
            if text[text.rfind('\n',0,at)+1:at].lstrip().startswith('#'):continue
            text=text[:at]+'**'+phrase+'**'+text[at+len(phrase):]
    if chapter==10:
        if 5 in pages:
            text=text.replace(r'value of \(\alpha_V\) for alcohol',r'value of \(\alpha_v\) for alcohol')
            text=text.replace(r'| \(\alpha_V\ (\mathrm{K}^{-1})\)',r'| \(\alpha_v\ (\mathrm{K}^{-1})\)')
            if text.startswith('Gases,') or pages==[5]:
                # The very first paragraph of PDF page 5 has an uppercase V once.
                boundary=text.find('Gases, at ordinary')
                if boundary>=0:text=text[:boundary]+text[boundary:].replace(r'\alpha_V',r'\alpha_v')
        if 6 in pages and 4 not in pages and 5 not in pages:text=text.replace(r'\alpha_V',r'\alpha_v')
    return text

def transform(obj, chapter):
    if isinstance(obj, str):
        return correct(obj, chapter)
    if isinstance(obj, list):
        return [transform(x, chapter) for x in obj]
    if isinstance(obj, dict):
        return {k: transform(v, chapter) for k, v in obj.items()}
    return obj

if __name__ == '__main__':
    for chapter in [8, 9, 10]:
        folder = ROOT / f'ch{chapter:02}'
        for file in folder.rglob('*'):
            if file.suffix == '.md' and file.parent.name == 'pages':
                pages=[int(file.stem[-3:])]
                file.write_text(contextual(correct(file.read_text(), chapter),chapter,pages), encoding='utf-8')
            elif file.suffix == '.json' and (file.parent.name == 'chunks' or file.name == 'figures.json'):
                obj = transform(json.loads(file.read_text()), chapter)
                if file.parent.name=='chunks':
                    for c in obj['chunks']:
                        c['chunk_text']=contextual(c['chunk_text'],chapter,list(range(c['page_start'],c['page_end']+1)))
                file.write_text(json.dumps(obj, ensure_ascii=False, indent=2)+'\n', encoding='utf-8')
        if chapter == 8:
            file = folder/'items.json'
            data = json.loads(file.read_text())
            next(x for x in data['examples'] if x['label']=='Example 8.2')['pdf_pages'] = [5]
            file.write_text(json.dumps(data,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
    print('Applied verified table, notation, and inventory corrections to chapters 8–10.')
