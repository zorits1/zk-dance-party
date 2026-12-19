// Include next to buildChoreo1, with Difficulty and the game's own helpers in scope.
function fitDifficulty(ch,a,pool) {
  if(!ch||!pool||!ch.pro2||ch.cmode==='dc'||!ch.segs.length)return null;
  const tag=LV[a.level].tag,code=ch.code,ep=a.map?energyProfile(a.map):null;
  const banned=id=>adminBanned(id,code)||!!(MOVEBAN[id]&&(MOVEBAN[id].all||(MOVEBAN[id].codes||{})[code]));
  const designed=new Set();
  const valid=m=>{
    if(!m.k||!m.k.length||m.learned||m.x3||m.story||m.prop||m.phrase)return false;
    const id=m.id.replace(/_a\d+g?$/,'');
    if(banned(m.id)||banned(id)||m.g==='gJB'||(GENRE_BAN[code]||[]).includes(m.g))return false;
    if(tag==='k')return !!(m.kid||m.designed&&String(m.lv).includes('k'));
    if(!String(m.lv).includes(tag))return false;
    if(!m.designed&&j3Stand(m.simple?Object.getPrototypeOf(m):m)!==1)return false;
    if(designed.has(m))return true;
    if(tag==='j'&&!(m.jump<.3&&m.trav<.9&&m.e<=2&&m.per>=.5&&m.amp>=.8))return false;
    if(tag==='s'&&!(m.jump<.25&&m.trav<1.3&&m.e<=2))return false;
    return true;
  };
  const eligible=pool.filter(m=>valid(m)&&!m.nx&&!m.pv&&
    (tag==='k'||r2StyleW(m,code)>0&&(!m.bpm||Math.abs(Math.log(m.bpm*ch.bd/60))<=Math.log(1.35))));
  // The host's own low-impact adaptations, restricted to the same style family.
  if(tag==='j'||tag==='s'){
    for(const src of MOVES2){
      if(!src.lv.includes(tag)||src.e>2||src.travel||src.story||src.fin||src.prop||
          src.len!==8||banned(src.id)||r2StyleW(src,code)<=0)continue;
      const m=r2Inst(src,code,tag);
      designed.add(m);
      if(valid(m)&&Difficulty.score(m,60/ch.bd)<=40)eligible.push(m);
    }
  }
  const energies=new Map();
  const canRamp=(x,y)=>!x||!y||x.free||y.free||Math.abs(x.start+x.bd*x.m.len-y.start)>.02||
    moveSp(y.m)<=Math.max(spQ(.5),moveSp(x.m)*(energy(y)==='hot'?3:1.7));
  const energy=s=>{
    if(!ep)return 'mid';
    if(!energies.has(s.start))energies.set(s.start,ep(s.start,s.start+s.bd*s.m.len));
    return energies.get(s.start);
  };
  const fit=Difficulty.plan(ch,{
    pool:eligible,
    allowed:(m,s,swap,rescue)=>valid(m)&&(!swap||(energyOK(m,energy(s))||rescue&&energy(s)==='hot')&&
      (energy(s)!=='hot'||moveSp(m)<=spQ(.8))),
    adapt:(m,s)=>s.m.simple&&!designed.has(m)?simpleOf(m,Math.round(s.m.simple*5)/5,' – alap',1.4):m,
    compatible:(x,y,z,rescue)=>canRamp(x,y)&&(canRamp(y,z)||
      rescue&&z&&Difficulty.score(z.m,60/z.bd)>(tag==='k'?40:60))
  });
  if(!fit)return null;
  // Do not install an unverified plan. The caller must handle a blocked result.
  if(fit.after.above||fit.after.unknown||fit.unresolved.length){
    return {blocked:true,before:fit.before,after:fit.after,unresolved:fit.unresolved,changes:0};
  }
  const back=ch.back&&ch.back.segs.map(s=>({...s}));
  if(fit.changes){
    fit.segs.forEach((s,i)=>{
      const old=ch.segs[i];
      if(old.m===s.m||!back)return;
      const b=back.find(x=>Math.abs(x.start-s.start)<.02);
      if(b&&b.m===old.m){b.m=s.m;b.off=0}
    });
    const main=finalizeChoreo({...ch,segs:fit.segs,_groups:null,_pictos:null});
    if(back)main.back=finalizeChoreo({...ch.back,segs:back,_groups:null,_pictos:null});
    Object.assign(ch,main);
  }
  ch.difficulty={before:fit.before,after:fit.after,changes:fit.changes,unresolved:fit.unresolved,rescued:fit.rescued};
  return ch.difficulty;
}
