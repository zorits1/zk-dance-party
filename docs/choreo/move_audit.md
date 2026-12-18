# ASTRA-003 · Lépésminőség a játékban

A [mérés](../measurements/anatomy_ts_2026-12-18.md) 120 BPM-es, egyetlen avatáron rögzített nyolcasokat tartalmaz. A [minősítés](../../data/choreo/move_quality_v1.json) kézi ellenőrzést segít. Sem tiltást, sem mozgásmódosítást nem hajt végre.

| Minta | KEEP | REVIEW | REPAIR | BAN_CANDIDATE |
|---|---:|---:|---:|---:|
| Forgásalapú (poseQ) | 185 | 31 | 20 | 0 |
| Másik útvonal (IK) | – | 4 | – | – |
| Nincs mérés | – | 126 | – | – |

A 366 gráfazonosító mindegyike szerepel. A CSV path mezője szerint FJS030116 és három MX lépés IK útvonalú. A további 126 MX nincs a CSV-ben. E 130 esetben a REVIEW csak adathiányt vagy eltérő útvonalat jelez. Maradjanak semlegesek.

## Mit nézzünk meg először?

- A 20 REPAIR eset mindegyikében kikapcsolt JLIM mellett tartós könyökeltérés jelentkezett. Bekapcsolva egyik sem maradt a küszöb fölött. Első A/B jelölt FWA052520, bal könyök, 161–174. kép. A jobb felkar csavarása bekapcsolva is jelzett a 171–176. képen. Először a lejátszást ellenőrizzük, az eredeti táncot őrizzük meg.
- Bekapcsolva még FJS05012, FWA042554 és PWA03267 csavarása érte el az időhatárt. A csavarási jelzések száma 15-ről 4-re változott.
- A dőlési jelzések száma 4-ről 6-ra nőtt. PLO01135, PLO07156 és PLO09156 csak bekapcsolva jelzett. Nézzük meg, megmarad-e a tánc karaktere. Összetett roskadási jelzés nem volt.
- FMH042248 (181), PLO10131 (152), PWA06262 (115) bekapcsolt könyöktüskéje egyetlen kép. FMH042248 kikapcsolt állapotában külön, öt képes jel van.

## Értelmezés és reprodukció

A moves kulcsa a lépés ID-ja. Az off és on a JLIM két állása. A [kezdőkép, képszám] párok a leghosszabb összefüggő szakaszt adják, döntetlennél az elsőt. A [0,0] üres. 24 kép egy ütés, a 192. végpont csak a visszatéréshez számít. A különálló dőlések ideje nem adódik össze. A két oldalt külön mérjük.

Az alábbi próbaküszöbök vizuális ellenőrzést igényelnek. Mindkét állapot számít, a reasons előtagja mutatja, melyik jelzett.

- lean · teljes gerinc előre 25° felett a stílushatárnál hosszabban, vagy 40° felett legalább 12, vagy 55° felett legalább 3 kép. Stílusonként a kikapcsolt leghosszabb szakaszok 90. percentilise felfelé vett ranggal, 48–72 kép közé korlátozva. Most minden stílus az alsó határt kapta.
- twist · az armTwistUL és armTwistUR legközelebbi semleges teljes fordulattól vett távolsága 140° felett legalább 6 kép. A 180° átlépése nem szakítja meg a szakaszt.
- elbow15 · −15° alatt legalább 6 kép. elbow30 · −30° alatt legalább 3 kép esetén REPAIR. Ez lejátszási javítás vizsgálatát jelenti. A rövid előjelváltás önmagában kevés.
- drop · egyszerre 25° feletti dőlés, 0,8 lábhossznál alacsonyabb csípő és mindkét térd 45° fölött. Legalább 12 képnél jelzés, ha a következő ütés megfigyelhető részében nincs visszatérés legalább 0,9 magasságig és legfeljebb 25°-ig. A klip végén a visszatérés bizonytalan.
- BAN_CANDIDATE csak ha mindkét módban legalább 24 képes, visszatérés nélküli drop és legalább 12 képes 55° feletti dőlés fordul elő. A javaslatokról Zori dönt. A többi jelzés REVIEW, jelzés nélkül KEEP. A prioritás tiltásjelölt, javítás, ellenőrzés, megtartás.

A forrás az INT-005 gzip és a két katalógus rendezett ID–stílus leképezése. A sourceHash ezek összefűzésének SHA-256 lenyomata. A created a mérés napja. A gráf az ID-készlet ellenőrzéséhez kell. Az assets-manifest.json data/choreo/** bejegyzése alá tartozik.

```sh
python tools/choreo/move_audit.py
python -m unittest discover -s tests/choreo -p test_move_audit.py
```
