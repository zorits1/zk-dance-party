# ASTRA-001 · A videós koreográfia idővonala, v1

A teljes tánc sorrendjét az előfordulások őrzik. Egy ismétlődő A lépésnek lehet egyetlen könyvtári azonosítója és tíz különböző előfordulása. A pontozáshoz és lejátszáshoz továbbra is szükséges a megfelelő mozgásadat. Az idővonal önmagában nem animáció.

## Adatút az ASTRA-002 és az INT-002 számára

1. A követő kimenetéből még a simítás előtt rögzítsd az eredeti képkockaidőket, az ok és cut maszkot. A tracker tényleges értéke sam3d vagy mediapipe. A HF hibáját ne címkézd sikeres tartalékfutásnak. A valódi mintavételi időket használd, ha rendelkezésre állnak. Csak fps esetén az i. kép ideje round(1000*i/fps) ms, timebase=fps_estimate. Változó képrátánál ez becslés. A cut[i] új snittet kezd az i. képnél. Táncosváltás és kieső követés is új folytonos részt kezd.
2. A nyers időrácson, a mocap_to_moves.extract pontozási, hasonlósági, maxn és loopfix szűrése előtt vedd fel az összes vizsgálható ablakot. A jelöltek átfedhetik egymást. A 12/8 klipes könyvtári korlát az idővonalra nem vonatkozik. A jelenlegi kerekített t és a t0 % period önmagában nem őrzi meg a zenei egyet. Az első igazolt egyest külön rögzítsd.
3. A kiválasztott sorozatot folytonos részenként, időben növekvően állítsd elő. Azonos bemenet és beállítás esetén azonos eredmény kell. Holtversenyben a korábbi startMs, majd a lexikografikusan kisebb occurrenceId nyer. Ne távolítsd el az ismétlődéseket. Csak igazoltan szomszédos előfordulások között lehet átmenet.
4. A learn_worker.process sikeres moves írása után az aktuálisan kapott moveId kerüljön a privát leképezésbe. Az el nem mentett ablak is maradjon meg. A stúdió learnModel kézi CHOREO statisztikáit külön kezeld. A gép saját remixét ne tanítsd vissza.

## Logikai JSON és mértékegységek

Egy dokumentum egy forrás egyetlen, kiválasztott táncosának feldolgozása. Minden időtartomány balról zárt, jobbról nyitott. Minden idő egész ms a videó elejétől, a beat egy zenei ütés, 8 beat egy nyolcas. A v1 egész ütésre illesztett ablakokat támogat.

| Mező | Jelentés |
|---|---|
| meta | schema=choreo_timeline_spec, version=1, generator, sourceHash, created. A created a forrásverzió rögzített UTC ideje. |
| sourceId, sourceRevision | Átlátszatlan, Firebase-kulcsként használható azonosítók. Új időrács, követő, beállítás vagy kiválasztás új revízió. |
| rights | pending, allowed vagy denied. Az allowed csak az engedélyezett belső tanításra vonatkozik. |
| tracker, timebase, durationMs | A teljes revízió közös mezői. timebase lehet pts vagy fps_estimate. |
| beatMs | Szigorúan növekvő határok a videóban, a záróhatárral együtt. Változó tempót is megőriz. |
| firstOne | Az első igazolt zenei egyes indexe. Ha ismeretlen, hagyd el, automatikus frázis nincs. |
| runs | Folytonos, egymást nem átfedő követett részek időrendben. Egyedi cutId, startMs, endMs. A köztes hézag kiesést jelent. |
| candidates | Egyedi occurrenceId, cutId, startMs, endMs, beatStart (0-tól), beatCount (>0), reviewState (pending, approved, rejected, revoked), opcionális moveId. A hiányzó moveId feloldatlan. |
| selected | Kiválasztott occurrenceId-k időrendben, ismételt azonosító és átfedés nélkül. |
| transitions | A selected minden közvetlen szomszédjára egy [from,to,kind] hármas. kind=join csak azonos cutId és pontosan egyező idő- és ütemhatár esetén, különben break. |
| phrases | [első occurrenceId, utolsó occurrenceId, ütés] hármasok. Csak egybefüggő 8, 16 vagy 32 ütés a firstOne-tól számított nyolcashatáron. Egymásba ágyazhatók. |

A jelölt kezdete beatMs[beatStart], vége beatMs[beatStart+beatCount]. A teljes ablak egyetlen run része. Az occurrenceId legyen stabil az adott revízión belül, például a cutId és az ütemhatárok összefűzése. Szomszédos snittek között időhézag nélkül is break szükséges. A transitions az eredeti folytonosságot őrzi, a jóváhagyást ettől függetlenül kell vizsgálni.

## Futtatható, szintetikus példa

A–A′–B–A 120 BPM-en, majd közvetlen vágás. A második A ugyanarra a lépésre mutat. Az x jelölt átfed, ezért kimarad. Az utolsó snitt még nem jóváhagyott. A mintában a hash helykitöltő.

```json
{
 "meta":{"schema":"choreo_timeline_spec","version":1,"generator":"tools/choreo/timeline_build.py","created":"2026-12-18T00:00:00Z","sourceHash":"0000000000000000000000000000000000000000000000000000000000000000"},
 "sourceId":"demo","sourceRevision":"r1","rights":"allowed","tracker":"sam3d","timebase":"pts","durationMs":20000,
 "beatMs":[0,500,1000,1500,2000,2500,3000,3500,4000,4500,5000,5500,6000,6500,7000,7500,8000,8500,9000,9500,10000,10500,11000,11500,12000,12500,13000,13500,14000,14500,15000,15500,16000,16500,17000,17500,18000,18500,19000,19500,20000],"firstOne":0,
 "runs":[{"cutId":"s1","startMs":0,"endMs":16000},{"cutId":"s2","startMs":16000,"endMs":20000}],
 "candidates":[
  {"occurrenceId":"a","cutId":"s1","startMs":0,"endMs":4000,"beatStart":0,"beatCount":8,"reviewState":"approved","moveId":"A"},
  {"occurrenceId":"x","cutId":"s1","startMs":2000,"endMs":6000,"beatStart":4,"beatCount":8,"reviewState":"pending"},
  {"occurrenceId":"b","cutId":"s1","startMs":4000,"endMs":8000,"beatStart":8,"beatCount":8,"reviewState":"approved","moveId":"A_prime"},
  {"occurrenceId":"c","cutId":"s1","startMs":8000,"endMs":12000,"beatStart":16,"beatCount":8,"reviewState":"approved","moveId":"B"},
  {"occurrenceId":"d","cutId":"s1","startMs":12000,"endMs":16000,"beatStart":24,"beatCount":8,"reviewState":"approved","moveId":"A"},
  {"occurrenceId":"e","cutId":"s2","startMs":16000,"endMs":20000,"beatStart":32,"beatCount":8,"reviewState":"pending"}
 ],
 "selected":["a","b","c","d","e"],
 "transitions":[["a","b","join"],["b","c","join"],["c","d","join"],["d","e","break"]],
 "phrases":[["a","a",8],["a","b",16],["a","d",32]]
}
```

## INT-002 · privát Firebase RTDB és migráció

Javaslat: privateChoreo/v1/{sourceId}/revisions/{sourceRevision}/payload és mellette activeRevision a forrás alatt. Csak kijelölt szerkesztő olvashat, írás a hitelesített feldolgozóé. Ellenőrizd a szülőszintű engedélyeket is. A szabályok és emulátorteszt elkészültéig csak offline használható. A játék kliense nem tölti le az idővonalat. A forrásvideó, nyers pontok és letöltési URL nem részei a dokumentumnak.

A sourceHash a bemeneti leíró SHA-256 lenyomata. A leíró tartalmazza a forrás és a követési adatok tartalmi lenyomatait, az időrácsot, a táncoskiválasztást, a követő verzióját és a generátor beállításait. Kanonikus JSON: UTF-8, rendezett objektumkulcsok, tömör elválasztók, NaN nélkül, egész időértékek. A revízió újrafuttatása azonos tartalomnál idempotens. Eltérő tartalommal tilos felülírni. Üres listát az RTDB elhagyhat, beolvasáskor normalizáld. Ellenőrzött, teljes írás után tranzakcióval válts aktív revíziót, csak a várt előző értékről. Hiba esetén maradjon olvasható a régi.

Az emberi döntéseket külön reviews/{sourceRevision}/{occurrenceId} ágon, a forrás alatt kezeld. A payload állapota pillanatkép. A visszavonás azonnal kizárja az érintett lépést és mindkét szomszédos kapcsolatát. Tanításhoz friss engedély, approved állapot, feloldott moveId, movemeta.ok===true és tiltásmentesség kell. Ne hidald át az elutasított lépést. A stúdió gépi javaslata nem jóváhagyás.

A meglévő moves és movemeta változatlan. Pontos idő nélküli régi lépések csak a könyvtárban maradnak. Ne következtess sorrendre a sorszámból. Elérhető, engedélyezett eredetit új revízióként dolgozz fel, az összerendelést ellenőriztesd. Visszaállításkor az aktív mutatót állítsd vissza, a frissebb tiltásokat továbbra is tartsd meg.

Ez a privát dokumentum nem TV-s adatcsomag. Későbbi játékexport csak jóváhagyott származtatott adatokkal, verziózott metaadatokkal, legfeljebb 1 MB-ban történhet. ASTRA-002 építi az idővonalat, INT-002 kezeli a tárolást. Az alábbi teszt a szerződés példáját vizsgálja, nem a követő pontosságát.

`python3 -m unittest discover -s tests/choreo`
