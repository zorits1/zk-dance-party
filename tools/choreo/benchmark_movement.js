// Offline benchmark. Extract only the local game's declarations and choice stage.
const fs = require('node:fs'), vm = require('node:vm'), assert = require('node:assert/strict');
const S = require('./movement_selector.js');
const read = p => JSON.parse(fs.readFileSync('data/'+p+'.json','utf8'));
const profiles = read('choreo/movement_profiles_v1'), tags = read('move_tags').tags;
const html = fs.readFileSync('index.html','utf8');
function section(first,last) {
  const i = html.indexOf(first), j = html.indexOf(last,i+first.length);
  if (i<0 || j<0) throw Error('Game declarations changed: '+first);
  return html.slice(i,j)+'\n';
}
const lines = html.split('\n');
const line = start => lines.find(l=>l.startsWith(start))+'\n';
const env = {atob};
const game = vm.runInNewContext(
  section('const BASE={lean:', 'const patF=') +
  section('const pat=(id,','let LEARNED=') +
  section('const FT=(x,y,z,sl)', '/* TORNA – ÉLETHŰ') +
  section('const STY2=', 'function r2Inst(') +
  section('const GENRE_BAN=', 'const RATE_WHY=') +
  section('function j3Stand(', 'function setLearned(') +
  section('function paceOf(', 'return m._pace=s/4/L}') + 'return m._pace=s/4/L}\n' +
  line('function decodeJ3(') + line('function rng(') + line('function hashStr(') +
  `const LV={halado:{tag:'h',ht:148}},normStyle=x=>x,planPv=()=>0,mgOn=()=>false,
    adminBanned=()=>false,clamp=(n,a,b)=>Math.max(a,Math.min(b,n)),
    moveBase=m=>m.id,recentCount=()=>counts;
    let VARI=false,counts,PRO2=[];` +
  section('function buildPro0(', '};let retry=0;') +
  `};let retry=0;
    return Array.from({length:8},(_,i)=>pickFrom(teach,eS,i<4?1.5:.4));
  }
  ({DANCE,MOVES2,STY2,STY_REL,GENRE_BAN,decodeJ3,j3Stand,rng,hashStr,
    sample(list,input,history){PRO2=list;VARI=!!history;counts=history;return buildPro0(input,false,false)}})`,
  env,{timeout:3000});
const PRO2 = read('pro_moves').moves.concat(read('mixamo_moves').moves).map(m => ({
  ...m,...tags[m.id],...game.decodeJ3(m.j3),name:m.n,lv:'jhsp',fam:m.g+'_'+String(m.src||m.id).split('_').pop()
}));
const PRO = read('moves_aist').moves.map(m=>({...m,...game.decodeJ3(m.j3)}));
const rows = S.catalog({...game,PRO2,PRO},profiles);
const base = m => profiles.moves[m.id]?.base || m.id;
const styles = ['House','Deep House','Techno','EDM','Hip-hop / Rap','Trap','R&B','Pop','Rock','Metal','Latin / Reggaeton','Disco / Funk','Retro'];
const transition = S.graph(read('choreo/catalog_graph_v1'),profiles);
const totals = {};
for (const mode of ['old','variety','catalog','graph']) {
  const mains = new Set(), unique = new Set(), sources = {}, history = [];
  let pairs=0, gap=0, weak=0, repeated=0, slots=0, missing=0, same=0, direct=0, mismatches=0;
  for (const style of styles) {
    history.length=0;
    for (let i=0;i<32;i++) {
      const bpm = 90+6*(i%9), vid = style+'-'+i, energy=1+i%3;
      const code=game.STY2[style], counts = new Map();
      for (const ids of history) for (const id of ids) counts.set(id,(counts.get(id)||0)+1);
      const ids=new Set();
      function record(id,m,source) {
        slots++;
        if (m.role==='main') mains.add(id);
        if (counts.has(id)) repeated++;
        if (ids.has(id)) same++;
        if (String(m.st).split(',').some(t=>t.split(':')[0]===code)) direct++;
        if ((game.GENRE_BAN[code]||[]).includes(m.g)) mismatches++;
        sources[source]=(sources[source]||0)+1;
        ids.add(id);unique.add(id);
      }
      if (mode==='old'||mode==='variety') {
        const picked=game.sample(PRO2,{vid,bpm,style,level:'halado',energy},mode==='variety'?counts:null);
        for (const m of picked) record(base(m),m,'PRO2');
      } else {
        const recent=new Map([...counts].map(([id,n])=>[profiles.moves[id]?'capture/'+id:id,n]));
        const pool=S.candidates(rows,{style:code,bpm:bpm>=142?bpm/2:bpm,energy,tag:'h',length:8,
          banned:()=>false,approved:()=>false,allowed:({m})=>!!m.k?.length && game.j3Stand(m)===1,
          related:game.STY_REL,genreBan:game.GENRE_BAN,recent});
        const used=new Set(), random=game.rng(game.hashStr(vid));
        let previous;
        for (let j=0;j<8;j++) {
          if (used.size===pool.length) used.clear();
          const x=S.pick(pool,random,used,previous,mode==="graph"?transition:null);
          if (!x) {missing++;continue}
          if(previous && previous.base.startsWith('capture/') && x.base.startsWith('capture/')){
            const a=previous.m.j3,b=x.m.j3;
            // Raw 3D ankle gap after horizontal hip alignment.
            function ankle(frame,offset,k){
              return frame[offset+k]-(k%3===1?0:(frame[offset+33+k%3]+frame[offset+36+k%3])/2);
            }
            let d=0;
            for(let k=45;k<51;k++) d+=(ankle(a,a.length-51,k)-ankle(b,0,k))**2;
            gap+=Math.sqrt(d/2);pairs++;
            if(transition(previous,x)<.65) weak++;
          }
          previous=x;
          record(x.base.replace(/^capture\//,''),x.m,x.source);
        }
      }
      history.push(ids);if(history.length>8)history.shift();
    }
  }
  totals[mode]={unique:unique.size,mains:mains.size,slots,missing,repeated,same,direct,mismatches,sources,pairs,weak,ankleGap:pairs?gap/pairs:null};
}
for(const t of [totals.catalog,totals.graph]){
  assert.equal(t.mismatches+t.missing,0);
  assert.equal(t.slots,3328);
}
assert.ok(totals.graph.pairs>0 && totals.graph.ankleGap<totals.catalog.ankleGap);
console.log(JSON.stringify({entries:rows.length,rawIds:new Set(rows.map(r=>r.m.id)).size,
  bases:new Set(rows.map(r=>r.base)).size,totals},null,2));
