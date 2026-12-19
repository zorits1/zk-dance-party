// ASTRA-008. Pure planning code, no renderer or network dependencies.
const Difficulty = (() => {
  const targets = {
    kid:[90,10,0,0,0], junior:[45,40,15,0,0], senior:[50,40,10,0,0],
    halado:[5,30,45,20,0], profi:[0,10,25,45,20]
  };
  const ceiling=t=>t.reduce((a,x,i)=>x?i:a,0);
  const weights=[20,20,15,10,10,10,10,5];
  const clamp=(x,a=0,b=1)=>Math.min(b,Math.max(a,x));
  const cache=new WeakMap(),rated=new WeakMap();
  const base=m=>String(m.id).replace(/_a\d+g?$/,'');
  const band=x=>Math.max(0,Math.ceil(x/20)-1);
  function features(m) {
    if(cache.has(m)) return cache.get(m);
    const J=m.j3,n=m.j3n,L=m.len||8;
    if (!J || n<4 || J.length!==51*n || !Number.isInteger(n)) return null;
    const stride=Math.max(1,Math.round(n/(4*L))),dt=stride*L/n;
    const at=(i,k,d)=>J[i*51+3*k+d];
    const mid=(i,k,d)=>(at(i,k,d)+at(i,k+1,d))/2;
    const dist=(x,y,z)=>Math.sqrt(x*x+y*y+z*z);
    let scale=0,floor=Infinity;
    for(let i=0;i<n;i+=stride){
      const diff=d=>mid(i,5,d)-mid(i,11,d);
      scale+=dist(diff(0),diff(1),diff(2));
      floor=Math.min(floor,at(i,15,1),at(i,16,1));
    }
    scale/=Math.ceil(n/stride);
    if(!(scale>0))return null;
    const rel=(i,k,d)=>(at(i,k,d)-mid(i,11,d))/scale;
    const pose=i=>[9,10,15,16].flatMap(k=>[rel(i,k,0),rel(i,k,1),rel(i,k,2)]);
    const support=i=>clamp((at(i,16,1)-at(i,15,1))/scale*5,-1,1);
    const yaw=i=>Math.atan2(at(i,5,2)-at(i,6,2),at(i,5,0)-at(i,6,0));
    let feet=0,coord=0,off=0,speed=0,balance=0,turn=0,jump=0,novel=0,count=0;
    for(let i=stride;i<n;i+=stride){
      const prev=i-stride;
      const travel=(k,j)=>{const d=a=>rel(i,k,a)-rel(j,k,a);return dist(d(0),d(1),d(2))};
      const v=k=>travel(k,prev)/dt;
      const a=v(9),b=v(10),l=v(15),r=v(16),f=(l+r)/2,h=(a+b)/2;
      feet+=f+.35*Math.abs(support(i)-support(prev));
      coord+=Math.min(f,h)+.25*(Math.abs(a-b)+Math.abs(l-r));
      const pulse=f+h;
      off+=pulse*(1-Math.cos(2*Math.PI*(i-stride/2)*L/n))/2;
      speed+=pulse;
      balance+=Math.abs((mid(i,15,0)-mid(i,11,0))/scale)+.25*Math.abs(support(i));
      turn+=Math.abs(Math.sin((yaw(i)-yaw(prev))/2))*2/dt;
      jump=Math.max(jump,(Math.min(at(i,15,1),at(i,16,1))-floor)/scale);
      const lag=Math.round(2*n/L);
      if(i>=lag)novel+=(travel(9,i-lag)+travel(10,i-lag)+travel(15,i-lag)+travel(16,i-lag))/4;
      count++;
    }
    const raw=[feet/count,coord/count,speed?off/speed:0,speed/count,balance/count,turn/count,jump,novel/count];
    if(!raw.every(Number.isFinite))return null;
    const out={raw,first:pose(0),last:pose(n-1),start:support(0),end:support(n-1)};
    cache.set(m,out);
    return out;
  }
  // Approximation for the legacy 2D keyframe library only.
  function angles(m) {
    if(!Array.isArray(m.k)||m.k.length<2)return null;
    let foot=0,arm=0,turn=0,shift=0,off=0;
    for(let i=1;i<m.k.length;i++){
      const [beat,q]=m.k[i],p=m.k[i-1][1];
      const change=k=>Math.abs((q[k]||0)-(p[k]||0));
      const f=change('lT')+change('rT')+change('lS')+change('rS');
      const h=change('lU')+change('rU')+change('lF')+change('rF');
      foot+=f;arm+=h;turn+=change('lean');shift+=change('x');
      if(beat%1)off+=f+h;
    }
    const L=m.len||8;
    return [foot/L/110,Math.min(foot,arm)/L/110,off/(arm+foot||1),
      (arm+foot)/L/125,shift/L,turn/L/45,m.jump||0,1-(m.per??.65)];
  }
  // Common anchors across all levels. Effective tempo already includes half-time.
  function score(m,bpm) {
    if(!Number.isFinite(bpm)||bpm<=0)return null;
    const old=rated.get(m);
    if(old&&old.bpm===bpm)return old.score;
    const f=features(m),raw=f?f.raw:angles(m);
    if(!raw||!raw.every(Number.isFinite))return null;
    const lo=[.14,.16,.42,.4,.06,.07,.02,.12],hi=[1.6,1.55,.61,3.35,.42,1,.48,.72];
    const parts=raw.map((v,i)=>clamp((v-lo[i])/(hi[i]-lo[i])));
    const sum=parts.reduce((s,v,i)=>s+v*weights[i],0);
    const value=Math.round(clamp((sum-43)*1.32+45+18*Math.log2(bpm/110),0,100));
    rated.set(m,{bpm,score:value});
    return value;
  }
  function edge(a,b) {
    if(!a||!b||a.free||b.free||a.start+a.bd*a.m.len<b.start-.02)return 0;
    const x=features(a.m),y=features(b.m);
    if(!x||!y)return 0;
    const flip=!!a.mir!==!!b.mir;
    let gap=0;
    for(let k=0;k<12;k++){
      const j=flip?3*(Math.floor(k/3)^1)+k%3:k;
      gap+=(x.last[k]-y.first[j]*(flip&&k%3===0?-1:1))**2;
    }
    return clamp((Math.sqrt(gap/4)*.65+Math.abs(x.end-(flip?-y.start:y.start))*.18)*.55/b.bd);
  }
  function audit(segs,level) {
    const target=targets[level],counts=[0,0,0,0,0],seen=new Set();
    let beats=0,points=0,unknown=0,above=0,run=0,longest=0,combination=0,prev;
    for(const s of segs){
      if(s.free){prev=null;run=0;continue}
      const x=score(s.m,60/s.bd),n=s.m.len;
      if(x==null){unknown+=n;prev=null;run=0;continue}
      const b=band(x),id=base(s.m);
      counts[b]+=n;beats+=n;points+=x*n;
      if(b>ceiling(target))above+=n;
      run=b>=3?run+n:0;longest=Math.max(longest,run);
      combination+=n*clamp(x+10*edge(prev,s)+(seen.has(id)?0:4)+Math.max(0,run/8-2)*2,0,100);
      seen.add(id);prev=s;
    }
    const pct=counts.map(n=>beats?100*n/beats:0);
    return {counts,beats,pct,unknown,above,longest,unique:seen.size,
      mean:beats?points/beats:null,complexity:beats?combination/beats:null,
      deviation:beats?pct.reduce((s,v,i)=>s+Math.abs(v-target[i]),0)/2:null};
  }
  // Group repeated cues, including mirrored versions and simplified teaching passes.
  // Never expand the host-approved pool. Return a new plan for the host to finalize.
  function plan(ch,options){
    const {level}=ch,target=targets[level];
    if(!target||ch.torna||ch.custom||!ch.segs.length||ch.segs.some(s=>s.own))return null;
    const {pool,allowed,adapt,compatible}=options;
    const segs=ch.segs.map(s=>({...s})),groups=new Map();
    const before=audit(segs,level),max=ceiling(target);
    const goal=target.map(v=>v*before.beats/100),used=goal.map(()=>0),seen=new Set();
    const charge=s=>{const x=score(s.m,60/s.bd);if(x!=null)used[band(x)]+=s.m.len;seen.add(base(s.m))};
    segs.forEach((s,i)=>{
      if(s.free)return;
      const over=score(s.m,60/s.bd)>20*(max+1);
      if(s.m.phrase||s.role||s.m.learned||s.m.x3||(!over&&(s.m.story||s.m.prop||s.m.nx||s.m.pv))){
        charge(s);return;
      }
      const key=base(s.m)+'/'+s.m.len;
      if(!groups.has(key))groups.set(key,[]);
      groups.get(key).push(i);
    });
    let changes=0,unresolved=[],rescued=0;
    for(const ids of groups.values()){
      const first=ids[0],orig=segs[first],stage=first/segs.length;
      let best=null;
      for(const candidate of [null,...pool]){
        if(candidate && (candidate.len!==orig.m.len||candidate.nx||candidate.pv))continue;
        const id=base(candidate||orig.m);
        const add=[0,0,0,0,0],moves=[];
        let penalty=candidate?(seen.has(id)?2.4:.38):0,valid=true;
        for(const i of ids){
          const s=segs[i],m=candidate?adapt(candidate,s):s.m;
          if(!m||m.len!==s.m.len||!allowed(m,s,!!candidate)){valid=false;break}
          const x=score(m,60/s.bd);
          if(x==null||band(x)>max){valid=false;break}
          const t={...s,m},prev=ids[moves.length-1]===i-1?moves[moves.length-1]:segs[i-1];
          if(candidate&&!compatible(prev,t,segs[i+1])){valid=false;break}
          add[band(x)]+=m.len;
          penalty+=.38*edge(prev,t)+.25*edge(t,segs[i+1]);
          if(!target[band(x)])penalty+=4;
          if(level==='profi'&&band(x)>=3&&goal[band(x)]>used[band(x)])
            penalty-=band(x)===4?1.9:1.15;
          if((level==='junior'||level==='senior')&&band(x)===2)penalty+=.65;
          if(i<segs.length*.18||s.sec==='outro')penalty+=x/45;
          if(i>=2&&band(x)>=3){
            const last=moves[moves.length-1];
            const prior=last&&last.start===segs[i-1].start?last:segs[i-1];
            if(!prior.free&&score(prior.m,60/prior.bd)>60&&score(segs[i-2].m,60/segs[i-2].bd)>60)
              penalty+=level==='profi'?1.1:4;
          }
          moves.push(t);
        }
        if(!valid)continue;
        for(let b=0;b<5;b++){
          const deficit=goal[b]-used[b];
          penalty+=(Math.abs(deficit-add[b])-Math.abs(deficit))/8;
          penalty-=.8*Math.min(add[b],Math.max(0,deficit))/Math.max(8,before.beats)*10;
          if(stage<.25)penalty+=add[b]*b*.035;
        }
        if(!best||penalty<best.penalty)best={penalty,moves};
      }
      // If the same replacement cannot serve all repetitions, prioritize the level limit.
      if(!best){
        for(const i of ids){
          const s=segs[i],x=score(s.m,60/s.bd);
          if(x!==null&&band(x)<=max&&allowed(s.m,s,false)){charge(s);continue}
          let choice=null,lowest=Infinity;
          for(const m of pool){
            if(m.len!==s.m.len||m.nx||m.pv||!allowed(m,s,true,true))continue;
            const y=score(m,60/s.bd);
            if(y===null||band(y)>max||!compatible(segs[i-1],{...s,m},segs[i+1],true))continue;
            const cost=y+10*edge(segs[i-1],{...s,m})+(seen.has(base(m))?8:0);
            if(cost<lowest){lowest=cost;choice=m}
          }
          if(choice){s.m=choice;s.nm=choice.name;s.off=0;changes++;rescued++}
          else unresolved.push(i);
          charge(s);
        }
        continue;
      }
      ids.forEach((i,j)=>{
        const s=segs[i],m=best.moves[j].m;
        if(s.m!==m){s.m=m;s.nm=m._nm2||m.name;s.off=0;changes++}
        charge(s);
      });
    }
    return {segs,before,after:audit(segs,level),changes,unresolved,rescued};
  }
  return {features,targets,band,score,edge,audit,plan};
})();
if(typeof module!=='undefined')module.exports=Difficulty;
