/* Optional mass/volume/density input adapter for the new chapter preview.
   Unit conversion only; never computes the physical answer. Legacy pages do not load this. */
(function(root){
 'use strict';
 const V=root.QXSolveView,parse=V.parseNumberEntry,grade=V.gradeNumber;
 const key=u=>String(u||'').trim().toLowerCase().replace(/³/g,'^3').replace(/²/g,'^2').replace(/\s+/g,'');
 const units={kg:['mass',1],g:['mass',.001],mg:['mass',.000001],
  'm^3':['volume',1],'cm^3':['volume',1e-6],'mm^3':['volume',1e-9],
  'kg/m^3':['density',1],'g/cm^3':['density',1000]};
 function entry(raw,unit){
  const expected=units[key(unit)];if(!expected)return parse(raw,unit);
  const text=String(raw).trim(),match=text.match(/^(.+?)\s*([a-z][a-z0-9/\^²³]*)?$/i);
  if(!match)return {error:'format'};
  const supplied=match[2]?units[key(match[2])]:expected;
  if(!supplied||supplied[0]!==expected[0])return {error:'unit'};
  const number=parse(match[1],'');if(number.error)return number;
  const value=number.value*supplied[1]/expected[1];return Number.isFinite(value)?{value}:{error:'format'};
 }
 V.parseNumberEntry=entry;
 V.gradeNumber=(raw,ask,mode='guided')=>{
  if(!units[key(ask.unit)])return grade(raw,ask,mode);
  const parsed=entry(raw,ask.unit);if(parsed.error)return {outcome:'retry',reason:parsed.error};
  return grade(String(parsed.value),{...ask,unit:''},mode);
 };
})(typeof window!=='undefined'?window:globalThis);
