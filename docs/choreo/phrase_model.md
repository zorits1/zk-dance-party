# Videós frázistanulás · adminisztrátori háttérmodul

A modell a privát INT-002 idővonalakból kérésenként újratanulja a jóváhagyott lépések követési gyakoriságát és az átfedő 8, 16, 32 számolásos mintákat. A forrás a már feldolgozott videó. A modell nem tölt le videót és nem kér új MP4-et.

## Claude · bekötési pont

A szerveroldali tanítóban, a projekt gyökeréből importálva, az adminisztrátor kifejezett javaslatkérésére hívható.

```python
from tools.choreo.phrase_model import from_worker

draft = from_worker(
    fb, playlist_source_ids, current_permissions, song_beat_ms,
    first_one=song_first_one, style=style_code, seed=plan_seed,
    audio=song_map, chorus=chorus_ranges, moves=approved_move_cache,
)
```

- Az fb a learn_worker.fb függvény. Csak GET hívások történnek. Az eredmény és a köztes gyakoriságok privátak. A forráslistába az INT-002 tárolási azonosítói kerüljenek az import sorrendjében. Egy videóhoz egyelemű lista kell.
- A current_permissions megbízható adminisztrátori döntésekből, frissen összeállított szótár. Példa egy forrásra: `{sid: {"revision": active_revision, "rights": "allowed", "firstOne": confirmed_beat_index}}`. A firstOne nullától számolt ütemindex. Csak igazolt érték használható. A választható külső első ütés nem írja felül a tárolt firstOne értéket. A kliens által küldött engedély önmagában nem megbízható. Hiányzó engedélynél ne generálj automatikus jóváhagyást.
- Az eredeti payload pending jogállapotához friss, azonos revíziójú allowed döntés kell. A denied kizár. Ezen felül szükséges a reviews/{rev}/{occurrenceId} approved döntés, mentett moveId, valódi logikai movemeta.ok és tiltásmentesség. Új javaslat előtt olvasd újra a jogosultságokat, mentés és lejátszás előtt ellenőrizd ismét az engedélyeket, a lépések meglétét és a tiltásokat.
- A jelenlegi mentő BPM és t0 alapján állít elő ütemrácsot. A modul változó ütemközöket is elfogad, de nem javítja a forrás ütemfelismerését. Ha a hiteles egyes nem esik a selected nyolcasok rácsára, az érintett lépéseket kihagyja. Ilyenkor új idővonal szükséges igazolt first_one értékkel. Korábbi jóváhagyás más revízióra nem vihető át.
- A célrács egész ezredmásodpercek növekvő listája záróhatárral. A draft elemei moveId, beatStart, startMs, endMs, phraseBeats (csak fráziskezdeten pozitív), boundary mezőket adnak. A section új kezdet, nem tanult átmenet. Az esetleges maradékot a remainingBeats jelzi. Üres javaslatnál maradjon a korábbi szerkesztői terv.
- A statuses azonos sorrendben jelzi a learned, duplicate, unavailable, changed, permission_required, denied, downbeat_required vagy no_approved_steps állapotot. Az eredményt csak előnézetként jelenítsd meg. Az approved mindig hamis. Gépi tervet ne küldj vissza a tanítóba. A TV és az alapmotor nem olvas privát idővonalat.

## Mit tanul?

A train függvény a megszakítás nélküli szakaszokon számol. A transitions az irányított párok előfordulásszáma. A phrases kulcsa a lépéssor és a nyolcasok tényleges hossza ezredmásodpercben. A variants lépésenként számolja a különböző poseHash mintákat. Ez a minták azonosságát méri, nem ismer fel új mozdulatosztályokat. A modell meglévő lépésazonosítókat kombinál, nem szintetizál új csontvázmozgást.

## Daltervezés

A teljes módhoz Claude adja át a következő adatokat a szerveroldali hívásnál.

- Az audio a játék meglévő hangtérképe. Az e és az opcionális p másodpercenkénti számsor, a dal elejétől. A nyolcasok helyi energiáját a dal mediánjához, a lépések mozgásintenzitását a deltaRmsMicro szerinti rangjukhoz viszonyítjuk. Az eltérő képfrekvencia és a követési zaj befolyásolhatja a rangsort.
- A chorus a stúdió által meghatározott [kezdés, vég] időpárok listája másodpercben. A nyolcas középpontja dönti el a besorolást. A tervező nem nyújt frázist szakaszhatáron át. Azonos refrénpozíció és frázishossz esetén ugyanazt a motívumot hozza vissza. A refrént nem találja ki hiányzó adatokból.
- A moves az admin által már betöltött, aktuális engedélyekkel szűrt {moveId: {j3: ...}} tár. Csak az engedélyezett dalstílus és nehézség lépéseit add át. A hiányzó vagy hibás j3 ilyenkor kizárja a jelöltet. A formátum a játék decodeJ3 függvényének megfelelő 17 × 3 előjeles int16 képenként, százados skálával. Az első és utolsó három kép csípőhöz viszonyított ízületi pozícióinak és sebességeinek eltérése rontja a pontot. Ez becslés a vázadatokból, nem a renderelt avatar mérése.
- A tervező legfeljebb 12 tervet tart meg minden frázishatáron. Figyelembe veszi a tanult párok és hármasok gyakoriságát, a tempót, energiát, 3D folytonosságot és az ismétlődést. Azonos hosszúságú jelölteket versenyeztet, az adott szakaszba férő leghosszabb tanult egységgel. A seed a közeli pontszámok közti választást befolyásolja. A frázison belüli szándékos ismétlés megmarad. Ismeretlen kapcsolat új szakasz marad.
- Hiányzó opcionális bemenetnél az adott pontozás kimarad. A motionCompared és energyMatched a rendelkezésre álló adatok jelzője. A mozgásanyag, jogosultság, ütemrács és mentés kezelése az előző pontok szerint marad. A terv ellenőrzésre vár, automatikusan semmit nem publikál.

Az első öt szintetikus próba a korábbi modult fedte le. Az új daltervezőt helyben nem futtattuk.
