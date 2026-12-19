// Run from the repository root. No browser, remote requests or writes.
const fs=require('node:fs'),vm=require('node:vm'),assert=require('node:assert/strict');
const html=fs.readFileSync('index.html','utf8');
const read=p=>JSON.parse(fs.readFileSync(p,'utf8'));
const env={Difficulty:require('./difficulty.js'),assert,console,atob,btoa,URLSearchParams,
  location:{search:''},navigator:{},performance,setTimeout:()=>0,
  document:{getElementById:()=>null,querySelector:()=>null,addEventListener(){}},
  fetch:async p=>({ok:fs.existsSync(p),json:async()=>read(p)})};
env.window=env;env.addEventListener=()=>{};
const begin=html.indexOf('const $=s=>document.querySelector(s);'),end=html.indexOf('function backTrack(');
assert.ok(begin>=0&&end>begin);
const anchor='ch.entryExit=entryExit;';
const src=html.slice(begin,html.indexOf('\n',end));
assert.equal(src.split(anchor).length,2);
const host=fs.readFileSync('tools/choreo/difficulty_host.js','utf8');
async function benchmark(){
  zkGateOpen();
  await Promise.all([loadPro2(),loadPro(),katLoad()]);
  assert.ok(KAT.ok&&PRO2.length&&PRO.length);
  const library=[...PRO2,...PRO,...MOVES2.map(m=>r2Inst(m,'pop','h')),...DANCE];
  const scored=library.filter(m=>Number.isFinite(Difficulty.score(m,110))).length;
  assert.equal(scored,library.length);
  const styles=['House','Deep House','Techno','EDM','Hip-hop / Rap','Trap','R&B','Pop','Rock','Metal','Latin / Reggaeton','Disco / Funk','Retro'];
  const results={};
  for(const level of Object.keys(Difficulty.targets)){
    let before=0,after=0,oldError=0,error=0,above=0,prior=0,beats=0,blocked=0,n=0;
    const counts=[0,0,0,0,0];
    for(const style of styles)for(let i=0;i<6;i++){
      const a={level,style,vid:style+i,bpm:90+9*i,t0:0,duration:150,energy:1+i%3,
        map:i%2?{e:Array.from({length:150},(_,i)=>1+.52*Math.sin(i/9))}:null};
      const ch=buildChoreo1(a);
      const old=ch.segs,judges=ch.judges.length;
      const fit=fitDifficulty(ch,a,ch.pool);
      assert.ok(fit&&fit.before.beats>0);
      if(fit.blocked){
        blocked++;
        assert.equal(ch.segs,old);
        console.log('Blocked',level,style,i,fit.unresolved,fit.after.above);
        continue;
      }
      const x=fit.before,y=Difficulty.audit(ch.segs,level);
      assert.deepEqual(fit.after,y);
      assert.equal(ch.judges.length,judges);
      assert.equal(ch.segs.length,old.length);
      ch.segs.forEach((s,j)=>{
        assert.equal(s.start,old[j].start);
        assert.equal(s.m.len,old[j].m.len);
        if(s.free)assert.equal(s.m,old[j].m);
      });
      assert.equal(y.unknown+y.above,0);
      before+=x.mean;after+=y.mean;oldError+=x.deviation;error+=y.deviation;
      n++;beats+=y.beats;above+=y.above;prior+=x.above;
      y.counts.forEach((v,j)=>counts[j]+=v);
    }
    const avg=x=>+(x/n).toFixed(2);
    results[level]={n,blocked,beats,before:avg(before),after:avg(after),oldError:avg(oldError),
      error:avg(error),prior,above,pct:counts.map(v=>+(100*v/beats).toFixed(1))};
    assert.ok(n>0&&error<oldError);
  }
  console.log(JSON.stringify({scored,results},null,2));
  const {kid,junior,halado,profi,senior}=results;
  assert.ok(kid.after<junior.after&&junior.after<halado.after&&halado.after<profi.after&&senior.after<halado.after);
}
vm.runInNewContext(src.replace(anchor,anchor+'ch.pool=teach;')+'\n'+host+'\n('+benchmark.toString()+')()',env)
  .catch(e=>{console.error(e);process.exitCode=1});
