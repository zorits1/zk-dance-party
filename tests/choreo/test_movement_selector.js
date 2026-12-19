const assert = require('node:assert/strict');
const S = require('../../tools/choreo/movement_selector.js');
const profiles = require('../../data/choreo/movement_profiles_v1.json');
const sample = {id:'a',lv:'hp',st:'pop:5',len:8,e:2,bpm:120};
const make = patch=>({...sample,...patch});
const q = {style:'pop',tag:'h',length:8,bpm:120,energy:2,banned:()=>false,
  approved:()=>false,allowed:()=>true,related:{},genreBan:{}};
const create = libs=>S.catalog(libs,profiles);
const count = (rows,patch)=>S.candidates(rows,{...q,...patch}).length;
const rows=create({PRO2:[make({role:'main'}),make({id:'i',role:'intro'}),
  make({id:'o',role:'outro'}),make({id:'f',kind:'f'})]});
assert.equal(count(rows),1);
assert.equal(count(rows,{role:'intro'}),1);
for(const patch of [{tag:'k'},{tag:'s'},{tag:'j'},{style:'house'},{bpm:75},{length:4},
  {allowed:()=>false},{banned:()=>true}]) assert.equal(count(rows,patch),0);
const sources=create({DANCE:[sample],MOVES2:[sample],PRO:[sample],LEARNED:[sample]});
assert.equal(count(sources),3);
assert.equal(count(sources,{approved:()=>true}),4);
assert.equal(count(sources,{approved:()=>true,banned:id=>id==='a'}),0);
assert.throws(()=>create({DANCE:[sample,sample]}));
const group=create({PRO2:[make({g:'gKR'})]});
assert.equal(count(group,{genreBan:{pop:['gKR']}}),0);
const aliases=create({PRO2:['MX8ab96000','MX8ab96000v2'].map(id=>make({id,st:'hiphop:5'}))});
assert.equal(count(aliases,{style:'hiphop'}),1);
assert.equal(count(aliases,{style:'hiphop',banned:id=>id.endsWith('v2')}),0);
const all=create({DANCE:Array.from({length:35},(_,i)=>make({id:String(i)}))});
const used=new Set();
for(let i=34;i>=0;i--)
  assert.equal(S.replacement(all,q,()=>true,()=>.999999,used).m.id,String(i));
assert.equal(S.replacement(all,q,()=>true,()=>0,used),null);
assert.equal(S.replacement(all,q,()=>false,()=>0,new Set()),null);
assert.equal(S.pick(S.candidates(all,q),()=>0,new Set(),{},()=>0),null);
assert.equal(S.candidates(all,{...q,recent:new Map([['DANCE/0',1]])})[0].weight,.45);
console.log('Selection and replacement checks passed');
