const assert=require('node:assert/strict');
const D=require('../../tools/choreo/difficulty.js');
const bands=[0,20,21,40,41,60,61,80,81,100].map(D.band);
assert.deepEqual(bands,[0,0,1,1,2,2,3,3,4,4]);
for(const [level,target] of Object.entries(D.targets)){
  assert.equal(target.reduce((a,b)=>a+b),100);
  assert.equal(target.length,5);
}
function move(id,amplitude){
  const n=96,j3=new Float32Array(51*n);
  for(let i=0;i<n;i++){
    const put=(k,x,y,z)=>j3.set([x,y,z],i*51+k*3);
    const v=amplitude*Math.sin(i*.7);
    put(5,.4,1,0);put(6,-.4,1,0);
    put(9,v,1+v,v);put(10,-v,1-v,-v);
    put(15,.2+v,-1+v,0);put(16,-.2-v,-1-v,0);
  }
  return {id,j3,j3n:n,len:8};
}
const easy=move('easy',0),hard=move('hard',1),mid=move('mid',.09);
const seg=(m,i)=>({m,start:i*4,bd:.5});
assert.ok(D.score(hard,110)>60);
assert.ok(D.score(mid,80)<D.score(mid,140));
assert.equal(D.score({},110),null);
assert.equal(D.score(easy,0),null);
assert.ok(D.edge(seg(hard,0),seg(easy,1))>0);
const ch={level:'kid',segs:[seg(hard,0),{...seg(hard,1),mir:true},{...seg(hard,2),free:true}]};
const opts={pool:[easy],adapt:m=>m,allowed:()=>true,compatible:()=>true};
const fit=D.plan(ch,opts);
assert.equal(fit.after.above,0);
assert.equal(fit.before.above,16);
assert.equal(fit.changes,2);
assert.equal(fit.segs[1].mir,true);
assert.equal(fit.segs[2].m,hard);
assert.equal(ch.segs[0].m,hard);
assert.deepEqual(D.plan(ch,opts),fit);
for(const patch of [{pool:[]},{allowed:()=>false},{compatible:()=>false},{pool:[{...easy,len:4}]}])
  assert.deepEqual(D.plan(ch,{...opts,...patch}).unresolved,[0,1]);
for(const patch of [{custom:true},{torna:true},{segs:[{...seg(hard,0),own:true}]}])
  assert.equal(D.plan({...ch,...patch},opts),null);
for(const level of Object.keys(D.targets)){
  const a=D.audit([{...seg(easy,0),m:{...easy,len:4}},seg(hard,1)],level);
  assert.equal(a.beats,12);
  assert.equal(a.counts[0],4);
  assert.equal(a.longest,8);
}
console.log('Difficulty scoring, limits, duration, exclusions and repeat groups passed');
