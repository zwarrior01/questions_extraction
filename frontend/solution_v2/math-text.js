/* Small, offline TeX-to-native-MathML writer for this chapter's supplied text.
   Not a general TeX engine. Unknown commands throw during the content audit. */
(function(root){
  'use strict';
  const esc=s=>String(s).replace(/[&<>"']/g,c=>({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;',"'":'&#39;'}[c]));
  const symbols={pi:'π',gamma:'γ',omega:'ω',Delta:'Δ',tau:'τ',rho:'ρ',ell:'ℓ',leq:'≤',geq:'≥',le:'≤',ge:'≥',times:'×',cdot:'·',pm:'±',to:'→',infty:'∞',approx:'≈',sim:'∼',prime:'′',int:'∫',circ:'°',beta:'β',alpha:'α',theta:'θ',phi:'φ',neq:'≠'};
  function math(source){
    let i=0;
    function atom(single=false){
      while(source[i]===' ')i++;
      if(i>=source.length)return '<mrow/>';
      let c=source[i++];
      if(c==='{')return '<mrow>'+row('}')+'</mrow>';
      if(c==='\\'){
        if(/[ ,!;]/.test(source[i]||'')){i++;return '<mspace width="0.18em"/>';}
        const m=source.slice(i).match(/^[a-zA-Z]+/);if(!m)throw Error('Unsupported TeX near '+source.slice(i));i+=m[0].length;
        const k=m[0];
        if(k==='frac'||k==='dfrac')return '<mfrac>'+atom(true)+atom(true)+'</mfrac>';
        if(k==='sqrt')return '<msqrt>'+atom(true)+'</msqrt>';
        if(k==='hat')return '<mover>'+atom(true)+'<mo>ˆ</mo></mover>';
        if(k==='mathbf')return '<mstyle mathvariant="bold">'+atom(true)+'</mstyle>';
        if(k==='mathrm'||k==='text')return '<mstyle mathvariant="normal">'+atom()+'</mstyle>';
        if(k==='bar')return '<mover>'+atom(true)+'<mo>¯</mo></mover>';
        if(k==='sin'||k==='cos'||k==='ln'||k==='exp')return '<mi mathvariant="normal">'+k+'</mi>';
        if(k==='left'||k==='right')return atom();
        if(symbols[k])return '<mo>'+symbols[k]+'</mo>';
        throw Error('Unsupported TeX command: '+k);
      }
      if(/[0-9.]/.test(c)){
        while(!single&&/[0-9.]/.test(source[i]||'')&&i<source.length)c+=source[i++];return '<mn>'+esc(c)+'</mn>';
      }
      return (/[A-Za-zα-ωΑ-Ω]/.test(c)?'<mi>':'<mo>')+esc(c)+(/[A-Za-zα-ωΑ-Ω]/.test(c)?'</mi>':'</mo>');
    }
    function row(end){let out='';while(i<source.length&&source[i]!==end){if(source[i]===' '){i++;continue;}let base=atom();let sub=null,sup=null;
      while(source[i]==='_'||source[i]==='^'){const kind=source[i++];const a=atom(true);if(kind==='_')sub=a;else sup=a;}
      if(sub&&sup)base='<msubsup>'+base+sub+sup+'</msubsup>';else if(sub)base='<msub>'+base+sub+'</msub>';else if(sup)base='<msup>'+base+sup+'</msup>';out+=base;
    }if(end){if(source[i]!==end)throw Error('Unclosed math group');i++;}return out;}
    return '<math xmlns="http://www.w3.org/1998/Math/MathML" aria-label="'+esc(source)+'"><mrow>'+row()+'</mrow></math>';
  }
  function rich(s){return String(s).split(/(\$[^$]*\$)/g).map(p=>p.startsWith('$')?math(p.slice(1,-1)):esc(p).replace(/\n/g,'<br>')).join('');}
  root.V2Text={math,rich,esc};
  if(typeof module!=='undefined')module.exports=root.V2Text;
})(typeof window!=='undefined'?window:globalThis);
