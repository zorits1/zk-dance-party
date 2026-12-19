// ASTRA-009. Companion to Difficulty. Install only on the experimental path.
// Source time for both position and rotation tracks, never for music or scoring.
// Ease into the first / last real sample instead of looping through frame zero.
function clipTime9(s,beat) {
  const m=s.m;
  if(!s.seam9 || s.off || !m.j3n || m.j3n<8)return beat;
  const dt=m.len/m.j3n,last=m.len-dt;
  // Quintic endpoint easing. Slope is 0 outside the clip, 1 in the interior.
  const ease=x=>x<=0?0:x>=1?x:x*x*x*(6+x*(-8+3*x));
  const w=Math.min(.52,m.len/5);
  if(!s.joinPrev9&&beat<w+dt)return dt+w*ease((beat-dt)/w);
  if(!s.joinNext9&&beat>last-dt-w)return last-dt-w*ease((last-dt-beat)/w);
  return beat;
}

function buildChoreo9(a) {
  if(!diffOn(a)||!Difficulty.targets[a.level])return buildChoreo1b(a);
  const variants=new Set();
  for(let alt=0;alt<4;alt++){
    const ch=buildChoreo0({...a,alt});
    if(!ch||ch.custom||ch.torna||ch.segs.some(s=>s.own))return ch;
    const pool=DIFF_POOL.get(ch);
    if(ch.cmode==='dc')return buildChoreo1b(a);
    if(!pool)return null;
    trimQuiet(ch,a);
    const key=ch.segs.map(s=>s.m.id).join('|');
    if(variants.has(key))continue;
    variants.add(key);
    const out=progression9(ch,a,pool);
    if(out){out.diffAlt=alt;return out}
  }
  // No playable object crosses this boundary on failure.
  return null;
}

function progression9(ch,a,pool){
  const level=a.level,tag=LV[level].tag,kid=tag==='k',junior=tag==='j',senior=tag==='s';
  const code=ch.code,targets=Difficulty.targets[level],max=20*(targets.length-[...targets].reverse().findIndex(x=>x>0));
  const endpoints=new WeakMap();
  function sample(m){
    if(endpoints.has(m))return endpoints.get(m);
    const j=m.j3,n=m.j3n;
    let slide=0,support=0;
    for(let i=1;i<n;i++){
      const offset=51*i;
      if(Math.abs(j[offset+46]-j[offset+49])<.06)continue;
      const k=offset+(j[offset+46]<j[offset+49]?45:48);
      slide+=Math.hypot(j[k]-j[k-51],j[k+2]-j[k-49]);support++;
    }
    const value={slide:slide*n/Math.max(1,support)/m.len,first:j.subarray(51,102),last:j.subarray(51*(n-2),51*(n-1))};
    endpoints.set(m,value);return value;
  }
  function distance(left,m,mir){
    if(!left.m.j3||!m.j3)return 0;
    const a=sample(left.m).last,b=sample(m).first;
    let d=0;
    for(let j=0;j<51;j++){
      const k=Math.floor(j/3),flip=!!left.mir!==!!mir;
      const l=flip&&k?j+(k%2?3:-3):j;
      d+=(a[j]-(flip&&j%3===0?-b[l]:b[l]))**2;
    }
    return Math.sqrt(d);
  }
  const ep=a.map?energyProfile(a.map):null,tempo=60/ch.bd;
  const recent=VARI&&!kid?recentCount(a.vid):new Map();
  const random=rng(hashStr(a.vid+'|'+level+'|'+a.bpm));
  const byId=new Map(),designed=new Set();
  const alias=id=>KAT.prof?.moves?.[id]?.base||id;
  const idOf=m=>alias(String(m.id).replace(/_a\d+g?$/,'').replace(/^(F\w*\d)p$/,'$1'));
  const banned=id=>adminBanned(id,code)||MOVEBAN[id]?.all||MOVEBAN[id]?.codes?.[code];
  const denied=new Set(Object.keys(MOVEBAN).filter(banned).map(alias));
  function legal(m){
    if(!m||!m.id||!m.j3||m.j3.length!==51*m.j3n||!m.k?.length||!m.j3n||m.len!==8||m.learned||m.x3||m.phrase||
        banned(m.id)||banned(idOf(m))||denied.has(idOf(m))||m.g==='gJB'||
        (GENRE_BAN[code]||[]).includes(m.g))return false;
    if(kid)return !!(m.designed&&m.lv?.includes('k'));
    if(!m.lv?.includes(tag)||j3Stand(m)!==1)return false;
    if(designed.has(m))return true;
    if(junior&&!(m.jump<.3&&m.trav<.9&&m.e<=2&&m.per>=.5&&m.amp>=.8))return false;
    if(senior&&!(m.jump<.25&&m.trav<1.3&&m.e<=2))return false;
    return true;
  }
  function include(m){
    if(!legal(m)||m.story||m.prop||m.nx||m.pv||m.role&&m.role!=='main')return;
    if(!kid&&!(r2StyleW(m,code)>0))return;
    if(m.bpm&&Math.abs(Math.log(m.bpm/tempo))>Math.log(1.35))return;
    const x=Difficulty.score(m,tempo);
    if(x===null||x>max)return;
    const id=idOf(m);
    if(!byId.has(id))byId.set(id,{m,id,x,b:Difficulty.band(x),speed:moveSp(m),tie:random()});
  }
  for(const m of pool)include(m);
  // Only level-specific, adapted steps may fill shortages. No all-level PRO2 fallback.
  if(!kid)for(const src of MOVES2){
    if(!src.lv.includes(tag)||src.story||src.fin||src.prop||src.travel||src.e>2||
        src.len!==8||banned(src.id)||r2StyleW(src,code)<=0)continue;
    const m=r2Inst(src,code,tag);
    designed.add(m);include(m);
  }
  const options=[...byId.values()],segs=[],uses=new Map(),hooks=new Map();
  const before=Difficulty.audit(ch.segs,level);
  let seniorPoints=0,total=0,run=0,changes=0,reserve=0,prev=null,chorus=0;
  const counts=targets.map(()=>0),limit=tag==='p'?48:24;
  const lo=spQ(.5),hi=spQ(.8);
  for(const s of ch.segs){
    if(s.free){segs.push({...s});prev=null;run=0;continue}
    if(s.m.len!==8||s.bd!==ch.bd)return null;
    const energy=ep?ep(s.start,s.start+8*s.bd):'mid';
    const ramp=prev?Math.max(lo,moveSp(prev.m)*(energy==='hot'?3:1.7)):Infinity;
    const speedLimit=energy==='hot'?Math.min(ramp,hi):ramp;
    const original=idOf(s.m);
    const key=s.sec==='chorus'?chorus++%4:-1;
    if(key<0)chorus=0;
    const hook=hooks.get(key);
    const first=total<16,ending=s.sec==='outro';
    let best=null,cost=Infinity;
    const extras=[];
    if(legal(s.m)&&(!s.m.nx&&!s.m.pv||kid)&&(!s.m.role||s.m.role==='main')){
      const x=Difficulty.score(s.m,tempo);
      if(x!==null&&x<=max)extras.push({m:s.m,id:original,x,b:Difficulty.band(x),speed:moveSp(s.m),tie:0});
    }
    // Gradually ease the next choice if Senior has averaged above band one.
    const relief=senior&&total?Math.min(1,Math.max(0,(seniorPoints/total-20)/5)):0;
    for(const c of options.concat(extras)){
      const {id,m,b,x,speed}=c;
      if(speed>speedLimit||b>=3&&run+8>limit)continue;
      const matches=energyOK(m,energy);
      if(!matches&&(energy!=='hot'||x>40))continue;
      const count=uses.get(id)||0;
      const same=prev&&idOf(prev.m)===id;
      const deficit=(total+8)*targets[b]/100-counts[b];
      const repeat=prev&&idOf(ch.segs[segs.length-1].m)===original;
      let v=-deficit*.55+c.tie*.8+count*(junior?3.5:1.45)+.6*(recent.get(moveBase(m))||0);
      // Prefer opposite quartiles within a band without changing the quota or score.
      if(junior||senior)v+=Math.abs(x-20*b-(junior?15:5))*(junior ? .18 : .32);
      if(relief)v+=relief*x*.25;
      if(!matches)v+=24;
      if(!targets[b])v+=15;
      if(first||ending)v+=x/23;
      if(b>=3)v+=run/12;
      if(m===s.m)v-=m.story||m.prop?30:3;
      if(hook===id)v-=10;
      const pair=(junior||senior||tag==='p')&&total%16===8;
      if(same)v+=pair&&count<=2?-12:repeat&&count<2&&!junior?-3:10;
      else if(pair&&prev&&count<2)v+=1;
      if(tag==='p')v+=3*sample(m).slide;
      if(tag==='h'&&!count)v-=7.5;
      if(designed.has(m)&&!junior&&!senior)v+=2;
      if(prev){
        v+=Difficulty.edge(prev,{...s,m});
        v+=distance(prev,m,s.mir)*(junior?3.5:tag==='p'?3:1.55);
        const g=mgOn()?mgScore(prev.m,m,prev.mir,s.mir):-1;
        if(g>=0)v+=(50-g)*.04;
      }
      if(v<cost){best=c;cost=v}
    }
    if(!best)return null;
    const {id,m,x,b}=best;
    if(!energyOK(m,energy))reserve++;
    if(key>=0&&!hook)hooks.set(key,id);
    uses.set(id,(uses.get(id)||0)+1);
    if(senior)seniorPoints+=8*x;
    counts[b]+=8;total+=8;run=x>60?run+8:0;
    if(m!==s.m)changes++;
    prev={...s,m,nm:m._nm2||m.name,off:0};
    segs.push(prev);
  }
  const after=Difficulty.audit(segs,level);
  if(!after.beats||after.unknown||after.above||after.longest>limit)return null;
  const back=ch.back?.segs.map(s=>({...s}));
  for(let i=0;i<segs.length;i++){
    const s=segs[i],old=ch.segs[i];
    s.seam9=true;
    const left=segs[i-1];
    if(left&&left.m.nx===s.m&&!!left.mir===!!s.mir&&
       Math.abs(left.start+left.m.len*left.bd-s.start)<.02){
      left.joinNext9=true;s.joinPrev9=true;
    }
    if(back&&old.m!==s.m){
      const b=back.find(x=>Math.abs(x.start-s.start)<.02);
      if(b&&b.m===old.m){b.m=s.m;b.off=0;b.seam9=true}
    }
  }
  const main=finalizeChoreo({...ch,segs,noLive:true,_groups:null,_pictos:null});
  if(back)main.back=finalizeChoreo({...ch.back,segs:back,_groups:null,_pictos:null});
  main.difficulty={before,after,changes,reserve,unresolved:[]};
  main.chorusNames=segs.filter(s=>s.sec==='chorus').slice(0,4).map(s=>s.nm||s.m.name);
  if(main.pal)main.pal={...main.pal,C:segs.filter(s=>s.sec==='chorus').slice(0,4).map(s=>s.m),
    N:segs.filter(s=>!s.free&&s.sec!=='chorus').map(s=>s.m)};
  return main;
}
