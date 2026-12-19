"""Koreográfia-minőség mérése (2026-12-10) – a „minőségkapu”.
Dalprofilok × szintek: a valódi koreográfia-építővel (buildChoreo) összeállított tánc teljes hosszán mintavételez (60 Hz), és méri:
  bnd   – a mozdulatváltásnál a két mozdulat pózának távolsága (amit az átvezetésnek el kell rejtenie; a gráf ezt csökkenti)
  spike – a váltás körüli legnagyobb ízületi sebesség a mozdulatokon belüli tipikus (95. percentilis) sebességhez képest (1 = nem látszik a váltás)
  jerkB – rángás (harmadik derivált) a váltások körül, a mozdulatokon belülihez képest
  rotB  – forgás-úton: a váltás körüli legnagyobb szögsebesség a mozdulaton belülihez képest
  skate – talpcsúszás: a támaszláb (a lejjebb lévő boka) vízszintes sebessége (nyers mozgás, a talpzár előtt)
  uniq  – különböző mozdulatok aránya a nyolcasokban (változatosság)
Futtatás: python3 tests/browser/choreo_qa.py [--save] [--check]
  --save  : az eredmény mentése alapértéknek (tests/choreo_qa_baseline.json)
  --check : összevetés az alapértékkel; hiba, ha bármelyik mutató 10%-nál többet romlik (CI-kapu)
Tervhash-paritás (2026-12-11, P0-00): minden szinten (Senior és Torna is) a teljes terv (kezdés, mozdulat, tükrözés, ütemhossz)
hash-e; --check esetén pontos egyezés kell. Ez bizonyítja, hogy kikapcsolt kapcsolókkal a koreográfia bitre ugyanaz marad.
Szándékos koreográfia-változásnál: --save."""
import asyncio, json, os, re, sys, threading, http.server, functools
from playwright.async_api import async_playwright

ROOT = os.path.abspath(os.path.dirname(__file__) + '/../..')
BASE_F = os.path.join(ROOT, 'tests', 'choreo_qa_baseline.json')
SONGS = [('Pop', 118), ('Hip-hop / Rap', 96), ('Latin / Reggaeton', 100), ('House', 124), ('Disco / Funk', 110), ('R&B', 88)]
LEVELS = ['kid', 'junior', 'senior', 'halado', 'profi']
LOWER_BETTER = ['bnd', 'spike', 'jerkB', 'rotB', 'skate']

JS = r"""async ([songs,levels])=>{
  const P3=window.__zkP3,S3=window.__zkS3,R3=window.__zkR3,out={};
  const ang=(a,b,j)=>{const d=Math.abs(a[j]*b[j]+a[j+1]*b[j+1]+a[j+2]*b[j+2]+a[j+3]*b[j+3]);return 2*Math.acos(Math.min(1,d))};
  const DF={};   // 2026-12-19: szintenkénti nehézség (ASTRA-008 Difficulty.audit) – tényleges eloszlás, átlag, koordináció, szintplafon, ismétlődés
  for(const lv of levels){const acc={bnd:[],spike:[],jerkB:[],rotB:[],skate:[],uniq:[]},dfa={beats:0,cnt:[0,0,0,0,0],pts:0,cx:0,above:0,unknown:0,blocked:0,fallback:0,plans:0,longest:0,rep:[]};
    for(let k=0;k<songs.length;k++){const[st,bpm]=songs[k];
      for(const seed of['a','b']){const ch=buildChoreo({vid:'qa'+seed+lv+k+'xxxx'.slice(0,8-lv.length),bpm,t0:1.2,duration:150,energy:2,level:lv,style:st,chz:null,map:null});
      const S=ch.segs;if(!S||S.length<4)continue;   // két véletlen mag dalonként (stabilabb átlag)
      const dt=1/60,T0=S[0].start,T1=Math.min(S[S.length-1].start+S[S.length-1].bd*S[S.length-1].m.len,150);
      const P=[],Q=[];for(let t=T0;t<T1;t+=dt){P.push(P3(ch,t));const r=R3?R3(ch,t):null;Q.push(r?r.q:null)}
      const sp=[];for(let i=1;i<P.length;i++){let m=0;for(let j=0;j<17;j++){const d=Math.hypot(P[i][j*3]-P[i-1][j*3],P[i][j*3+1]-P[i-1][j*3+1],P[i][j*3+2]-P[i-1][j*3+2]);if(d>m)m=d}sp.push(m/dt)}
      const jk=[];for(let i=3;i<P.length;i++){let q=0;for(let c=0;c<51;c++){const v=P[i][c]-3*P[i-1][c]+3*P[i-2][c]-P[i-3][c];q+=v*v}jk.push(Math.sqrt(q)/(dt*dt*dt))}
      const rs=[];for(let i=1;i<Q.length;i++){if(!Q[i]||!Q[i-1]){rs.push(0);continue}let m=0;for(let j=0;j<80;j+=4){const a=ang(Q[i],Q[i-1],j);if(a>m)m=a}rs.push(m/dt)}
      const near=new Uint8Array(sp.length),bpos=[];
      for(let i=1;i<S.length;i++){const a=S[i-1],b=S[i];if(Math.abs(a.start+a.m.len*a.bd-b.start)>.02)continue;if(a.m.nx===b.m&&!!a.mir===!!b.mir)continue;
        const e=S3(ch,a,b.start-1e-3),s0=S3(ch,b,b.start);let q=0;for(let c=0;c<51;c++){const d=e[c]-s0[c];q+=d*d}acc.bnd.push(Math.sqrt(q));
        const i0=Math.round((b.start-T0)/dt),w=Math.round(1.5*b.bd/dt);bpos.push([i0,w]);for(let x=Math.max(0,i0-w);x<Math.min(sp.length,i0+w);x++)near[x]=1}
      const pct=(A,p)=>{const B=A.slice().sort((x,y)=>x-y);return B[Math.min(B.length-1,Math.floor(p*B.length))]||1e-9};
      const inS=sp.filter((_,i)=>!near[i]),inJ=jk.filter((_,i)=>!near[i+2]),inR=rs.filter((_,i)=>!near[i]);
      const ref=pct(inS,.95),refJ=pct(inJ,.95),refR=pct(inR,.95);
      for(const[i0,w]of bpos){let m=0,mj=0,mr=0;for(let x=Math.max(0,i0-w);x<Math.min(sp.length,i0+w);x++){m=Math.max(m,sp[x]);mr=Math.max(mr,rs[x]||0);if(x>=2&&jk[x-2]!=null)mj=Math.max(mj,jk[x-2])}
        acc.spike.push(m/ref);acc.jerkB.push(mj/refJ);if(refR>1e-6)acc.rotB.push(mr/refR)}
      {let sum=0,n=0;for(let i=1;i<P.length;i++){const yl=P[i][46],yr=P[i][49];if(Math.abs(yl-yr)<.06)continue;const A=yl<yr?15:16,B=P[i-1];sum+=Math.hypot(P[i][A*3]-B[A*3],P[i][A*3+2]-B[A*3+2])/dt;n++}if(n)acc.skate.push(sum/n)}   // a lejjebb lévő (támasz-) láb vízszintes sebessége
      acc.uniq.push(new Set(S.map(s=>s.m.id)).size/S.length);
      if(typeof Difficulty!=='undefined'){const A=Difficulty.audit(S,lv);dfa.plans++;if(ch.diffFail)dfa.blocked++;else dfa.above+=A.above;if(ch.diffFallback||ch.diffAlt)dfa.fallback++;dfa.unknown+=A.unknown;if(A.beats){dfa.beats+=A.beats;for(let i=0;i<5;i++)dfa.cnt[i]+=A.counts[i];dfa.pts+=A.mean*A.beats;dfa.cx+=A.complexity*A.beats}dfa.longest=Math.max(dfa.longest,A.longest);
        {const M=S.filter(q=>!q.free).map(q=>String(q.m.id).replace(/_a\d+g?$/,''));let r=0;for(let i=1;i<M.length;i++)if(M[i]===M[i-1])r++;dfa.rep.push(M.length>1?r/(M.length-1):0)}}}}
    if(dfa.plans)DF[lv]={mean:+(dfa.pts/(dfa.beats||1)).toFixed(1),cx:+(dfa.cx/(dfa.beats||1)).toFixed(1),pct:dfa.cnt.map(n=>+(100*n/(dfa.beats||1)).toFixed(1)),above:dfa.above,unknown:dfa.unknown,blocked:dfa.blocked,fallback:dfa.fallback,plans:dfa.plans,longestHard:dfa.longest,rep:+(dfa.rep.reduce((a,b)=>a+b,0)/(dfa.rep.length||1)).toFixed(3)};
    const mean=A=>A.length?A.reduce((a,b)=>a+b,0)/A.length:0,p90=A=>{const B=A.slice().sort((x,y)=>x-y);return B.length?B[Math.floor(.9*(B.length-1))]:0};
    out[lv]={bnd:+mean(acc.bnd).toFixed(3),bnd90:+p90(acc.bnd).toFixed(3),spike:+mean(acc.spike).toFixed(3),spike90:+p90(acc.spike).toFixed(3),jerkB:+mean(acc.jerkB).toFixed(3),rotB:+mean(acc.rotB).toFixed(3),rotB90:+p90(acc.rotB).toFixed(3),skate:+mean(acc.skate).toFixed(3),uniq:+mean(acc.uniq).toFixed(3),n:acc.bnd.length}}
  {const H=s=>{let h=2166136261>>>0;for(let i=0;i<s.length;i++){h^=s.charCodeAt(i);h=Math.imul(h,16777619)>>>0}return h.toString(16).padStart(8,'0')};
    const plan={};for(const lv of['kid','junior','halado','senior','profi','torna']){const parts=[];let segs=0;
      for(let k=0;k<songs.length;k++){const[st,bpm]=songs[k];for(const seed of['a','b']){
        const ch=buildChoreo({vid:'qa'+seed+lv+k+'xxxx'.slice(0,8-lv.length),bpm,t0:1.2,duration:150,energy:2,level:lv,style:st,chz:null,map:null});
        const S=(ch&&ch.segs)||[];segs+=S.length;parts.push(S.map(q=>[q.start.toFixed(3),q.m&&q.m.id,q.mir?1:0,(+q.bd).toFixed(4)].join(',')).join(';'))}}
      plan[lv]={hash:H(parts.join('|')),segs}}
    out.plan=plan}
  /* az Astra 15 sikertelen esete (ASTRA-008): House / Deep House / Techno / Rock – mit csinál a tartaléklánc (alt · simple · basic · nem indul) */
  const HARD=[['halado','House',99],['halado','House',117],['halado','House',135],['profi','House',99],['profi','House',117],['profi','House',135],['halado','Deep House',99],['halado','Deep House',117],['profi','Deep House',135],['halado','Techno',117],['halado','Techno',135],['kid','Rock',108]],HR=[];
  for(const[lv,st,bpm]of HARD)for(const seed of['a','b']){let ch=null;try{ch=buildChoreo({vid:'qh'+seed+lv+st.length+bpm,bpm,t0:1.2,duration:150,energy:2,level:lv,style:st,chz:null,map:null})}catch(e){}
    const A=ch&&typeof Difficulty!=='undefined'?Difficulty.audit(ch.segs||[],lv):null;HR.push({lv,st,bpm,seed,res:!ch?'hiba':ch.diffFail?'nem indul':ch.diffFallback?ch.diffFallback:ch.diffAlt?'alt'+ch.diffAlt:'ok',above:A?A.above:-1})}
  /* a tartaléklánc kikényszerítve (teszt-kapcsoló): egyszerűsített → alapmozdulatos → nem indul; mindegyik eredménye plafon alatt kell legyen */
  const FB=[];for(const fz of['simple','basic','fail'])for(const lv of['kid','junior','senior','halado','profi'])for(let k=0;k<3;k++){window.__zkDiffForce=fz;let ch=null;
    try{const[st,bpm]=songs[k];ch=buildChoreo({vid:'qf'+fz[0]+lv+k,bpm,t0:1.2,duration:150,energy:2,level:lv,style:st,chz:null,map:null})}catch(e){}finally{window.__zkDiffForce=null}
    const A=ch&&!ch.diffFail?Difficulty.audit(ch.segs||[],lv):null;FB.push({fz,lv,res:!ch?'hiba':ch.diffFail?'nem indul':ch.diffFallback||'?',above:A?A.above+A.unknown:0})}
  out.diff=DF;out.hard=HR;out.fb=FB;return out}"""


def serve():
    class Q(http.server.SimpleHTTPRequestHandler):
        def log_message(self, *a): pass
    s = http.server.ThreadingHTTPServer(('127.0.0.1', 0), functools.partial(Q, directory=ROOT))
    threading.Thread(target=s.serve_forever, daemon=True).start()
    return s.server_address[1]


async def measure(extra=''):
    port = serve()
    async with async_playwright() as p:
        b = await p.chromium.launch(executable_path=os.environ.get('CHROME', '/usr/bin/google-chrome'), args=['--no-sandbox'])
        pg = await (await b.new_context(viewport={'width': 640, 'height': 360}, locale='hu-HU')).new_page()
        await pg.route(re.compile(r'^https://.*'), lambda r: r.fulfill(body='null', content_type='application/json') if 'firebasedatabase' in r.request.url else r.abort())
        await pg.add_init_script("localStorage.setItem('zk_stat_ok','0');"+os.environ.get('QA_INIT',''))
        errs = []
        pg.on('pageerror', lambda e: errs.append(str(e)[:160]))
        await pg.goto(f'http://127.0.0.1:{port}/index.html?modern=1&lang=hu{extra}')
        for _ in range(60):
            if await pg.evaluate("!!(window.__zkP3&&typeof PRO2!=='undefined'&&PRO2.length>20&&typeof PROROT!=='undefined'&&PROROT&&(typeof koreoD==='undefined'||!koreoD()||MG.ok)&&(typeof KAT==='undefined'||KAT.ok))"): break   # Koreó D: a gráf is töltődjön be
            await pg.wait_for_timeout(500)
        r = await pg.evaluate(JS, [SONGS, LEVELS])
        await b.close()
        return r, errs


def main():
    r, errs = asyncio.run(measure(os.environ.get('QA_QS', '')))
    for lv, v in r.items():
        if lv not in ('diff', 'hard', 'fb'): print(lv.ljust(7), json.dumps(v))
    D = r.get('diff') or {}
    if D:
        print('NEHÉZSÉG szintenként (0–20 / 21–40 / 41–60 / 61–80 / 81–100 % ütem · átlag · koordináció · egymás utáni ismétlés · leghosszabb nehéz sor · plafon felett · sikertelen terv)')
        for lv in LEVELS:
            d = D.get(lv)
            if d: print(f"  {lv.ljust(7)} {' / '.join(f'{x:4.1f}' for x in d['pct'])} · átlag {d['mean']} · koord. {d['cx']} · ismétlés {d['rep']} · nehéz sor {d['longestHard']} · plafon felett {d['above']} · tartalékkal {d.get('fallback',0)} · nem indul {d['blocked']}/{d['plans']}")
        if 'junior' in D and 'senior' in D: print(f"  Junior–Senior átlagkülönbség: {round(D['junior']['mean'] - D['senior']['mean'], 1)} pont")
        H = r.get('hard') or []
        if H:
            from collections import Counter
            print('NEHÉZ ESETEK (Astra 15 sikertelen esete, tartaléklánc):', dict(Counter(h['res'] for h in H)))
            for h in H:
                if h['res'] != 'ok': print(f"  {h['lv']} {h['st']} {h['bpm']} ({h['seed']}): {h['res']}")
                if h['res'] not in ('nem indul', 'hiba') and h['above'] != 0: print(f"✘ {h['lv']} {h['st']} {h['bpm']}: {h['above']} ütem a plafon felett"); errs.append('plafon')
        F = r.get('fb') or []
        if F:
            from collections import Counter
            for fz in ('simple', 'basic', 'fail'):
                print(f"TARTALÉKLÁNC kikényszerítve ({fz}):", dict(Counter(f"{h['lv']}:{h['res']}" for h in F if h['fz'] == fz)))
            for h in F:
                if h['above']: print(f"✘ tartalék {h['fz']} {h['lv']}: {h['above']} ütem plafon felett / ismeretlen"); errs.append('tartalek-plafon')
                if h['fz'] == 'fail' and h['res'] != 'nem indul': print(f"✘ tartalék fail {h['lv']}: elindulna ({h['res']})"); errs.append('tartalek-fail')
        if 'halado' in D and 'junior' in D: print(f"  Haladó–Junior: {round(D['halado']['mean'] - D['junior']['mean'], 1)} · Profi–Haladó: {round(D.get('profi', {}).get('mean', 0) - D['halado']['mean'], 1)} pont")
    for lv, v in (r.get('plan') or {}).items():
        if not v.get('segs'):
            print(f'✘ {lv}: üres koreográfia'); errs.append('ures-terv-' + lv)
    if errs:
        print('JS-hibák:', errs[:3])
    ok = not errs
    if '--save' in sys.argv:
        json.dump(r, open(BASE_F, 'w'), indent=1)
        print('alapérték mentve:', BASE_F)
    if '--check' in sys.argv and os.path.exists(BASE_F):
        base = json.load(open(BASE_F))
        for lv, v in (base.get('plan') or {}).items():
            cur = (r.get('plan') or {}).get(lv, {})
            if cur.get('hash') != v.get('hash'):
                print(f'✘ {lv} tervhash: {cur.get("hash")} ≠ {v.get("hash")} (a koreográfia megváltozott; szándékosnál --save)'); ok = False
        for lv, v in base.items():
            if lv in ('plan', 'diff', 'hard', 'fb'): continue
            for k in LOWER_BETTER:
                cur, ref = r.get(lv, {}).get(k), v.get(k)
                if cur is None or ref is None: continue
                if cur > ref * 1.10 + 1e-3:
                    print(f'✘ {lv} {k}: {cur} > {ref} (+10%)'); ok = False
            cu, ru = r.get(lv, {}).get('uniq'), v.get('uniq')
            if cu is not None and ru is not None and cu < ru * .9 - 1e-3:
                print(f'✘ {lv} uniq: {cu} < {ru} (−10%)'); ok = False
        for lv, d in D.items():   # a szintplafon kötelező: sikeres tervben egy ütem sem lehet felette; sikertelen terv csak jelezve, nem csendben
            if d['above'] > 0: print(f'✘ {lv}: {d["above"]} ütem a szint nehézségi plafonja felett (sikeresnek jelölt tervben)'); ok = False
            if d['blocked'] > 0: print(f'⚠ {lv}: {d["blocked"]}/{d["plans"]} dal ezen a szinten nem indul (nincs ellenőrzött koreó, a játék másik szintet / dalt ajánl)')
        print('MINŐSÉGKAPU: ' + ('RENDBEN' if ok else 'ROMLOTT'))
    sys.exit(0 if ok else 1)


main()
