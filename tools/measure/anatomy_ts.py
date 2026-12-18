"""INT-005: idősoros anatómiai export a valódi játék-úton (poseQ, PRO2=PRO2RAW), JLIM KI/BE.
Futtatás: IDS='[..]' vagy OFF/N, JL=0|1, OUT=... python3 ts.py"""
import asyncio, os, re, json, threading, http.server, functools
from playwright.async_api import async_playwright
ROOT = os.environ.get('ROOT', os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))); NM = os.environ.get('NM', '/tmp/npm3/node_modules')  # three@0.160.0 + @pixiv/three-vrm@3.4.0 helyben
JL = os.environ.get('JL', '0'); SPM = int(os.environ.get('SPM', '192'))  # minta / nyolcas
class Q(http.server.SimpleHTTPRequestHandler):
    def log_message(self, *a): pass
s = http.server.ThreadingHTTPServer(('127.0.0.1', 0), functools.partial(Q, directory=ROOT))
threading.Thread(target=s.serve_forever, daemon=True).start()
async def cdn(route):
    u = route.request.url
    m = re.match(r'https://cdn\.jsdelivr\.net/npm/(three@0\.160\.0|@pixiv/three-vrm@3\.4\.0)/(.*)', u)
    if m:
        f = os.path.join(NM, m.group(1).rsplit('@', 1)[0], m.group(2))
        if os.path.exists(f): return await route.fulfill(path=f, content_type='application/javascript')
    if 'firebasedatabase' in u: return await route.fulfill(body='null', content_type='application/json')
    return await route.abort()

JS = r"""async([ids,spm])=>{const V=__zk.v3d(),T=V.T,res={};const deg=r=>+(r*180/Math.PI).toFixed(1);
 const meas=(R)=>{const B=R.B,rest=R.rest,P=n=>B[n].getWorldPosition(new T.Vector3()),
   dq=n=>B[n].getWorldQuaternion(new T.Quaternion()).multiply(rest[n].q.clone().invert()),
   Vq=(x,y,z,q)=>new T.Vector3(x,y,z).applyQuaternion(q);
   const ch=B.upperChest?'upperChest':'chest',qh=dq('hips'),qc=dq(ch);
   // test előre: a csípő előre-iránya vízszintesre vetítve
   const hf=Vq(0,0,1,qh);hf.y=0;hf.normalize();const rt=new T.Vector3().crossVectors(new T.Vector3(0,1,0),hf).normalize();
   const nk=P(B.neck?'neck':ch),hp=P('hips'),sp=nk.clone().sub(hp).normalize();   // gerinc-vektor csípő → nyak
   const o={};o.torsoPitch=deg(Math.atan2(sp.dot(hf),sp.y));o.torsoRoll=deg(Math.atan2(sp.dot(rt),sp.y));
   {const cf=Vq(0,0,1,qc);cf.y=0;o.torsoYaw=cf.lengthSq()>1e-6?deg(Math.atan2(new T.Vector3().crossVectors(hf,cf.normalize()).y,hf.dot(cf))):0}
   const g=R.grp.getWorldPosition(new T.Vector3()).y,L=R.legLen||1;o.hipHeight=+((hp.y-g)/L).toFixed(3);
   for(const sd of['left','right']){const k=sd==='left'?'L':'R';
     const a=P(sd+'UpperLeg'),b=P(sd+'LowerLeg'),c=P(sd+'Foot');o['knee'+k]=deg(b.clone().sub(a).angleTo(c.clone().sub(b)));
     o['footHeight'+k]=+((c.y-g-(R.footY||0))/L).toFixed(3);o['_f'+k]=[c.x/L,c.z/L];
     const nu=sd+'UpperArm',nl=sd+'LowerArm',u=P(nu),e=P(nl),h=P(B[sd+'Hand']?sd+'Hand':nl);
     const du=e.clone().sub(u).normalize(),dl=h.clone().sub(e).normalize(),cr=new T.Vector3().crossVectors(du,dl);
     const hinge=Vq(0,1,0,dq(nu)),sn=Math.sign(cr.dot(hinge))*(sd==='left'?-1:1)||1;
     o['elbow'+k]=deg(du.angleTo(dl)*sn);   // + normál hajlítás, − hátratörés
     // felkar-csavarás: swing–twist a csont saját tengelyén, a mellkashoz képest
     const rel=qc.clone().invert().multiply(dq(nu)),ax=rest[nu].d.clone().normalize(),pr=rel.x*ax.x+rel.y*ax.y+rel.z*ax.z;
     let tw=2*Math.atan2(pr,rel.w);tw=Math.atan2(Math.sin(tw),Math.cos(tw));o['armTwist'+k]=deg(tw)}
   return o};
 const R0=()=>V.dancers[0];
 for(const id of ids){window.postMessage({zkEd:'mv',id,bpm:120,level:'profi',style:'Pop'},location.origin);await new Promise(r=>setTimeout(r,60));
   const C=__zk.chor();if(!C||!C.segs){res[id]={err:'nincs koreó'};continue}
   const sg=C.segs.find(x=>x.m&&String(x.m.id).replace(/~m$/,'')===id&&x.start>=2)||C.segs[1];if(!sg){res[id]={err:'nincs szegmens'};continue}
   const spb=60/120,t0=sg.start,len=8*spb;for(const R of V.dancers){R.qS=null}V.last=null;
   let ms=window.__ms=(window.__ms||performance.now())+1000;
   // ráfutás: 1 ütés a lépés előtt (simítás beáll), ezt nem rögzítjük
   for(let k=0;k<12;k++){const t=t0-spb+k*spb/12;ms+=spb*1000/12;__zk.gstep(t,ms,true,true)}
   const S=[];let prev=null,uw={L:null,R:null},path='';
   for(let k=0;k<=spm;k++){const t=t0+k*len/spm,dt=len/spm;ms+=dt*1000;window.__ms=ms;const r=__zk.gstep(t,ms,true,true);if(!r)continue;
     const o=meas(R0());if(!path)path=r.w?"rot":"ik";
     for(const s of['L','R']){let v=o['armTwist'+s];if(uw[s]!=null){while(v-uw[s]>180)v-=360;while(v-uw[s]<-180)v+=360}uw[s]=v;o['armTwistU'+s]=+v.toFixed(1)}
     for(const s of['L','R']){const f=o['_f'+s];o['footSpeed'+s]=prev?+(Math.hypot(f[0]-prev[s][0],f[1]-prev[s][1])/dt).toFixed(3):0}
     prev={L:o._fL,R:o._fR};delete o._fL;delete o._fR;
     S.push(Object.assign({frame:k,beat:+(k*8/spm).toFixed(4),mv:r.mv},o))}
   res[id]={path,bpm:120,rows:S}}
 return res}"""

async def main():
    async with async_playwright() as p:
        b = await p.chromium.launch(executable_path='/usr/bin/google-chrome', args=['--no-sandbox', '--use-angle=swiftshader', '--enable-unsafe-swiftshader', '--ignore-gpu-blocklist'])
        pg = await (await b.new_context(viewport={'width': 320, 'height': 240})).new_page()
        errs = []; pg.on('pageerror', lambda e: errs.append(str(e)[:150]))
        await pg.route(re.compile(r'^https://.*'), cdn)
        await pg.add_init_script(f"localStorage.setItem('zk_jlim','{JL}')")
        await pg.goto(f'http://127.0.0.1:{s.server_address[1]}/index.html?edprev&modern=1')
        for _ in range(120):
            if await pg.evaluate("typeof __zk!=='undefined'&&__zk.v3d().ok&&__zk.v3d().ready()&&typeof PRO2!=='undefined'&&PRO2.length>20&&!!PROROT"): break
            await pg.wait_for_timeout(500)
        await pg.wait_for_timeout(1500)
        await pg.evaluate("PRO2=PRO2RAW")
        if 'IDS' in os.environ: ids = json.loads(os.environ['IDS'])
        else:
            OFF = int(os.environ.get('OFF', '0')); N = int(os.environ.get('N', '9999'))
            ids = await pg.evaluate(f"PRO2RAW.map(m=>m.id).slice({OFF},{OFF}+{N})")
        out = {}
        for i in range(0, len(ids), 8):
            out.update(await pg.evaluate(JS, [ids[i:i + 8], SPM]))
        json.dump(dict(jlim=int(JL), jlimActive=await pg.evaluate("JLIM"), out=out), open(os.environ['OUT'], 'w'))
        print('kész', len(out), 'JLIM', await pg.evaluate("JLIM"), 'hibák', errs[:3])
        await b.close()
asyncio.run(main())
