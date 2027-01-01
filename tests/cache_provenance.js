// Exercise the real cache-provenance UI helpers from web.html and poc/browser/index.html.
// Synthetic DOM only; not browser acceptance.
const fs=require('node:fs'),path=require('node:path'),vm=require('node:vm'),assert=require('node:assert/strict');
const root=path.join(__dirname,'..');
const html=fs.readFileSync(path.join(root,'src/lic_dsf/web.html'),'utf8');
const script=html.split('<script>')[1].split('</script>')[0],lines=script.split(/\r?\n/);
new vm.Script(script);
function code(name){
 const start=lines.findIndex(l=>l.startsWith('function '+name+'(')||l.startsWith('async function '+name+'('));
 assert(start>=0,'Missing function '+name);
 if(lines[start].endsWith('}'))return lines[start];
 let end=start+1;while(end<lines.length&&lines[end]!=='}')end++;
 return lines.slice(start,end+1).join('\n');
}
function setup(cacheSource='excel',fullCalc=false){
 const elements={};
 const $=id=>elements[id]??={value:'',textContent:'',innerHTML:'',classes:new Set(['hidden']),classList:{add(x){this.set.add(x);},remove(x){this.set.delete(x);},toggle(x,on){if(on)this.set.add(x);else this.set.delete(x);},contains(x){return this.set.has(x);},get set(){return elements[id].classes;}}};
 const s={$,ctx:{inspection:{evidence:{saved_cache_source:cacheSource,saved_cache_full_calc_on_load:fullCalc},package:{saved_cache_source:cacheSource,full_calc_on_load:fullCalc}}},active:{id:'case',revision:1},dirty:false,calculating:false,knownRuns:new Map([['case',{revision:1,current:true}]]),metricTitles:{ext_pv_gdp:'PV of PPG external debt-to-GDP ratio'},esc:x=>String(x??''),number:x=>String(x)};
 vm.createContext(s);
 for(const name of ['workbookCacheSource','comparisonCacheSource','cacheProvenanceCopy','renderCacheProvenance','comparisonEvidenceHTML','showBaseline','settleCalcState'])vm.runInContext(code(name),s);
 return s;
}
// 1. DSA-converter workbook shows visible step-2 notice, updated baseline label, calcState and comparison evidence.
{
 const s=setup('dsa_converter_excel_grapher',true);
 s.renderCacheProvenance();
 assert(!s.$('cacheProvenanceNotice').classList.contains('hidden'));
 assert.match(s.$('cacheProvenanceNotice').innerHTML,/DSA converter \(excel-grapher\)/);
 assert.match(s.$('cacheProvenanceNotice').innerHTML,/Desktop Microsoft Excel/);
 assert.match(s.$('cacheProvenanceNotice').innerHTML,/same engine family/);
 s.showBaseline({points:[{metric:'ext_pv_gdp',year:2024,units:'percent of GDP',reference_baseline:40}]},true);
 assert.match(s.$('baselineTable').innerHTML,/Teal Insights DSA converter \(excel-grapher\)/);
 s.settleCalcState('case',1,null);
 assert.match(s.$('calcState').textContent,/DSA converter \(excel-grapher\)/);
 const evidence=s.comparisonEvidenceHTML({runs:[{result:{evidence:{saved_cache_source:'dsa_converter_excel_grapher',saved_cache_full_calc_on_load:true}}}]});
 assert.match(evidence,/DSA converter \(excel-grapher\)/);
 assert.match(evidence,/full recalculation on load remains requested/);
 assert.match(evidence,/same engine family/);
 assert.match(evidence,/Desktop Microsoft Excel/);
 const evidenceNoFlag=s.comparisonEvidenceHTML({runs:[{result:{evidence:{saved_cache_source:'dsa_converter_excel_grapher',saved_cache_full_calc_on_load:false}}}]});
 assert.match(evidenceNoFlag,/rather than Desktop Microsoft Excel/);
 assert(!evidenceNoFlag.includes('full recalculation on load remains requested'));
}
// 1b. Step 5 previewBoth status keeps both fresh-Excel-pending and non-Excel cache facts.
(async()=>{
 const elements={};
 const $=id=>elements[id]??={value:'ext_pv_gdp',textContent:'',innerHTML:'',classes:new Set(['hidden']),classList:{add(x){this.set.add(x);},remove(x){this.set.delete(x);},toggle(x,on){if(on)this.set.add(x);else this.set.delete(x);},contains(x){return this.set.has(x);},get set(){return elements[id].classes;}},removeAttribute(){},decode:async()=>{}};
 const s={$,sha:'a'.repeat(64),sourceGeneration:1,comparisonGeneration:0,contextRecord:{revision:0},selection:new Set(['case']),dirty:false,contextDirty:false,comparison:{runs:[{scenario_id:'case',revision:1,result_hash:'h',result:{evidence:{saved_cache_source:'dsa_converter_excel_grapher'}}}]},chartURLs:{},chartsReady:false,exported:false,chartError:false,URL:{createObjectURL:()=>'blob:0',revokeObjectURL(){}},sourceCurrent:()=>true,comparisonRequest:()=>({scenario_ids:['case'],comparator_id:'case'}),comparisonTarget:()=>({requestGeneration:1}),comparisonCurrent:()=>true,interruptedComparison(){},clearComparison(){},clearCharts(){},resultSignature:v=>JSON.stringify(v.runs.map(r=>r.result_hash)),updateWorkflow(){},status(){},request:async(p)=>p==='/api/compare'?s.comparison:{blob:async()=>({})}};
 vm.createContext(s);
 for(const name of ['comparisonCacheSource','cacheProvenanceCopy','previewBoth'])vm.runInContext(code(name),s);
 await s.previewBoth();
 assert.match(s.$('chartsStatus').textContent,/Fresh Excel verification is pending\./);
 assert.match(s.$('chartsStatus').textContent,/DSA converter \(excel-grapher\)/);
})().catch(error=>{console.error(error);process.exitCode=1;});
// 2. Full recalc on load pending and unknown writer show distinct notices.
{
 const s=setup('full_calc_on_load_pending',true);
 s.renderCacheProvenance();
 assert(!s.$('cacheProvenanceNotice').classList.contains('hidden'));
 assert.match(s.$('cacheProvenanceNotice').innerHTML,/fullCalcOnLoad/);
 const evidence=s.comparisonEvidenceHTML({runs:[{result:{evidence:{saved_cache_source:'full_calc_on_load_pending'}}}]});
 assert.match(evidence,/fullCalcOnLoad/);
}
{
 const s=setup('unknown',false);
 s.renderCacheProvenance();
 assert(!s.$('cacheProvenanceNotice').classList.contains('hidden'));
 assert.match(s.$('cacheProvenanceNotice').innerHTML,/not identified as Microsoft Excel/);
}
// 3. Excel-saved workbook hides the notice and preserves exact existing wording.
{
 const s=setup('excel',false);
 s.renderCacheProvenance();
 assert(s.$('cacheProvenanceNotice').classList.contains('hidden'));
 assert.equal(s.$('cacheProvenanceNotice').innerHTML,'');
 s.showBaseline({points:[{metric:'ext_pv_gdp',year:2024,units:'percent of GDP',reference_baseline:40}]},true);
 assert.match(s.$('baselineTable').innerHTML,/Values saved in your uploaded workbook; not freshly recalculated\./);
 s.settleCalcState('case',1,null);
 assert.equal(s.$('calcState').textContent,'Current calculation available. Fresh Excel verification pending.');
 const evidence=s.comparisonEvidenceHTML({runs:[{result:{evidence:{saved_cache:'matched'}}}]});
 assert.match(evidence,/Calculated; fresh Excel verification pending\./);
 assert(!evidence.includes('DSA converter'));
}
// 4. HTML markup and smaller in-browser page wire the cache notice elements.
assert(html.includes('id="cacheProvenanceNotice"'));
const pocHtml=fs.readFileSync(path.join(root,'poc/browser/index.html'),'utf8');
assert(pocHtml.includes('id="cacheNotice"'));
assert(pocHtml.includes('dsa_converter_excel_grapher'));
assert(pocHtml.includes('Desktop Microsoft Excel'));
console.log('PASS cache provenance UI checks (desktop and in-browser page); synthetic DOM only.');
