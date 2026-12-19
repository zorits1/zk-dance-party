// Offline comparison on the #155 host. Only transforms an in-memory copy.
const fs=require('node:fs'),assert=require('node:assert/strict');
const read=f=>fs.readFileSync(f,'utf8');
const variant=process.argv[3]||'on';
const html=variant==='old'?read('index.html'):require('node:child_process').execFileSync(
  process.env.PYTHON||'python',['tools/choreo/progression_patch.py','--preview'],{encoding:'utf8',maxBuffer:8000000});
const part=(start,end)=>html.slice(html.indexOf(start),html.indexOf(end,html.indexOf(start)));
const context={assert,variant,window:{addEventListener(){}},location:{search:''},setTimeout:()=>0,document:{getElementById:()=>null,querySelector:()=>null,addEventListener(){}},fetch:async p=>({ok:fs.existsSync(p),json:async()=>JSON.parse(read(p)),arrayBuffer:async()=>Uint8Array.from(fs.readFileSync(p)).buffer})};
const ls=new Map();context.localStorage={getItem:k=>ls.get(k)||null,setItem:(k,v)=>ls.set(k,v)};
context.window.fetch=context.fetch;
let src=part('const $=s=>document.querySelector(s);','function poseAt(ch,t)')+part('const PAIRS=[[1,2]', '  const SKEL0=');
let qa=read('tests/browser/choreo_qa.py').split('JS = r"""')[1].split('"""')[0];
const mode=process.argv[2]||'qa';
assert.ok(['qa','bench','seam','guard'].includes(mode));
assert.ok(['on','mx','old'].includes(variant));
assert.ok(variant!=='old'||mode==='qa');
let test='return ('+qa+')([[["Pop",118],["Hip-hop / Rap",96],["Latin / Reggaeton",100],["House",124],["Disco / Funk",110],["R&B",88]],["kid","junior","senior","halado","profi"]])';
if(mode==='bench')test=bulk.toString().slice(bulk.toString().indexOf('{')+1,-1);
if(mode==='seam')test=seams.toString().slice(seams.toString().indexOf('{')+1,-1);
if(mode==='guard')test=guards.toString().slice(guards.toString().indexOf('{')+1,-1);
if(variant==='mx')src+='\nKAT.mainMx=true;';
if(mode==='guard')src+='\nfunction storage9(lib,level,curVid,analysis,vidDur,learnApproved,MMFRESH,LFRESH){const planKey=()=>"test9",fbUrl=()=>null;'+
  part('function lockPlan(ch,st){','// lejátszás garantálása:')+'\nreturn lockPlan}';
new Function(...Object.keys(context),src+'\nreturn (async()=>{zkGateOpen();await Promise.all([loadPro2(),loadPro(),katLoad(),mgLoad()]);assert.ok(await loadProRot());assert.ok(await loadProPhrases());assert.ok(MG.ok&&KAT.ok);'+test+'})()')(...Object.values(context)).then(x=>{
  console.log(JSON.stringify(x));
  if(mode==='qa'&&variant!=='old'){
    assert.equal(x.fb.length,45);
    for(const f of x.fb){
      assert.equal(f.above,0);
      assert.equal(f.res,f.fz==='fail'?'nem indul':f.fz);
    }
    const base=JSON.parse(read('tests/choreo_qa_baseline.json'));
    for(const trial of x.hard||[])assert.ok(trial.above===0&&trial.res==='ok',JSON.stringify(trial));
    for(const [lv,d] of Object.entries(x.diff)){
      assert.equal(d.plans,12);
      assert.equal(d.above+d.unknown+d.blocked,0);
      if(!base[lv])continue;
      for(const k of ['bnd','spike','jerkB','rotB','skate'])
        assert.ok(x[lv][k]<=base[lv][k]*1.10+.001,lv+' '+k);
      assert.ok(x[lv].uniq>=base[lv].uniq*.90-.001,lv+' uniq');
    }
    assert.ok(x.kid.jerkB<=7.085&&x.junior.uniq>=.412&&x.halado.rotB<=1.911);
    assert.ok(x.diff.profi.longestHard<=48);
  }
}).catch(e=>{console.error(e);process.exitCode=1});

function bulk(){
  const styles=['House','Deep House','Techno','EDM','Hip-hop / Rap','Trap','R&B','Pop','Rock','Metal','Latin / Reggaeton','Disco / Funk','Retro'];
  const res={},paired=new Map();
  for(const level of Object.keys(Difficulty.targets)){
   let n=0,above=0,longest=0,failed=[],counts=[0,0,0,0,0],beats=0,alt=0,mx=new Set();
   for(const style of styles)for(let i=0;i<6;i++){
   const a={level,style,vid:style+i,bpm:90+9*i,t0:0,duration:150,energy:1+i%3,map:i%2?{e:Array.from({length:150},(_,i)=>1+.52*Math.sin(i/9))}:null};
   const ch=buildChoreo1(a);
   if(!ch||ch.diffBlocked){failed.push([style,i]);continue}
   const y=Difficulty.audit(ch.segs,level);assert.ok(ch.difficulty);n++;beats+=y.beats;above+=y.above+y.unknown;longest=Math.max(longest,y.longest);
   if(level==='junior'||level==='senior'){
     const key=style+':'+i;
     if(!paired.has(key))paired.set(key,{});
     paired.get(key)[level]=y.mean;
   }
   y.counts.forEach((v,j)=>counts[j]+=v);if(ch.diffAlt)alt++;
   for(const s of ch.segs)if(!s.free&&s.m.role==='main')mx.add(s.m.id);
   }
   res[level]={n,above,longest,failed,alt,mx:mx.size,pct:counts.map(x=>Math.round(x/beats*100))};
  }
  for(const [level,r] of Object.entries(res)){
    assert.equal(r.n,78,level+' '+JSON.stringify(r.failed));
    assert.equal(r.above,0);
    assert.ok(r.longest<=(level==='profi'?48:24));
  }
  const gaps=[...paired].map(([key,v])=>({key,gap:v.junior-v.senior}));
  assert.equal(gaps.length,78);
  assert.ok(gaps.every(v=>Number.isFinite(v.gap)));
  const mean=gaps.reduce((sum,v)=>sum+v.gap,0)/gaps.length;
  const exceptions=gaps.filter(v=>v.gap<=0);
  // Compare with the pre-change #156 sample, independently of the browser gate.
  if(variant==='on'){
    assert.ok(mean>3.1 && exceptions.length<17,JSON.stringify({mean,exceptions}));
  }
  return {...res,comparison:{mean,exceptions}};
}

function seams(){
  const clips=PRO2RAW.filter(m=>m.role==='main'&&m.id.startsWith('MX'));
  assert.equal(clips.length,75);
  const refs=PRO2RAW.filter(m=>m.rq&&m.kind==='m');
  const v=[];
  for(const m of clips){
    const pair=[refs[v.length%refs.length],m,refs[(v.length+1)%refs.length]];
    const scores=[];
    for(const enabled of [false,true]){
      const ch={segs:pair.map((m,i)=>({m,start:i*4,bd:.5,seam9:enabled}))};
      let peak=0;
      for(const t of [4,8]){
        const poses=[];
        for(let k=-45;k<=45;k++){
          const p=pos3dRaw(ch,t+k/60);
          poses.push(p);
          if(poses.length<4)continue;
          const [a,b,c,d]=poses;
          let z=0;
          for(let l=0;l<51;l++)z+=(d[l]-3*c[l]+3*b[l]-a[l])**2;
          peak=Math.max(peak,Math.sqrt(z)*60**3);poses.shift();
        }
      }
      assert.ok(Number.isFinite(peak));scores.push(peak)
    }
    v.push([m.id,...scores])
  }
  const avg=i=>v.reduce((n,x)=>n+x[i],0)/v.length;
  return {n:v.length,old:avg(1),next:avg(2),worse:v.filter(x=>x[2]>x[1]*1.1).map(x=>x[0])}
}

function guards(){
  const a={vid:'guard',level:'junior',bpm:108,t0:0,duration:150,style:'House',energy:2};
  const raw=Array.from({length:4},(_,alt)=>buildChoreo0({...a,alt}));
  const sig=ch=>ch.segs.map(s=>s.m.id).join('|');
  assert.equal(new Set(raw.map(sig)).size,4,'lost alternative seed');
  assert.ok(raw.every(ch=>DIFF_POOL.has(ch)));
  const one=buildChoreo9(a);
  assert.ok(one&&one.difficulty&&!one.difficulty.after.above);
  assert.equal(sig(one),sig(buildChoreo9(a)));
  const accepted=buildChoreo1(a);
  assert.ok(accepted.progression9&&accepted.noLive);
  let saved=null;
  const store={get:()=>saved,put:r=>{saved=r}};
  const lock=ok=>storage9(store,a.level,a.vid,a,a.duration,ok,true,true);
  lock(()=>true)(accepted,a.style);
  assert.ok(saved.plans.test9);
  const loaded=buildChoreo1(a);
  lock(()=>true)(loaded,a.style);
  assert.ok(loaded.locked&&loaded.segs.every(s=>s.seam9));
  assert.equal(sig(loaded),sig(accepted));
  const revoked=buildChoreo1(a);
  let checked=0;
  lock(()=>{checked++;return false})(revoked,a.style);
  assert.ok(checked>0&&!revoked.locked);
  saved.plans.test9.s[0][1]='bogus';
  const corrupt=buildChoreo1(a);
  lock(()=>true)(corrupt,a.style);
  assert.ok(!corrupt.locked&&corrupt.segs[0].m.id!=='bogus');
  qs.set('progression','0');
  assert.equal(useProgression9(a),false);
  qs.delete('progression');
  const banned=one.segs.find(s=>!s.free).m.id;
  MOVEBAN[banned]={all:true};
  const other=buildChoreo9(a);
  assert.ok(other&&!other.segs.some(s=>!s.free&&s.m.id===banned));
  MOVEBAN={};
  const ch=raw[0],snapshot=sig(ch);
  const all=[...MOVES2,...PRO2,...PRO2RAW,...ch.segs.map(s=>s.m)];
  for(const m of all)MOVEBAN[m.id]={all:true};
  assert.equal(progression9(ch,a,DIFF_POOL.get(ch)),null);
  assert.equal(sig(ch),snapshot);
  MOVEBAN={};
  const row={m:{len:8,j3n:96},seam9:true};
  let last=-Infinity;
  for(let i=-100;i<=900;i++){
    const t=clipTime9(row,i/100);
    assert.ok(t>=last-1e-10&&t>0&&t<8);last=t;
  }
  assert.equal(clipTime9({...row,seam9:false},-1),-1);
  assert.equal(clipTime9({...row,joinNext9:true},8.1),8.1);
  assert.equal(clipTime9({...row,joinPrev9:true},-.2),-.2);
  return 'Alternative seeds, deterministic plan, bans, no-solution handling and boundary time passed';
}
