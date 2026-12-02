// Run: node tests/workspace_pages.js
// Page shell only: one visible step, a fixed reset that keeps saved workbooks, and calculation progress.
// No browser, workbook, network or numerical engine.
const fs=require('node:fs'),path=require('node:path'),vm=require('node:vm'),assert=require('node:assert/strict');
const html=fs.readFileSync(path.join(__dirname,'../src/lic_dsf/web.html'),'utf8');
for(const match of html.matchAll(/<script\b[^>]*>([\s\S]*?)<\/script\b[^>]*>/gi))new vm.Script(match[1]);
const start=html.indexOf('// Page shell:'),end=html.indexOf('// End page shell.',start);
assert(start>=0&&end>start);
const shell=html.slice(start,end);
assert(html.includes('main>section.card:not(.page-current){display:none}'));
assert(html.includes('<section id="upload" class="card page-current">'));
assert(html.includes('class="reset-fab"'));
assert(html.includes('position:fixed;right:20px;bottom:96px'));
assert(html.includes('id="activityBar"'));
assert(html.includes('id="calcNotice"'));
assert(html.includes("const ids=['upload','baseline','scenario','compare','briefing'];"));
assert(html.includes('Calculating… this usually takes about half a minute. You can keep editing; a newer draft will need its own calculation.'));
assert(html.includes("knownRuns.set(scenarioId,{revision,current:true});if(typeof preselectNextTeachingCase==='function')preselectNextTeachingCase(scenarioId);"));
assert(html.includes('Saved workbooks and scenarios stay available to reopen in step 1.'));
for(const [from,to] of [['upload','baseline'],['baseline','scenario'],['scenario','compare'],['compare','briefing']]){
 const body=html.slice(html.indexOf(`<section id="${from}"`),html.indexOf(`<section id="${to}"`));
 assert(body.includes(`<nav class="page-nav" aria-label="Next step"><a href="#${to}"`),`${from} ends with a Next link to ${to}`);
}
const accepted=html.slice(html.indexOf('async function accepted('),html.indexOf('async function loadWorkbook('));
assert(!/showPage|goTo\(/.test(accepted),'loading a workbook stays on step 1');
assert(!shell.includes('fetch('));
assert(!shell.includes('/api/'));

function section(id){
 const el={id,classes:new Set(id==='upload'?['page-current']:[]),parent:'main'};
 el.classList={
  toggle(name,on){if(on)el.classes.add(name);else el.classes.delete(name);},
  add(name){el.classes.add(name);},
  remove(name){el.classes.delete(name);},
  contains(name){return el.classes.has(name);}
 };
 el.closest=sel=>sel==='main > section'?el:null;
 el.querySelector=()=>null;
 el.scrollIntoView=()=>{};
 return el;
}
const pages=['upload','baseline','scenario','compare','briefing','methodology'].map(section);
const byId=Object.fromEntries(pages.map(el=>[el.id,el]));
const child={id:'exampleButton',closest:sel=>sel==='main > section'?byId.upload:null};
byId.exampleButton=child;
const notices={};
function element(id){
 return notices[id]??={id,value:'kept-options',textContent:'',innerHTML:'<option>Saved workbook</option>',checked:false,classes:new Set(['hidden']),
  classList:{add(name){element(id).classes.add(name);},remove(name){element(id).classes.delete(name);},contains(name){return element(id).classes.has(name);}},
  setAttribute(name,value){element(id)[name]=value;}};
}
const notes=[];
let replaced=null;
const s={
 $:element,pages,status(text,error=false){notes.push({text,error});},confirm(){s.confirms++;return s.consent;},
 clearComparison(){s.cleared=true;},goTo(id){s.went=id;},
 selection:{cleared:false,clear(){this.cleared=true;}},knownRuns:{cleared:false,clear(){this.cleared=true;}},
 ctx:{saved:true},sha:'a'.repeat(64),active:{id:'case'},draft:{edit:1},dirty:true,journalDirty:false,contextDirty:false,
 contextRecord:{label:'Saved'},baselineAcknowledged:true,currentRun:true,sharedNotes:{note:'private'},editorReference:{},
 uiBusy:false,calculating:false,sourceGeneration:4,consent:true,confirms:0,cleared:false,went:null,
 document:{getElementById:id=>byId[id]||null,querySelectorAll:sel=>sel==='main > section'?pages:[]},
 location:{hash:'#scenario'},history:{replaceState(state,title,hash){replaced=hash;s.location.hash=hash;}},
 window:{focus(){s.focused=true;}}
};
function Notice(title,options){Notice.made.push({title,options});this.onclick=null;this.close=()=>{};}
Notice.permission='granted';Notice.made=[];
s.Notification=Notice;
vm.createContext(s);
vm.runInContext(shell,s);

s.showPage('exampleButton');
assert(byId.upload.classes.has('page-current'));
assert(pages.filter(el=>el.classes.has('page-current')).length===1);
assert.equal(s.location.hash,'#exampleButton');
s.showPage('compare');
assert(byId.compare.classes.has('page-current'));
assert(!byId.upload.classes.has('page-current'));
assert.equal(replaced,'#compare');

s.showActivity('Loading the workbook…');
s.showActivity('Checking the workbook…');
assert(!element('activityBar').classes.has('hidden'));
assert.equal(element('activityBarText').textContent,'Checking the workbook…');
s.hideActivity();
assert(!element('activityBar').classes.has('hidden'),'a nested load keeps the bar');
s.hideActivity();
assert(element('activityBar').classes.has('hidden'));

s.notifyCalculationDone('Calculation finished. Fresh Excel verification is still pending.');
assert.equal(element('calcNoticeText').textContent,'Calculation finished. Fresh Excel verification is still pending.');
assert(!element('calcNotice').classes.has('hidden'));
assert.equal(Notice.made.length,1);
assert.equal(Notice.made[0].title,'Calculation finished');

const options=element('workbookSelect').innerHTML;
s.resetWorkspace();
assert.equal(s.confirms,1);
assert.equal(s.ctx,null);
assert.equal(s.sha,'');
assert.equal(s.dirty,false);
assert.equal(s.cleared,true);
assert.equal(s.went,'upload');
assert.equal(s.selection.cleared,true);
assert.equal(element('workbookSelect').innerHTML,options,'saved workbook list stays');
assert.equal(element('workbookSelect').value,'');
assert.match(notes.at(-1).text,/Saved workbooks and scenarios are unchanged/);
assert.equal(s.sourceGeneration,5);

s.ctx=null;s.dirty=false;s.journalDirty=false;s.contextDirty=false;s.confirms=0;
s.resetWorkspace();
assert.equal(s.confirms,0,'an empty screen does not ask again');

s.ctx={saved:true};s.calculating=true;s.confirms=0;const generation=s.sourceGeneration;
s.resetWorkspace();
assert.equal(s.confirms,0);
assert.equal(s.ctx.saved,true);
assert.equal(s.sourceGeneration,generation);
assert.match(notes.at(-1).text,/Wait for the current operation/);

console.log('workspace_pages ok');
