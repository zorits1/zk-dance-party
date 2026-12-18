# Videós frázistanulás · adminisztrátori háttérmodul

A modell a privát INT-002 idővonalakból kérésenként újratanulja a jóváhagyott lépések követési gyakoriságát és az átfedő 8, 16, 32 számolásos mintákat. A forrás a már feldolgozott videó. A modell nem tölt le videót és nem kér új MP4-et.

## Claude · bekötési pont

A szerveroldali tanítóban, a projekt gyökeréből importálva, az adminisztrátor kifejezett javaslatkérésére hívható.

```python
from tools.choreo.phrase_model import from_worker

draft = from_worker(
    fb, playlist_source_ids, current_permissions, song_beat_ms,
    first_one=song_first_one, style=style_code, seed=plan_seed,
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

A javaslat a lehető leghosszabb illeszkedő frázisokat választja. A súly a minta gyakoriságát, a belépő átmenet gyakoriságát és a céltempó egyezését növeli, az ismételt teljes frázisét csökkenti. A frázison belüli ismétlések megmaradnak. Közös lépésazonosítók nélkül két videó között csak új szakasz kezdődhet. A seed azonos bemenet mellett megismételhető sorsolást ad.

## Rövid próba

`python -m unittest discover -s tests/choreo -p test_phrase_model.py`

Szintetikus SAM → timeline_store.build → privát tároló olvasásának utánzata → tanulás → új ütemrácsú javaslat. A valódi stúdióhívás és az adminisztrátori döntések felülete még bekötendő.
