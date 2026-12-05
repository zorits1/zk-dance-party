// Tánclépések újrakategorizálása mozgásjellemzők alapján + stílus-benchmark (2026-12-05)
// használat: node tools/retag_moves.mjs   → data/move_tags.json (felülírja a mozdulatok `st` címkéit futáskor) + data/style_benchmark.md
import fs from 'fs';
const rd=f=>JSON.parse(fs.readFileSync(f,'utf8'));
const pm=rd('data/pro_moves.json').moves, mx=rd('data/mixamo_moves.json').moves;
const MOVES=pm.map(m=>({...m,src0:'aist'})).concat(mx.map(m=>({...m,src0:'mixamo'})));
const STY2={'House':'house','Deep House':'deephouse','Techno':'techno','EDM':'edm','Drum & Bass':'edm','Hip-hop / Rap':'hiphop','Trap':'trap','R&B':'rnb','Pop':'pop','Rock':'rock','Metal':'metal','Latin / Reggaeton':'latin','Disco / Funk':'disco','Retro':'retro','Magyar':'pop','Gyerekdal':'kids'};
const STY_REL={house:{deephouse:.85,techno:.6,edm:.6,pop:.25},deephouse:{house:.9,rnb:.4,disco:.3},techno:{house:.7,edm:.7,metal:.3},edm:{house:.7,techno:.6,pop:.45},hiphop:{rap:1,trap:.75,rnb:.55,retro:.3},trap:{hiphop:.85,rap:.85,rnb:.3},rnb:{hiphop:.6,pop:.5,latin:.3},rock:{metal:.75,pop:.3},metal:{rock:.85},latin:{pop:.35,rnb:.3},disco:{retro:.9,funk:1,pop:.45},retro:{disco:.9,funk:.8,pop:.5},kids:{pop:.45},pop:{disco:.45,house:.35,kids:.35,hiphop:.3,retro:.3}};
const parse=s=>{const o={};for(const t of String(s||'').split(',')){const[c,w]=t.split(':');if(c)o[c.trim()]=+w||1}return o};
const W=(stm,code)=>{let b=0;for(const c in stm){const r=c===code?1:((STY_REL[code]||{})[c]||0);b=Math.max(b,stm[c]*r/5)}return b};
const clamp=(x,a,b)=>Math.max(a,Math.min(b,x));
const inten=m=>clamp(.45*(m.amp||1)/1.6+.3*clamp(m.jump||0,0,.5)/.5+.25*clamp(m.trav||0,0,2)/2,0,1);
const I=MOVES.map(inten).sort((a,b)=>a-b),q=p=>I[Math.floor(p*(I.length-1))];
const LO=q(.33),HI=q(.67);   // a saját adatkészlet harmadai: nyugodt / közepes / heves
const cls=m=>{const i=inten(m);return i<LO?'calm':i>HI?'hot':'mid'};
const CALMC=new Set(['deephouse','rnb','disco','funk','pop','kids','retro']),HOTC=new Set(['metal','rock','trap','techno']),SOFT=new Set(['metal','rock']);
function retag(m){
  const st=parse(m.st),c=cls(m),i=inten(m),aist=m.src0==='aist',g=m.g||'';
  const o={...st};
  for(const k in o){
    if(c==='hot'&&CALMC.has(k)&&(aist||k!=='kids'))o[k]=+(o[k]*.4).toFixed(2);       // heves mozdulat nem kerül nyugodt stílusba
    if(c==='calm'&&HOTC.has(k))o[k]=+(o[k]*(SOFT.has(k)?.75:.35)).toFixed(2);                          // nyugodt mozdulat nem megy rock/metal/trap/techno alá
    if(c==='calm'&&k==='edm')o[k]=+(o[k]*.7).toFixed(2);
  }
  if(aist){
    if(g==='gKR'){ // krump: csak a nem túl vad, helyben maradó mozdulat lehet rock – a rockhoz jobb a hip-hop pattogás
      if((m.trav||0)>=.9||(m.jump||0)>.3){o.rock=Math.min(o.rock||0,2);o.metal=Math.min(o.metal||0,2.5)}}
    if(['gMH','gLH'].includes(g)&&c!=='calm'){o.rock=Math.max(o.rock||0,c==='hot'?3.5:3);if(c==='hot')o.metal=Math.max(o.metal||0,3)}
    if(['gJS','gWA','gLO'].includes(g)&&c==='mid')o.latin=Math.max(o.latin||0,3);          // hip-hop pattogás: rockhoz
    if(['gMH','gLH','gHO','gJS','gWA'].includes(g)&&c!=='hot')o.pop=Math.max(o.pop||0,c==='mid'?3.5:4);   // mérsékelt lépés: popba
    if(g==='gHO'&&c!=='calm')o.edm=Math.max(o.edm||0,3.5);
    if(g==='gBR'||g==='gPO'){o.pop=Math.min(o.pop||0,1.2)}                                  // breaking / popping nem pop-dal alap
  }
  const s=Object.entries(o).filter(([,w])=>w>=.3).sort((a,b)=>b[1]-a[1]).map(([k,w])=>k+':'+w).join(',');
  return{st:s||m.st,cls:c,I:+i.toFixed(2)};
}
const out={};for(const m of MOVES)out[m.id]=retag(m);
fs.writeFileSync('data/move_tags.json',JSON.stringify({v:1,lo:+LO.toFixed(3),hi:+HI.toFixed(3),tags:out}));
// ---- benchmark
const CALMS=['Pop','R&B','Deep House','Disco / Funk','Retro','Gyerekdal'],HOTS=['Metal','Rock','Trap','Techno','Drum & Bass'];
const rows=[];
for(const sty of Object.keys(STY2)){const code=STY2[sty];let n0=0,n1=0,v0=0,v1=0;const cc0={calm:0,mid:0,hot:0},cc1={calm:0,mid:0,hot:0};
  for(const m of MOVES){const c=cls(m),a=W(parse(m.st),code)>=.55,b=W(parse(out[m.id].st),code)>=.55;
    if(a){n0++;cc0[c]++;if((CALMS.includes(sty)&&c==='hot')||(HOTS.includes(sty)&&c==='calm'))v0++}
    if(b){n1++;cc1[c]++;if((CALMS.includes(sty)&&c==='hot')||(HOTS.includes(sty)&&c==='calm'))v1++}}
  rows.push(`| ${sty} | ${n0} → ${n1} | ${cc0.calm}/${cc0.mid}/${cc0.hot} → ${cc1.calm}/${cc1.mid}/${cc1.hot} | ${v0} → ${v1} |`)}
const md=`# Stílus-benchmark (tools/retag_moves.mjs)\n\nMozdulatok: ${MOVES.length} (AIST++ ${pm.length} + Mixamo ${mx.length}). Intenzitás = amplitúdó + ugrás + helyváltoztatás; harmadok: nyugodt < ${LO.toFixed(2)} ≤ közepes ≤ ${HI.toFixed(2)} < heves.\n\n„Hibás” = heves mozdulat nyugodt stílusban (Pop, R&B, Deep House, Disco, Retro, Gyerekdal) vagy nyugodt mozdulat heves stílusban (Metal, Rock, Trap, Techno, D&B).\n\n| Stílus | Elérhető mozdulat (régi → új) | nyugodt/közepes/heves | Hibásan besorolt |\n|---|---|---|---|\n${rows.join('\n')}\n`;
fs.writeFileSync('data/style_benchmark.md',md);console.log(md);
