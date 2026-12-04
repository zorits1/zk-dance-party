# check.py <lang> – a fordítás ellenőrzése: minden csomag megvan-e, minden azonosító lefordítva, a helyőrzők ({0}) és a HTML-címkék egyeznek, nincs magyar ékezet
import json,re,sys,os,glob
L=sys.argv[1];D=os.path.dirname(os.path.abspath(__file__))
ids=json.load(open(os.path.join(D,'ids.json')))
bad=[];done=0;missing=[]
for bf in sorted(glob.glob(os.path.join(D,'batches','b*.json'))):
    b=json.load(open(bf));of=os.path.join(D,'out',L,os.path.basename(bf))
    if not os.path.exists(of):missing.append(os.path.basename(bf));continue
    try:o=json.load(open(of))
    except Exception as e:bad.append((os.path.basename(bf),'JSON-hiba: '+str(e)[:120]));continue
    for it in b:
        id,hu=it['id'],it['hu'];t=o.get(id)
        if not isinstance(t,str) or not t.strip():bad.append((id,'hiányzik'));continue
        done+=1
        if sorted(re.findall(r'\{\d+\}',hu))!=sorted(re.findall(r'\{\d+\}',t)):bad.append((id,'helyőrző eltér: '+t[:80]))
        if sorted(re.findall(r'</?[a-z]+',hu))!=sorted(re.findall(r'</?[a-z]+',t)):bad.append((id,'HTML-címke eltér: '+t[:80]))
        if L not in('hu',) and re.search(r'[őűŐŰ]',t):bad.append((id,'magyar betű maradt: '+t[:80]))
        if hu.isupper() and not t.isupper() and re.search(r'[a-zа-я]',t):bad.append((id,'nagybetűsnek kell lennie: '+t[:60]))
    extra=set(o)-set(it['id'] for it in b)
    if extra:bad.append((os.path.basename(bf),'fölösleges azonosítók: '+','.join(list(extra)[:5])))
print(L,'kész:',done,'/',len(ids),'· hiányzó csomag:',missing or '–','· hibák:',len(bad))
for x in bad[:40]:print('  ',x)
