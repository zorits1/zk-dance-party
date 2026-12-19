# ASTRA-009 · Nehézség, energia és mozdulatváltás

**INTEGRATION_REQUIRED** · A #155 5c31e4e állapotához újramért kísérlet. Az index.html, az öt célprofil, a CI határértékei és a referenciafájl érintetlenek. A Mixamo főrészt a próbán kívül hagyjuk kikapcsolva.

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

## Claude · alkalmazható bekötés a #155 5c31e4e változatához

A #156 átvétele után a gazda futtathatja a repó gyökeréből. Az első parancs csak ellenőrzi az alkalmazhatóságot. A második az index.html fájlt módosítja. A generátor önmagában kizárólag a szabványos kimenetre ír, eltérő beillesztési pontnál leáll.

```sh
python tools/choreo/progression_patch.py | git apply --check
python tools/choreo/progression_patch.py | git apply
python -m unittest discover -s tests/choreo -p 'test_progression.py'
python tests/browser/choreo_qa.py --check
```

A generált változat az új motoron aktív. A Korábbi és a `?progression=0` letiltja. Az eredeti Mixamo-kapcsoló marad kikapcsolva. A 3D tanult klipek nem választható új cserejelöltek. A saját, a torna, a korábbi és a DC útvonal megmarad. A gyerek saját készletet kap. Az energiaillesztés, a gyorsulási korlát és a nehézség egy választásban érvényesül. Heves szakaszon egy könnyebb lépés lehet tartalék a sebességplafon megtartásával.

A buildChoreo0 átadja az alt értéket. A normál négy próbát a gazda egyszerűsített, alaplépéses, majd tiltott indítási ága követi. A gazda eredeti diffFail jelzését, a stúdiót és a telefonos hibakezelést megőrzi. Az új tervkulcs df9. Betöltéskor az azonosítók, időpontok, szakaszok és tükrözések egyezése esetén a frissen ellenőrzött mozgásobjektumok maradnak használatban, a kliphatárokkal együtt. Eltérésnél a friss változat lesz az irányadó. Ez a próba az ismételt generálást előnyben részesíti a korábban rögzített, eltérő tervvel szemben. Az adminisztrátori jóváhagyás vizsgálata kikerült a sorvégi megjegyzésből.

A #155 legfrissebb tartalékpróbáin 15 egyszerűsített és 15 alaplépéses terv megfelelt. A 15 kikényszerített hibánál bekapcsolt az indítás tiltását kérő diffFail jelzés. A felület tényleges viselkedését még böngészőben kell ellenőrizni. A helyi mérés az alkalmazható javítással bájtra azonos kódot használ. A teljes alkalmazásszkript szintaktikai próbája sikeres. A tervhash ellenőrzése öt megváltozott táncszint miatt várhatóan továbbra is jelezni fog. A torna azonosítója változatlan. Az eredeti referencia és a határértékek változatlanok, ezek felülírása nem része a javításnak.

## Mixamo és további ellenőrzés

A Mixamo főrészt ne engedélyezd globálisan. A külön stresszteszt 75/75 klipet külön-külön két rögzített szomszéd közé tesz 120 BPM-en. A két határ nyers csúcsrángása közül a nagyobb értéket hasonlítja össze. Ez más skála, mint a jerkB. Kilenc klipnél 10%-nál nagyobb romlást mértünk. MX8ab96000, MX7677a400, MX22304700, MX22304700v2, MX22304700v7, MX93197300v2, MX343eaf00, MX343eaf00v2, MX343eaf00v3. A többit sem minősíti minden párosításra ez a teszt. A láncolt mozgások nem általános egyedi cserejelöltek.
Bekötés után futtasd a böngészős mérést és a TV-s összevetést. A próba nem módosítja az élő játékot.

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
