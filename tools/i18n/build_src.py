import json,re,collections
HU=re.compile(r'[áéíóöőúüűÁÉÍÓÖŐÚÜŰ]')
js=json.load(open('js_strings.json'));allj=json.load(open('all_strings.json'));col=json.load(open('col2.json'))
R='/home/claude/zk-dance-party/'
S={};P={};CTX={}
def add(k,ctx=''):
    k=k.strip()
    if not k or not re.search(r'[A-Za-zÀ-ž]{2}',re.sub(r'\{\d+\}','',k)):return
    if re.search(r'\{\d+\}',k):
        static=re.sub(r'\{\d+\}','',k)
        if len(re.sub(r'[^A-Za-zÀ-ž]','',static))<3:return
        P.setdefault(k,ctx)
    else:S.setdefault(k,ctx)
# 1. ékezetes JS-szövegek (nem csak admin)
for e in js:
    if e['reg']==['admin']:continue
    add(e['k'],e['ctx'][-50:])
# 2. ékezet nélküli, természetes szövegek
TECH=re.compile(r'(^[a-z0-9_\-]+$|[{};=#]|px\b|rgba|\.(js|json|png|glb|jpg|webp|mp4|bin)\b|https?:|^[a-z]+/|/$|:[0-9]|^(Left|Right|Index|Middle|Ring|Pinky|Thumb|Shoulder|Hand|use strict)|[a-z][A-Z]|^[A-Z0-9_]+$|codecs|application/|image/|video/)')
harv=set(k for k,n in col if k[0] not in '\u0001\u0002')
for e in allj:
    k=e['k'].strip()
    if e['reg']==['admin'] or HU.search(k) or TECH.search(k):continue
    words=re.findall(r'[A-Za-z]+',k)
    nat=len(words)>=2 and any(len(w)>=3 and w.islower() for w in words) and not re.fullmatch(r'[a-z,]+',k)
    if nat or k in harv:add(k,e['ctx'][-50:])
# 3. a kimenetekről gyűjtött szövegek (számjegy nélkül – a számosakhoz sablon kell)
for k,n in col:
    if k[0] in '\u0001\u0002':
        kk=k[1:]
        if re.search(r'\d',re.sub(r'<[^>]+>','',kk)) and k[0]=='\u0002':continue
        if kk in ('<b></b><small></small>','Kiválasztva: <b></b>'):continue
        add(kk,'HTML');continue
    if re.search(r'\d',k):continue
    if k.strip() in ('Teszt dal','Cut The Rug','Milán'):continue
    add(k,'képernyő')
# 4. mozdulatnevek és tippek az adatfájlokból
for f in ['data/pro_moves.json','data/pro_phrases.json']:
    for m in json.load(open(R+f))['moves']:
        n=m.get('n') or '';t=m.get('tip') or ''
        for part in n.split(' · '):add(part,'mozdulatnév')
        add(n,'mozdulatnév');add(t,'mozdulat-tipp')
for m in json.load(open(R+'data/moves_aist.json'))['moves']:
    n=(m.get('n') or m.get('name') or '');add(re.sub(r'\s+\d+$','',n),'mozdulatnév')
# 5. kézi kiegészítések (nagybetűs értékelések, sablonok)
for k in ['{0} pts','×{0} KOMBÓ','{0} – alap','{0} – könnyítve','{0} (lassan)','{0} kombó','{0} profi koreográfia','{0} freestyle']:add(k,'sablon')
for k,n in col:
    if k[0] not in '\u0001\u0002' and k.isupper() and not re.search(r'\d',k):add(k,'NAGYBETŰS felirat')
# szűrés: zaj (technikai, nevek, tesztadat)
JUNK={'"Clash Display",Outfit,Impact,sans-serif','(pointer:coarse)','WEBGL_debug_renderer_info','btn alt','wide alt','</div></div>','mocap_idx/q_','<b></b><small></small>','ms','Admin',
  'VALID Avatar Library (Google, UCF) – MIT','Microsoft Rocketbox Avatar Library (MIT)','Kapcsolati hiba: network','Hiba: server-error','▶ Teszt dal','TV: –','Kiválasztva: <b></b>'}
for k in list(S):
    if k in JUNK or (S[k]=='képernyő' and re.fullmatch(r'[A-Z][a-z]{1,6}',k) and k not in ('Toplista','Vissza','Gyerek','Kedvenc','Profil','Be','Mind','Szint','Lista','Kamera','Mikrofon','Belgium','Kanada','Hana')):del S[k]
for k in ['Hana','Mira','Adam','Noel','Kira','Luca','Zara','Nia','Bella','Panni']:S.pop(k,None)
for k in ['Kapcsolati hiba: {0}','Hiba: {0}','{0} BPM','Kapcsolódás: {0}…']:add(k,'sablon')
for k in list(S):
    if len(k)>600:del S[k]
src={'s':S,'p':P}
json.dump(src,open('src.json','w'),ensure_ascii=False,indent=0)
print('s',len(S),'p',len(P),'karakter',sum(len(k) for k in S)+sum(len(k) for k in P))
