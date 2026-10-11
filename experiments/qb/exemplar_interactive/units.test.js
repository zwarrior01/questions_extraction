const assert=require('node:assert/strict');
const fs=require('node:fs');const vm=require('node:vm');const {test}=require('node:test');
globalThis.window=globalThis;
vm.runInThisContext(fs.readFileSync('frontend/notes/solve-view.js','utf8'));
vm.runInThisContext(fs.readFileSync('frontend/notes/exemplar-entry-units.js','utf8'));
for(const [raw,unit,expected] of [['240 g','kg',.24],['80 cm³','m^3',.00008],['3 g/cm³','kg/m^3',3000],['3000 kg/m^3','kg/m^3',3000]]){
 test('supplied answer conversion: '+raw+' to '+unit,()=>assert(Math.abs(QXSolveView.parseNumberEntry(raw,unit).value-expected)<1e-10));
}
test('mass cannot be accepted for volume',()=>assert.equal(QXSolveView.parseNumberEntry('80 g','m^3').error,'unit'));

test('density answer accepts its equivalent mass/volume unit',()=>assert.equal(QXSolveView.gradeNumber('3 g/cm³',{expected:3000,unit:'kg/m^3',dp:2,practice_percent:0}).outcome,'correct'));
