# ASTRA-008 · A tánc nehézsége öt szinten

**Kísérleti modul, INTEGRATION_REQUIRED.** A játék főágán az eredeti választó marad érvényben. Az új változatot a stúdióban, külön kapcsolóval érdemes kipróbálni. A 15 elutasított eset és az élő cserék ellenőrzése miatt alapértelmezett kiadásra még nem javasolt.

## Mit kap a játékos?

A terv a táncolandó ütemek arányát szabályozza. A hosszabb és az ismétlődő részek többet számítanak. A szabad bemutatót külön kezeli, mivel ott nem kell utánozni a táncost. A célértékek az első beállítások, táncosokkal még kalibrálandók.

| Szint | 0–20 | 21–40 | 41–60 | 61–80 | 81–100 |
|---|---:|---:|---:|---:|---:|
| Kisgyerek | 90% | 10% | 0% | 0% | 0% |
| Junior | 45% | 40% | 15% | 0% | 0% |
| Senior | 50% | 40% | 10% | 0% | 0% |
| Haladó | 5% | 30% | 45% | 20% | 0% |
| Profi | 0% | 10% | 25% | 45% | 20% |

A felső határ kötelező a modul által elfogadott tervben. A többi arány közelítendő cél. A Profi első oszlopának nullája a nagyon könnyű lépések kerülését jelenti. A dal elején és végén az alacsonyabb pontszám előnyt kap. A tervező hátrébb sorolja az egymást követő nehéz nyolcasokat, de nem garantálja a sorozat hosszát. A refrén azonos lépéseit csoportban kezeli. Kényszerhelyzetben egyedi cserét is enged, ezt a rescued számláló mutatja.

## Pontozás

A tools/choreo/difficulty.js a ténylegesen betöltött mozgásból számol, csak tervezéskor. A 17 pontos mozgásoknál közel negyedütésenként mintáz, törzshosszra normál. A lábmunka és támaszváltás 20%, a kéz és láb egyidejű, aszimmetrikus aktivitása 20%, a félütések körüli mozgás 15%, a tempó, egyensúly, vállfordulás és két láb egyidejű emelése egyenként 10%, a két ütéssel korábbi póztól vett eltérés 5%. A referenciaértékek a készlet eloszlásán alapuló becslések. A tényleges tánctempó 60 / bd, így a féltempós dalok helyesen szerepelnek.

A kézzel készített 2D mozgásoknál a kulcspózok szögváltozása ad durvább becslést. A támasz, ugrás és megjegyezhetőség közelítés. A kombináció pontja a lépéseken túl a tükrözött végpontokat, lábmagasság-különbséget, rendelkezésre álló időt, új elemeket és terhelési sorozatokat is figyelembe veszi. A szinthatár az egyedi lépésekre vonatkozik. A kombinációs pont külön diagnosztika.

## Claude integrációja

1. A difficulty.js és difficulty_host.js forrását a közös generátor hatókörébe illeszd. Az új kísérlethez külön kapcsoló és tervkulcs kell. A régi motor, saját koreó, torna és a DC összehasonlítás maradjon érintetlen. A gyerek saját útvonala külön támogatott.
2. A buildPro0 végén a ch.entryExit hozzárendelésnél egy WeakMapben kösd a teach listát a ch objektumhoz. Ezt még a RAW készlet visszaállítása előtt tedd meg. Az adatot ne írd a mentett tervbe.
3. A buildChoreo1 végén a trimQuiet után, a recentPut és a terv mentése előtt hívd a fitDifficulty(ch,a,pools.get(ch)) függvényt. A null eredmény kihagyott útvonal. A blocked eredmény elutasított terv, az eredeti szegmensek nem módosultak. Ezt ne mentsd ellenőrzöttként és ne indítsd el az új módban. A stúdió jelezze az unresolved helyeket és a szinthatár feletti ütemek számát. Az after ilyenkor az elutasított jelölt adata.
4. Siker esetén a modul újraépíti az időzített pózokat, a pontozási listát és az azonos mozgást követő háttértáncost. A cserélt tervből frissítsd a palettát és a chorusNames mezőt. Az élő refréncseréket az első próbán kapcsold ki. Később minden élő változtatás után ellenőrizd újra a Difficulty.audit(ch.segs,level) eredményét, a tiltásokat és az energiafeltételeket. A meglévő mentett terveket és a szintváltáskor már lejátszott részt hagyd érintetlenül.
5. Élesítés előtt mérd a TV tervezési idejét, memóriáját, az átmeneteket, az eredeti és új lépések változatosságát és a tényleges követhetőséget. A teljes testfordulat, ízületi terhelés és az egyéni képesség nem vezethető le megbízhatóan ebből a pontszámból.

## Reprodukálható mérés

A repó gyökeréből futtasd a `python -m unittest discover -s tests/choreo -p 'test_difficulty.py'` és a `node tools/choreo/benchmark_difficulty.js` parancsot. A mérés 00a0826 főági kódot használt. A Node külön környezetében a fájlból olvasott buildChoreo1 készítette a terveket. A teach listát csak memóriában tette elérhetővé. A 680 bejegyzés mindegyike pontozható volt 110 BPM-en. A MOVES2 katalóguspróbája Pop/Haladó beállítású, a daltervek az adott szint valódi változatát használják.

13 stílus × 6 tempó × 5 szint, 150 másodperc, 90–135 BPM, három energiafokozat. A próbák felében szintetikus energiatérkép szerepelt. A táblázat csak a 375 elfogadott terv előtte és utána értékeit tartalmazza. Az átlag dalonkénti, a százalék ütemenként súlyozott. Kerekítés miatt az összeg eltérhet 100%-tól.

| Szint | Elfogadott | Átlag előtte → utána | Nagyon könnyű | Könnyű | Közepes | Nehéz | Extrém |
|---|---:|---:|---:|---:|---:|---:|---:|
| Kisgyerek | 77/78 | 28,13 → 12,06 | 83,3% | 16,7% | 0% | 0% | 0% |
| Junior | 78/78 | 37,48 → 19,01 | 50,2% | 41,9% | 7,9% | 0% | 0% |
| Senior | 78/78 | 35,31 → 18,14 | 52,2% | 41,2% | 6,7% | 0% | 0% |
| Haladó | 70/78 | 44,62 → 45,31 | 7,1% | 29,9% | 45,2% | 17,8% | 0% |
| Profi | 72/78 | 47,00 → 59,59 | 0% | 18,4% | 25,8% | 37,5% | 18,3% |

Az elfogadott terveknél 10 552 szinthatár feletti ütemből nulla maradt. A 15 elutasításból egy Kisgyerek Rock 108 BPM, kettő Haladó Techno 117 és 135 BPM, tizenkettő Haladó vagy Profi House és Deep House 99, 117 és 135 BPM. Az utóbbi 14 esetben a szintplafon teljesült, de nem volt minden helyhez a többi feltétel szerint elfogadható megoldás. Az elutasítás helyeit a benchmark kiírja. Következő feladat a szűrők okainak külön naplózása és a szűk készletek kezelése. A mérés nem tartalmaz élő videót, felhős tanult tárat, emberi értékelést vagy TV-renderelést.
