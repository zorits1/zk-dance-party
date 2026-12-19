# ASTRA-009 · Nehézség, energia és mozdulatváltás

**INTEGRATION_REQUIRED** · A #155 3d653ae változatán mért kísérlet. Az index.html, az öt célprofil, a CI határértékei és a referenciafájl érintetlenek. A Mixamo főrészt a próbán kívül hagyjuk kikapcsolva.

## Eredmények

Az eredeti #155 és az új eljárás ugyanazon hat stílus, két mag és öt szint mellett, 150 másodperces tervekkel. A helyi Node-futtató a játék pozíció- és forgásmintáit 60 Hz-en értékeli a tests/browser/choreo_qa.py mérőfüggvényével. A böngésző és a TV sebességét ez a próba nem méri.

| Mutató | #155 | ASTRA-009 | Cél |
|---|---:|---:|---:|
| Gyerek jerkB | 10,212 | 3,329 | ≤ 7,085 |
| Junior uniq | 0,271 | 0,578 | ≥ 0,412 |
| Haladó rotB | 2,312 | 1,399 | ≤ 1,911 |
| Profi folyamatos nehéz ütemek maximuma | 96 | 48 | ≤ 48 |

A rotB az ízületek között mért legnagyobb szögsebességre épül, a törzs önmagában nem következtethető ki belőle. A Junior közvetlen ismétlése 52,2%-ról 48,7%-ra esett. A tanító párok megmaradnak, több különböző lépés van a dalban. Kompromisszumok is vannak. Juniornál a jerkB 2,058 → 2,833 és a támaszláb sebessége 0,466 → 0,628. Haladón a nyers póztávolság 2,552 → 3,086. Ezek a tárolt referencia tűrésén belül vannak. A Seniorhoz nincs külön tárolt simasági referencia. A tervazonosítók várhatóan változnak, a teszt nem írja felül őket.

A 13 stílus × 6 tempó × 5 szint próbán 390/390 sikeres, 0 ismeretlen vagy plafon feletti követendő ütem, 0 újrapróbálkozás. A korábbi 15 eset az eredeti mintában szerepel. A #155 külön HARD tömbje csak 12 kombinációt tartalmaz két maggal. Ez a 24 próba is elsőre megfelelt. A minta felében szintetikus energiatérkép van, a többi esetben nincs térkép. A célok százalékai változatlanok, a megvalósult arányok a kínálattól függenek.

## Bekötés Claude számára

1. A tools/choreo/progression.js kódját a Difficulty mellé tedd. A külön kísérleti kapcsoló alatt a buildChoreo1 elején hívd a buildChoreo9(a) függvényt. Ez a buildChoreo0 után, a régi energyFit, rampFit és fitDifficulty nélkül dolgozik. Ezeket utólag sem szabad ráengedni. A korábbi, a saját, a DC és a torna útvonala külön marad. A 3D tanult klipeket ez a változat egyelőre nem választja, a háttértáncos és a szabad bemutató nem része a szintkvótának.
2. A buildChoreo0 paramétereinél vedd át az alt értéket és add tovább a buildPro objektumában. A #155-ben elveszik, így a mag nem változik. A guard ellenőrzi a négy különböző tervet. A követendő részeknél a szint, szerep, adminisztrátori tiltás, intenzitás, ütemhossz, terhelési sorozat és gyorsulás egy választásban érvényesül. Heves szakaszon egy könnyebb lépés lehet tartalék a sebességplafon megtartásával. A reserve mutatja az ilyen helyek számát. A terhelési korlát Haladó szinten 24, Profin 48 egymást követő nehéz ütem, első próbára választott értékek.
3. Ha a buildChoreo9 null értéket ad, a #155 egyszerűsített, majd alapmozdulatos tartalékát csak újraellenőrizve engedd tovább. Az eredeti tervet ne jelöld sikeresnek. Kezeld a null eredményt a lejátszó, a stúdió és a mentés előtt. A diffFail jelzés és az indítás tiltása maradjon meg, ha nincs elfogadott terv. A mérésben a null sikertelen, a régi tartalékláncot nem használja. Az élő csere maradjon kikapcsolva, a tervkulcs külön verziót kapjon.
4. A segCyc3 és segRot függvényben az (t-s.start)/s.bd helyi ütemet a clipTime9(s, (t-s.start)/s.bd) függvényen vezesd át az eltolás hozzáadása előtt. A két út ugyanazt az időt használja. A módszer a határokon lelassítja a forrásmintát, így az átúszás alatt nem ugrik vissza a felvétel másik végére. A valóban egymást követő nyers kliprészek folytonos ideje megmarad. Mentés és visszatöltés esetén a seam9, joinPrev9, joinNext9 és noLive jelölések maradjanak meg. A tesztfuttatóban a pontos beillesztési pontok is látszanak.
5. A Mixamo főrészt ne engedélyezd globálisan. A külön stresszteszt 75/75 klipet külön-külön két rögzített szomszéd közé tesz 120 BPM-en. A két határ nyers csúcsrángása közül a nagyobb értéket hasonlítja össze. Ez más skála, mint a jerkB. Kilenc klipnél 10%-nál nagyobb romlást mértünk. MX8ab96000, MX7677a400, MX22304700, MX22304700v2, MX22304700v7, MX93197300v2, MX343eaf00, MX343eaf00v2, MX343eaf00v3. A többit sem minősíti minden párosításra ez a teszt. A láncolt mozgások nem általános egyedi cserejelöltek.
6. Bekötés után futtasd a böngészős mérést és a TV-s összevetést. A próba nem módosítja az élő játékot. A beillesztés után a mérőprogram memóriabeli cseréit a végleges hívásokra kell átállítani.

## Futtatás a #155 gyökeréből

A fájlokat a tesztprogram helyben olvassa. Kizárólag a megbízható projekt saját kódjával futtatandó. A qa az eredeti referencia mozgásminőségi küszöbeit ellenőrzi, a tervhash jóváhagyása a külön böngészős kapu feladata.

```sh
python -m unittest discover -s tests/choreo -p 'test_progression.py'
node tools/choreo/benchmark_progression.js qa old
node tools/choreo/benchmark_progression.js qa on
node tools/choreo/benchmark_progression.js qa mx
node tools/choreo/benchmark_progression.js bench mx
node tools/choreo/benchmark_progression.js seam mx
```
