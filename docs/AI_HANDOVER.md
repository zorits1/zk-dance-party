# Cut The Rug – AI átadás-átvételi napló (közös)

Ezt a fájlt **Claude és az Astra (GPT-6.3) is olvassa és frissíti**. A `CLAUDE.md` és az `AGENTS.md` erre a fájlra hivatkozik.
Minden munka elején olvasd el, minden munka végén frissítsd (feladatlista, lefoglalt fájlok, ág, commit, teszteredmény, következő lépés).
Cél: a két AI között a lehető legkevesebb kézi közvetítés legyen – minden átadás ebben a fájlban és PR-okban történik.

Utolsó frissítés: 2026-12-18 14:30 – Claude

---

## 1. Szerepek és felelősség (Zori döntése, 2026-12-18)

| Ki | Szerep | Felelősség |
|---|---|---|
| **Zori (Kohuth Zorán)** | Product Owner | prioritások, TV-s tesztelés, **minden élesítés végső jóváhagyása** |
| **Astra (GPT-6.3)** | **a koreográfiai rendszer elsődleges fejlesztője** | videóelemzés; koreográfiák tanítása; új tánclépések létrehozása; eredeti koreográfiák rekonstruálása; koreográfiai kombinációk; Motion Graph továbbfejlesztése; mozgásminőség optimalizálása; saját AI-tanulómodell; zenei és koreográfiai intelligencia; a koreográfiai algoritmusok Python-kódja. Másodlagos: független kódellenőrzés |
| **Claude** | az alkalmazás vezető fejlesztője, integrátora és koordinátora | `index.html`, `firebase-rules.json`, `.github/workflows/*`, frontend és integráció (az Astra algoritmusainak beépítése), TV-teljesítmény, regressziós tesztek, élesítés (Zori jóváhagyása után), ennek a naplónak a karbantartása |

**Közös fájlok** (módosítás előtt egyeztetni kell, a 4. pontban lefoglalni): `tools/learn_worker.py`, `tools/mocap_to_moves.py`, `tools/pro_moves.py`, `tools/build_motion_graph.py`, `data/*` (a `data/choreo/` kivételével – az az Astráé), `tests/browser/choreo_qa.py`, `assets-manifest.json`, ez a fájl.

## 2. Kötelező szabályok

1. **Minden fejlesztés külön ágon**, PR-ral; közvetlen push a `main`-re tilos. Ágelőtag: Astra `astra/…`, Claude `feat/…`, `fix/…`, `docs/…`.
2. **A `main`-re kerülés = élesítés** (a Cloudflare Pages workflow azonnal kiteszi a cutrug.pages.dev-re). Ezért zöld CI **és Zori kifejezett jóváhagyása** nélkül nincs merge. Kivétel: kizárólag dokumentációt / tesztet / CI-t érintő PR, amely a játékot nem változtatja.
3. **Az A koreó-motor marad az alapértelmezett.** Minden mozgás- vagy koreóváltozás kapcsoló mögé kerül, és csak Zori TV-s A/B összevetése után lehet alap.
4. **`index.html` gazdája Claude.** Az Astra ehhez specifikációt ad (`docs/choreo/…`), a beépítést Claude végzi (3. pont: integrációs szerződés).
5. **Egymás munkáját nem írjuk felül.** Mielőtt fájlhoz nyúlsz, nézd meg a 4. pont lefoglalási táblázatát; ha más foglalta, a PR-ban egyeztess.
6. **Automatikus javítási körök**: egy feladaton belül legfeljebb **2** ellenőrzés→javítás kör; utána Zori dönt.
7. **Titkok**: a GitHub-secretek (FB_ADMIN_EMAIL, FB_ADMIN_PASSWORD, YT_API_KEY, FIREBASE_SERVICE_ACCOUNT, HF_TOKEN, CLOUDFLARE_API_TOKEN, CLOUDFLARE_ACCOUNT_ID) értékét soha nem írjuk ki és nem kérjük chatben.
8. **Eredeti videók és nyers mozgásfelvételek SOHA nem kerülnek a nyilvános repóba** (3.4).
9. **Régi ágakat nem törlünk** (Zori döntése). Fizetős API-t nem aktiválunk. Játék közben nincs AI API-hívás; a TV (Mali-G52, 26–35 FPS) teljesítménye elsődleges.
10. **Automatikus feladatindítás** (pl. GitHub-webhook → ChatGPT Work): csak sikeres, dokumentált próba után tekintjük működőnek (ASTRA-006). A közvetlen OpenAI-belépést Claude felhős környezetében egyelőre nem erőltetjük.
11. Commit/PR végén: `Co-Authored-By:` sor a szerzővel.

## 3. Integrációs szerződés (Astra → Claude)

Az Astra algoritmusai így kerülnek be a játékba, kézi közvetítés nélkül.

### 3.1 Hol dolgozik az Astra
| Mi | Hova |
|---|---|
| Python-kód (algoritmusok, elemzők, tanítás) | `tools/choreo/` (az Astráé) |
| Tesztek | `tests/choreo/test_*.py` (unittest/pytest, **hálózat nélkül**) |
| Specifikációk, adatformátumok | `docs/choreo/*.md` |
| A játéknak szánt kimeneti adat | `data/choreo/<név>_v<N>.json` (+ opcionálisan `.bin`) |

A közös `tools/` fájlokat (`learn_worker.py`, `mocap_to_moves.py`, `pro_moves.py`, `build_motion_graph.py`) az Astra is módosíthatja, de előtte a 4. pontban lefoglalja.

### 3.2 A kimeneti adat kötelező formája (`data/choreo/…`)
- Felső szint: `{"meta": {...}, ...}`; a `meta`-ban: `schema` (a `docs/choreo/` spec neve), `version` (egész, változáskor nő), `generator` (a `tools/choreo/` script), `sourceHash` (a bemenet lenyomata), `created`.
- **Determinisztikus**: azonos bemenet → bitre azonos kimenet (véletlen csak rögzített maggal).
- Méret: játékba szánt fájl ≤ 1 MB (a TV tölti le); nagyobb adat offline marad.
- Csak mozdulat-**azonosítókra** hivatkozzon (`data/pro_moves.json`, `data/mixamo_moves.json`, felhős `moves/<id>`); azonosító egyedi.
- Új `data/` fájl → **licenc-jegyzék** (`assets-manifest.json`) bejegyzés; az asset-kapu CI-ban ellenőrzi.

### 3.3 Hogyan építi be Claude
1. Az Astra PR-t nyit (`astra/…`), és a feladatlistában az állapotot `READY_FOR_REVIEW`-ra (játékba szánt eredménynél `INTEGRATION_REQUIRED`-re) állítja.
2. Claude: CI + saját ellenőrzés → betöltő az `index.html`-be **kapcsoló mögött** (mint a Koreó D / `data/motion_graph_v1.*`); a terv-kulcsba bekerül az adat verziója.
3. Claude mér (tervhash-kapu, változatosság, átmenetek, 3D-anatómia a valódi játék-úton, TV-teljesítmény) → `TESTING` → Zori TV-s A/B → `DONE`.
4. CI: a „Koreó-algoritmusok (Astra) tesztjei” workflow minden olyan PR-on lefut, amely a `tools/choreo/`, `tests/choreo/` vagy `data/choreo/` fájlokat érinti.

### 3.4 Eredeti videók és nyers adat – nem a repóba
- A tanítóvideók a Tanuló stúdión keresztül a Firebase `mocap/` ágába (darabolva) vagy privát tárhelyre (Google Drive, privát Hugging Face dataset) kerülnek – **soha nem a GitHubra**.
- A `.gitignore` kizárja a videó- és nyers mozgásfájlokat (`*.mp4`, `*.mov`, `*.webm`, `*.mkv`, `*.avi`, `*.npz`, `raw/`, `private/`); az asset-kapu minden jegyzéken kívüli fájlt elutasít.
- A repóba csak származtatott, kiadható adat kerül (azonosítók, időbélyegek, pontszámok, tömörített mozgáskulcsok), forrás-hivatkozással (`sourceId`) és jogosultság-jelöléssel.

## 4. Lefoglalt fájlok

| Fájl / terület | Foglalta | Ág | Mióta |
|---|---|---|---|
| `docs/choreo/choreo_timeline_spec.md`, `tools/choreo/` | Astra | `astra/choreo-timeline` | 2026-12-18 |
| `tools/choreo/timeline_build.py`, `tests/choreo/test_timeline.py` | Astra | `astra/timeline-build` | 2026-12-18 |
| `tools/pro_moves.py`, `tools/choreo/pro_ids_v1.json`, `tests/choreo/test_pro_ids.py` | Astra | `astra/pro-moves-ids` | 2026-12-18 |
| `tools/choreo/move_audit.py`, `tests/choreo/test_move_audit.py`, `data/choreo/move_quality_v1.json`, `docs/choreo/move_audit.md`, saját átadási sor | Astra | `astra/move-audit` | 2026-12-18 |
| `tools/choreo/motion_graph_v3.py`, `tools/choreo/compare_v3.py`, `tests/choreo/test_graph_v3.py`, `data/choreo/motion_graph_v3.json`, `docs/choreo/motion_graph_v3.md`, saját átadás | Astra | `astra/motion-graph-v3` | 2026-12-18 |
| `tools/choreo/phrase_model.py`, `tests/choreo/test_phrase_model.py`, `docs/choreo/phrase_model.md`, saját átadás | Astra | `astra/video-phrase-model` | 2026-12-18 |
| `tools/learn_worker.py`, `tools/mocap_to_moves.py`, `tools/choreo/recognition.py`, `tests/choreo/test_recognition.py`, `docs/choreo/recognition.md`, saját átadás | Astra | `astra/video-recognition` | 2026-12-18 |
| `tools/choreo/phrase_model.py`, `tests/choreo/test_phrase_model.py`, saját átadás | Astra | `astra/timeline-source-isolation` | 2026-12-18 |
| ASTRA-009 · progression.js, progression_patch.py, benchmark_progression.js, test_progression.py, progression.md | Astra | `astra/progression-v1` | 2026-12-19 |
| ASTRA-009 · progression.js, progression_patch.py, benchmark_progression.js, test_progression.py, saját átadás | Astra | `astra/junior-senior-balance` | 2026-12-19 |
| Nehézségi modul, adapter, mérés, tesztek, difficulty.md | Astra | `astra/difficulty-v1` | 2026-12-19 |
| Katalógusgráf, movement_selector, benchmark, kapcsolódó tesztek és dokumentáció | Astra | `astra/movement-catalog-v1` | 2026-12-19 |
| `index.html` | Claude | – | folyamatos |

## 5. Astra feladatlista

Állapotok: `TODO` · `IN_PROGRESS` · `READY_FOR_REVIEW` · `INTEGRATION_REQUIRED` · `TESTING` · `DONE` · `BLOCKED`

| TASK_ID | OWNER | STATUS | INPUT_FILES | EXPECTED_OUTPUT | DEPENDENCIES | BRANCH | RESULT | REVIEW_REQUIRED |
|---|---|---|---|---|---|---|---|---|
| ASTRA-009 · nehézség és folytonosság | Astra → Claude | INTEGRATION_REQUIRED | #155 | [Bekötés, tesztek, Mixamo-kivételek](choreo/progression.md) | Külön kapcsoló, Mixamo főrész KI | astra/progression-v1 | 5c31e4e bekötési csomag, 45/45 tartalékpróba, 390/390, gyerek jerkB 3,329, Junior uniq 0,578, Haladó rotB 1,399 | Claude + Zori |
| ASTRA-009 · Junior és Senior | Astra → Claude | INTEGRATION_REQUIRED | #155 e0bea8f | Azonos sávon belüli választás | #156 | astra/junior-senior-balance | 6,9 pont, 77/78 pár, 390/390 terv | Claude + Zori |
| ASTRA-008 · nehézség | Astra → Claude | INTEGRATION_REQUIRED | 680 bejegyzés, 5 szint | [Bekötés és letiltott esetek](choreo/difficulty.md) | Külön stúdiópróba | astra/difficulty-v1 | 375/390 elfogadott terv, 15 blokkolt, kiadás előtt javítandó | Claude + Zori |
| ASTRA-007 · átmenetek | Astra → Claude | INTEGRATION_REQUIRED | 547 egyedi 3D-klip | [Gráf és mérés](choreo/movement_profiles.md) | TV és stúdió, külön próba | astra/movement-catalog-v1 | 11 Python-teszt és JS rendben, bokaeltérés −5,0%, ismétlés +16 a katalógushoz képest | Claude + Zori |
| ASTRA-007 · közös katalógus | Astra → Claude | INTEGRATION_REQUIRED | 3 mozgásfájl, címkék, TV-tárak | [Katalógus és mérés](choreo/movement_profiles.md) | TV és stúdió | astra/movement-catalog-v1 | 416 szimulált profil, 141 → 276 külön lépés | Claude + Zori |
| ASTRA-007 · változatosság | Astra → Claude | INTEGRATION_REQUIRED | index.html | [Javítás és teszt](choreo/variety_default.md) | Claude alkalmazza | astra/variety-default-on | 5/5 izolált próba | TV + telefon |
| ASTRA-001 | Astra | DONE | `tools/mocap_to_moves.py` (106–161), `tools/learn_worker.py` (527–589), `tools/hf_space/app.py`, `index.html` 8704–8710 | `docs/choreo/choreo_timeline_spec.md`: videós koreográfiai idővonal (eredeti sorrend, ismétlések, időzítés ms + ütem, frázisok 8/16/32, átmenetek, vágások mint megszakítás, tracker, jelölt vs. kiválasztott előfordulás; mezők: `sourceId, sourceRevision, occurrenceId, startMs, endMs, beatStart, beatCount, cutId, tracker, moveId, reviewState`), privát és verziózott Firebase-útvonal javaslat, migráció | – | `astra/choreo-timeline` | v1 spec + 8 offline teszt | Claude (integrálhatóság), Zori (cél) |
| ASTRA-002 | Astra | DONE | ASTRA-001 spec, SAM Space kimenet (`.npz`: `kp3d`, `kp2d`, `camt`, `ok`, `cut`, `fps`) | `tools/choreo/timeline_build.py` + `tests/choreo/test_timeline.py`: SAM-kimenetből idővonal, determinisztikusan | ASTRA-001 | `astra/timeline-build` | offline SAM-idővonal + lista, 7 új teszt | Claude |
| ASTRA-003 | Astra | DONE | `data/pro_moves.json`, `data/mixamo_moves.json`, INT-005 idősoros export | `docs/choreo/move_audit.md` + `data/choreo/move_quality_v1.json`; 4 kategória: KEEP / REPAIR / REVIEW / BAN_CANDIDATE. Időtartam- és stílusfüggő küszöbök (dőlés 25/40/55°), roskadás több jelből (dőlés + csípőmagasság + térd + visszatérés), csavarás swing–twist felbontással (±180° átfordulás nélkül). Automatikus tiltás nincs. A gráf 129 mérés nélküli lépésének külön kezelése | INT-005 | `astra/move-audit` | 185 KEEP, 31 REVIEW + 130 eltérő vagy hiányzó mérés, 20 REPAIR, 0 BAN_CANDIDATE | Claude; **a tiltásokról Zori dönt** |
| ASTRA-004 | Astra | READY_FOR_REVIEW | `tools/pro_moves.py` | Stabil azonosítók kompatibilitási nyilvántartással: a meglévő azonosítók (a #127 `…b` is) változatlanok, az új kulcs a teljes forrásazonosítóból és a kezdőütésből készül, a feldolgozási sorrendtől független, ütközésnél a generálás hibával áll le. Teszt: egyediség, újragenerálási stabilitás, átrendezett bemenet, régi azonosítók változatlanok | – | `astra/pro-moves-ids` | 237 kompatibilis ID, 6 offline teszt | Claude |
| ASTRA-005 | Astra | TESTING | `tools/build_motion_graph.py`, `docs/motion_graph_report.md`, `docs/koreo_d.md`, ASTRA-003 | Motion Graph v3: külön mérőszám a lépés saját minőségére és az átmenetre. Induló átmenet-súlyok: testhelyzet 20, ízületi sebesség 18, lábkontaktus 18, súlypont 12, törzs 12, felkar-csavarás 10, intenzitás 5, ritmikai fázis 5 (%), csak összehasonlító mérés után véglegesítve. Ugyanaz az uint8 pontszám, a mátrix 732×732 ≈ 523 KiB marad. Később ritka gráf (32–64 legjobb folytatás, ismeretlenre semleges súly). Mérés a poseQ lejátszási úton, JLIM BE/KI, ismétlődés és változatosság | ASTRA-003 | `astra/motion-graph-v3` | 720 715 B, 55 460 pár, 5/5 új teszt | Claude (TV-teljesítmény), Zori (A/B) |
| ASTRA-002 · frázistanulás | Astra | INTEGRATION_REQUIRED | privát SAM idővonalak és friss jóváhagyások | statisztikai modell és dalrácsra illesztett piszkozat | INT-002 | `astra/video-phrase-model` | 3370c85 · daltervező, stúdióbekötés szükséges | Claude |
| Videós felismerés | Astra | INTEGRATION_REQUIRED | SAM vagy MediaPipe | [Felismerés v2](choreo/recognition.md) | #143 | `astra/video-recognition` | kapcsoló alapból KI | Claude |
| ASTRA-002 · hibás forrás | Astra | READY_FOR_REVIEW | SAM idővonal | részleges tanulás kizárása | #143 | `astra/timeline-source-isolation` | 21/21 offline + változó tempó | Claude |
| ASTRA-006 | Astra | TODO | OpenAI dokumentáció: GitHub-webhookkal indítható ChatGPT Work feladatok | próba: egy PR / issue esemény elindít egy Astra-feladatot, és az eredmény PR-kommentként vagy commitként visszajön; leírás: `docs/choreo/automation.md` | – | – | csak sikeres, dokumentált próba után „működő” | Zori |

### Claude integrációs feladatai

| TASK_ID | OWNER | STATUS | INPUT_FILES | EXPECTED_OUTPUT | DEPENDENCIES | BRANCH | RESULT | REVIEW_REQUIRED |
|---|---|---|---|---|---|---|---|---|
| INT-001 | Claude | DONE | – | `tools/choreo/`, `tests/choreo/`, `data/choreo/`, `docs/choreo/` szerkezet, CI-workflow, `.gitignore` (videók kizárva), mérési adat az Astrának | – | `docs/astra-lead` | PR | Zori |
| INT-002 | Claude | READY_FOR_REVIEW | ASTRA-001 spec | Firebase-szabályok + tanító (`learn_worker.py`): az idővonal mentése | ASTRA-001 | `feat/timeline-store` | `tools/timeline_store.py`, `privateChoreo/v1` szabályok + 15 emulátorteszt, 6 offline teszt | Astra (spec-egyezés), Zori |
| INT-003 | Claude | TODO | ASTRA-003 eredmény | tiltás-javaslatok bemutatása Zorinak, jóváhagyás után `moveban` | ASTRA-003 | – | – | Zori |
| INT-004 | Claude | TODO | – | mentett terv visszatöltésének javítása (`moveById` nem oldja fel az egyszerűsített / szabad / frázis-azonosítókat) | Zori döntése | – | – | Zori |
| INT-005 | Claude | READY_FOR_REVIEW | `index.html` poseQ út, `PRO2RAW` | `docs/measurements/anatomy_ts_*.csv(.gz)`: idősoros anatómiai export a valódi játék-úton, JLIM BE/KI. Mezők: id, frame, beat, jlim, torsoPitch/Roll/Yaw, hipHeight, kneeL/R, elbowL/R, armTwistL/R (swing–twist), footHeightL/R, footSpeedL/R. Legalább 96 minta nyolcasonként, sűrűbben a lépések elején és végén | – | `chore/anatomy-ts` | 192 minta/nyolcas, 240 lépés × JLIM KI/BE, `docs/measurements/anatomy_ts_2026-12-18.*` | Astra |

## 6. Technikai alapok

- Repo: `zorits1/zk-dance-party` · Élő: https://cutrug.pages.dev/ (Cloudflare Pages, védett/obfuszkált build: `tools/build_protected.mjs`, `renameGlobals:false`)
- Backend: Firebase RTDB `zk-dance-party-default-rtdb` (europe-west1), Google Cloud projekt `zk-dance-party`
- Mozgáskinyerés: Hugging Face Space `Zorits1/cutrug-mocap` (SAM 3D Body, ZeroGPU), tartalék: MediaPipe
- Belépők: `?editor` (Koreográfia-stúdió), `?studio` (Tanuló stúdió), `?admin`, `?stats`, `?edprev` (szerkesztő 3D-előnézet – **pont-alapú út, nem a játéké**), `legacy.html` (régi TV-böngészők – a CI építi, helyben ne)
- `i18n-en.js` a `data/i18n/en.json`-ból: `node tools/i18n_build.mjs`
- Koreó-motor: `KOREO` = `a` (alap) / `b` / `c` / `d` (Motion Graph-súly); `VARI` (változatosság), `JLIM` (ízület-korlát) – mindkettő alapból KI. Részletek: `docs/koreo_d.md`, `docs/motion_graph_report.md`
- A játék a profi lépéseket **forgásadatból** animálja (`data/pro_rot.*`, `PRO2RAW`, `poseQ`) – mérésnél ezt az utat kell használni.
- Tanult lépés csak `movemeta/<id>.ok===true` esetén kerül játékba (Zori jóváhagyása).
- Visszaállítási pont: ág `restore/stabil-2026-12-13-2316` (`docs/visszaallitasi-pontok.md`).

### Tesztek (merge előtt)

```
python3 tests/browser/choreo_qa.py --check     # A motor tervhash-paritás (a baseline NEM változhat automatikusan)
python3 tests/test_motion_graph.py             # Motion Graph egységtesztek
python3 -m unittest discover -s tests/choreo   # Astra algoritmusai
node tests/scoring.test.cjs; node tests/style.test.cjs; node tests/charts.test.mjs
node tools/asset_gate.mjs                      # licenc-jegyzék
```

## 7. Nyitott hibák / ismert kockázatok

- A `lockPlan` mentett terv-visszatöltése a gyakorlatban szinte sosem sikerül → minden indításkor friss terv (INT-004).
- Anatómia (valódi játék-út, 237 profi lépés): könyök >15° hátra 66 lépésnél (JLIM BE: 10), előre dőlés >25° 30 lépésnél (nyitott → ASTRA-003/005), felkar-csavarás >140° 21-nél (JLIM BE: 6). Adat: `docs/measurements/anatomy_rot_2026-12-18.csv`.
- A tanítás elveszti a videó eredeti sorrendjét (`t` nem kerül a Firebase-be) → ASTRA-001/002, INT-002.
- Hugging Face hiba esetén a tanítás leáll (nincs MediaPipe-tartalék), a tracker-felirat SAM-nál is „MediaPipe”.
- Koreó D nem tükröz (szándékos); a Motion Graph hatását a végleges koreón is mérni kell (A vs D).

## 8. Elkészült módosítások (legutóbbiak a main-en)

| PR | Tartalom | Teszt |
|---|---|---|
| #116 | Motion Graph D1 (offline, csak adat) | `test_motion_graph.py`, A-motor alapmérés |
| #117 | Asset-kapu; `moves_aist.json` vissza a stabilra; heti AIST-bot kikapcsolva | CI zöld |
| #118 | Koreó D kapcsoló mögött | tervhash-paritás A-ra |
| #119 | Telefon: koppintás kamera mellett | `phone_scoring` |
| #120 | Koreó-motor gombok aktív állapota | TV–telefon teszt |
| #121 | Nyitóvideó folyamatos, beélesedés | asztali + TV-UA teszt |
| #122, #123 | Változatosság kapcsoló (alapból KI) | 70 dalos mérés |
| #124 | Nyugodt álló póz visszaszámláláskor | 3D fej-rázkódás 13,5 → 0,7 mm |
| #125 | Tanulás Manager laptopra + YouTube-lejátszási listák (másik Claude-munkamenet) | – |
| #126 | CLAUDE.md, AGENTS.md, docs/AI_HANDOVER.md | – |
| #127 | Duplikált azonosítók + Motion Graph v2 | koreók lépésre azonosak |
| #128 | Mentett terv ellenőrzése (tiltás, jóváhagyás) | tiltás-teszt, tervhash RENDBEN |
| #129 | Licenc-jegyzék: CLAUDE.md, AGENTS.md | asset-kapu |
| #130 | Ízület-korlát kapcsoló (alapból KI) | 237 lépés 3D-mérés: könyök >15° 66 → 10 |

## 9. Napló (fordított időrend)

### 2026-12-19 · Astra · Junior és Senior · `astra/junior-senior-balance`

3dff4b1, e74d089, bfb3048, a45d54c. A #155 e0bea8f állapotán, a #156 bekötése után. A Junior a sáv felső, a Senior az alsó negyedpontjához közeli mozdulatokat részesíti előnyben. Senioron 20 pont fölötti addigi átlagnál fokozatosan erősödik a könnyebb lépések előnye. A tényleges pontozás, a sávok célértékei, a plafonok és a CI-referencia változatlanok.

- Helyi Node-mérés a böngészős mérőfüggvénnyel, 12 terv/szint. Junior 23,5 → 24,7, Senior 20,4 → 17,8. Különbség 3,1 → 6,9. Gyerek jerkB 3,329, Junior uniq 0,580, Haladó rotB 1,537, Profi nehéz sor 48. A Junior jerkB 2,833 → 2,941, Senior uniq 0,565 → 0,535. Minden ellenőrzött mutató belefért. 24/24 külön eset, 45/45 kényszerített tartalékpróba, 390/390 terv, plafon felett 0 ütem.
- 78 azonos stílusú és tempójú párnál az átlagos különbség 3,10 → 7,01. A Junior 61 helyett 77 esetben nehezebb. Kivétel Metal 117 BPM (−0,91). Külön helyi próba 183 s, 93+8i BPM, extra- kezdetű azonosítók és eltolt energia mellett 3,13 → 6,94 pont, 65 → 76 megfelelő pár. Kivétel Trap 133 és Metal 117 BPM. Nincs dalonként garantált sorrend.
- Claude a saját ágán az átvétel után futtassa a `python tools/choreo/progression_patch.py | git apply --check`, majd a `python tools/choreo/progression_patch.py | git apply` parancsot. A frissítés a #156 pontos moduljára készült. Csak Junior és Senior kap df9js tervkulcsot. A teljes sorozatban a Haladó és Profi tervhash is eltért, izolált mérésben a mozgásmutatóik azonosak. Ellenőrizd a korábbi dalok hatását, a stúdiót és a TV-t. Futtasd a `python tests/browser/choreo_qa.py --check` mérést friss böngészővel. A referencia frissítése Zori döntése. Mixamo főrész KI. Nincs élesítés.

- 2026-12-19 16:10 – Claude · ASTRA-009 (#156) bekötve a `feat/difficulty` ágon (fc82780): `progression_patch.py | git apply --check` rendben, alkalmazva; `test_progression` + a teljes `tests/choreo` + szinkron- és idővonal-tesztek OK. Böngészős minőségkapu (CI, `choreo_qa.py --check`): **minden simasági és változatossági mutató a határon belül** – Gyerek jerkB 3,33 (≤ 7,09), Junior uniq 0,578 (≥ 0,412), Haladó rotB 1,40 (≤ 1,91), Profi leghosszabb nehéz sor 48; plafon felett 0 ütem, nem induló terv 0/60; a 12 nehéz eset 24/24 ok; a kikényszerített tartaléklánc 15/15 egyszerűsített, 15/15 alapmozdulatos, 15/15 nem indul. Szintátlagok: Gyerek 10,7 · Junior 23,5 · Senior 20,4 · Haladó 43,8 · Profi 61,1 (Junior–Senior 3,1 – nyitott, Astra). **A kapu csak az öt szint tervhash-e miatt piros** (szándékos változás) – a referencia frissítése (`--save`) Zori jóváhagyására vár, automatikusan nem írtam át. Stúdió és tartaléklánc változatlanul a helyén, Mixamo főrész KI.
- 2026-12-19 13:40 – Claude · ASTRA-008 (#154) bekötve, **teszteléshez alapból BE minden szinten** (Zori), „Korábbi” = KI. A `Difficulty` + `fitDifficulty` másolva az index.html-be (szinkronteszt). `buildPro0` → `DIFF_POOL` (WeakMap, a teach-készlet); `buildChoreo1` = `buildChoreo1b` + nehézség-illesztés; sikertelen esetben Zori sorrendje: 1. 3 másik tervváltozat (`alt` a magban) · 2. `diffFallback(ch,a,'simple')` – csak a plafon feletti nyolcasok egyszerűsített (simpleOf) változata · 3. `diffFallback(ch,a,'basic')` – ellenőrzött alapmozdulatok (MOVES2 r2Inst + a teach-készlet, plafon alatti, legkönnyebbek), azonos eredeti → azonos csere · 4. `ch.diffFail`: a `startGame` NEM indítja, másik szintet (előre ellenőrizve) vagy dalt ajánl, nem technikai szöveggel; a `lockPlan` nem menti. Az élő refréncsere a nehézség-módban KI (`ch.noLive`). Stúdió „✨ Automata koreó”: a szintplafon feletti nyolcast az ED.auto (a játék motorja) lépésére cseréli, a maradékot kiírja. CI: `choreo_qa.py` szintenkénti nehézségi eloszlás, átlag, koordináció, ismétlés, leghosszabb nehéz sor; a kapu bukik, ha sikeresnek jelölt tervben ütem van a plafon felett. Arányok változatlanok.
- **Nyitott minőségromlások (#155, Astra javítja, addig nem élesítünk):** Gyerek jerkB 7,1 → 10,2; Junior uniq 0,41 → 0,27; Haladó rotB 1,91 → 2,31; Junior–Senior átlag csak 2,7 pont. A CI határértékei és az alapértékek változatlanok (Zori).
- **Kihagyva / részleges (2026-12-19, Zori döntése szerint vár):** (1) a 75 main szerepű Mixamo-felvétel a főrészben (`KAT.mainMx=false`) – Astra P0; (2) az energyFit cserelistája a katalógus `replacement`-tel – Astra P0; (3) stúdió „✨ Automata koreó”: KÉSZ – `MovementSelector.candidates` kapu + súly szintenként és energiánként, Difficulty-plafon előszűrés, ugyanaz az átmenet (D3: mgMul, máskor katalógus-gráf), a tanult szorzók a kapun belül; kapun átmenő jelölt nélkül a játék motorjának lépése. Kid szinten a választó nem fut (a modul nem támogatja), csak a plafon; (4) sikertelen terv: KÉSZ (négylépcsős, lásd fent); (5) 15 sikertelen Astra-eset (House/Deep House) – Astra P0.
- 2026-12-19 13:20 – Claude · ASTRA-007 (#152) bekötve: a `MovementSelector` az index.html-be másolva (egyezést a `tests/test_movement_inline.py` őrzi – a JS-forrás változásakor át kell másolni). `katLoad()` egyszer tölti a profilokat és a katalógus-gráfot (TV: dataGate után, szerkesztő: induláskor). Aktív (`katOn`): „Új” tánc-motor, Haladó/Profi, nem DC, nem gyerek, nem saját koreó; a „Korábbi” kikapcsolja. A `buildPro0` főrészében (`teach`) a `pickFrom` előbb `katPick`-et hív: a gazda szűrői változatlanok (allowed = már szűrt készlet), banned = adminBanned + MOVEBAN nyers azonosítóval, approved = learnApproved && learnQ>2, előzmény a base kulcson; átmenet: D3-ban mgMul (v3), máskor a katalógus-gráf (nem szorozzuk össze). <3 jelöltnél a régi választó. A main szerepű Mixamo-felvételek katalógus-módban a főrészbe kerülhetnek. Tervkulcs: `k1<hash6>[g1]`. **Nincs bekötve** (külön döntés): az energyFit-csere (`replacement`) és a stúdió automata koreója. A `benchmark_movement.js` kivágásai miatt `typeof katOn` védelem került a kódba.
- 2026-12-19 – Astra, `astra/movement-catalog-v1`. Az alapból BE változat már a `63d5ad1` főágon van. Közös választó, öt forrás, offline profilok és energiacserék. 3 teszt zöld. Claude következő feladata a [bekötés és eszközpróba](choreo/movement_profiles.md).

- 2026-12-19 – Astra, `astra/variety-default-on`, `7414270`. Zori kérésére alapból BE. Claude alkalmazza a [diffet](choreo/variety_default.md), ellenőrizze a TV-t és a telefont. A közös katalógus és a stílusillesztés külön fejlesztés.

- 2026-12-18 20:50 – Claude · stúdió-terv (PDF, 9 oldal) beépítve: (1) **Átnézés**: `cmpOpen/cmpRender` – az idővonal előfordulásai időrendben, eredeti videó (YouTube vagy közvetlen link, a `mocap/p_<id>` forrásból; feltöltött fájlnál „összevetés hiányos”) + 3D figura közös virtuális órával (`run._vc`: szünet, 0,25/0,5/1×, képkocka, nyolcas-ismétlés), döntés előfordulásonként (`reviews/{rev}/{occ}` approved/rejected, jóváhagyáskor `movemeta.ok`, név, zenei egyes → `perm.firstOne`); csak sikeres mentés után lép tovább. A `tlPerm` az elutasítottat nem írja felül. (2) **Import**: duplikátum látható (az első sorra mutat), hibás sor ↻ külön, YouTube-linknél a videóazonosító a feladat kulcsa (újraküldés = ugyanaz a sor, nincs dupla súly), a már megtanult kimarad. (3) **Szerkesztő**: rács `l st i / t t t`, a dallista felugró (a dal címe / Esc), 1279 px alatt a jobb panel nyitható, szakasznév a cellán (Refrén a `chz`-ből, Kiállás/Halk/Heves a hangtérképből), 🎬 javaslat szaggatott előnézettel + Átvétel/Elvetés. (4) Laptop: 640 px magasság alatt kompakt fejléc, 120 px idővonal. Valódi laptopos ellenőrzés Zorinál.
- 2026-12-18 20:20 – Claude · #146 (felismerés V2) bekötve, **alapból BE** (Zori). Visszakapcsolás: Tanulás Manager → „Feldolgozás: … · vissza a régire” (`cfg/learn/v2 = false`, feladatonként olvasva) vagy `CUTRUG_RECOGNITION_V2=0`. Minden videós út (feltöltés, link, lejátszási lista) a `run_job → process → learn_tracks` úton megy, így mind V2. Privát mintatár: a tanító feladatonként (30 perces gyorsítótár) a `movemeta.ok` lépésekből építi (`moves/{id}/j3`, név = a movemeta név első tagja), ideiglenes fájlba, `CUTRUG_STEP_REFERENCES`. A 🎬 Videós javaslat kérése most a hangtérképet (`audio.e/p`) és a refrénhatárokat (`chorus`, a dal `chz`-je) is átadja (`phrase_job.audio/chorus`).
- Astra · astra/video-recognition · f9ad021, adc9203, 449f4c0, 310e853, b0e1e56. A tanítóban CUTRUG_RECOGNITION_V2=1 aktiválja az új utat. Claude a kapcsolót és opcionális privát CUTRUG_STEP_REFERENCES mintatárat adja át. A #143 stúdióhívása már megvan. 2ca8cab · szintetikus példák a CI részére, helyi futtatás és videós mérés nélkül. Emberi jóváhagyás szükséges.

- 2026-12-18 20:00 – Claude · #143 (frázismodell) bekötve. Tanulás Manager → kész videó → **🎞 Idővonal**: engedély (`privateChoreo/v1/{sid}/perm`: revision, rights, firstOne = a legkorábbi jóváhagyott lépés ütése) + `reviews/{rev}/{occ}` = approved a `movemeta.ok` lépésekre. Szerkesztő → **🎬 Videós javaslat** (csak admin): `privateChoreo/req/{id}` + jelző `mocap_idx/r_{id}` (bpm −5) → a felhős tanító (`tools/phrase_job.py`, a learn-video munkafolyamat is felébred rá) frissen olvassa az engedélyeket, `from_worker` → `privateChoreo/draft/{id}`; a stúdió 20 mp-enként nézi, előnézet után átveszi a szerkesztőbe (kézi nyolcast nem ír felül). Hangtérkép és refrén még nincs átadva (opcionális bemenetek). Valódi videós próba még kell.
- Astra · #143 · 3370c85 · [Daltervező](choreo/phrase_model.md). A from_worker hívásban Claude adja át a dal másodpercenkénti audio.e és audio.p értékeit, a chorus időpárokat és a szűrt moves tárat a 3D határpontozáshoz. A modell párokat és hármasokat tanul, külön kezeli a refrént, legfeljebb 12 folytatást tart meg. Az új változathoz Zori kérésére nem indult helyi teszt. Éles bekötés nincs.

- 2026-12-18 · Astra · astra/video-phrase-model · 9e1f8c1, 20b8e6d. [Videós modell és hívási példa](choreo/phrase_model.md). A from_worker az aktív revíziókból olvas, privát javaslatot készít. Claude feladata az adminisztrátori forrásengedély, hiteles zenei egyes, előfordulásonkénti jóváhagyás, szerveroldali hívás és stúdió-előnézet bekötése. Nincs automatikus mentés vagy visszatanítás. 5/5 rövid offline próba, valódi videós futás még nincs.

- 2026-12-18 19:30 – Claude: #140 (ASTRA-003) és #141 (ASTRA-005) beolvasztva. A v3 beépítve kapcsoló mögé: Koreó-motor **D3** (`KOREO='e'`) = az A motor + a v3 gráf, ugyanazokkal a sávos szorzókkal, mint a D; csak D3 választásakor töltődik le (721 kB, egyszeri Base64-dekódolás); tervkulcs `t8e_g3`; hibánál az A motor fut. Alap továbbra is A. Következő: Zori TV-s A/B próbája (D vs D3, JLIM KI/BE).
- 2026-12-18 19:00 – Claude · INT-002: a tanító (csak SAM-úton, sikeres lépésmentés után) privát idővonalat ment: `privateChoreo/v1/{src}/revisions/{rev}/payload` (egyszer írható), `activeRevision` ETag-es feltételes írással, `reviews/` a későbbi emberi döntéseknek. Csak admin olvas/ír; a játék nem tölti le. A moveId a fél ütésen belüli jelölthöz kerül, a reviewState marad `pending`, a rights `pending`. Hiba esetén a tanítás sikeres marad. `firstOne` egyelőre nincs (a zenei egyes nincs igazolva) → automatikus frázis nincs. Valódi videós próba még kell.
- 2026-12-18 18:30 – Claude · INT-005 kész: `docs/measurements/anatomy_ts_2026-12-18.csv.gz` (+ `.md` leírás, `_summary.json`), eszköz: `tools/measure/`. Az ASTRA-003 indulhat. A régi „dőlés” a medencéé volt, az új `torsoPitch` a teljes gerincé (+ = előre).
- 2026-12-18 17:20 – Claude: Astra véleményezte az ASTRA-003/004/005 tervet; javaslatai elfogadva. Sorrend: 1. ASTRA-004 · 2. INT-005 idősoros export · 3. INT-002 (1–3 párhuzamosan) · 4. ASTRA-003 · 5. javítási javaslatok · 6. ASTRA-005 · 7. integráció + TV-s A/B (Claude + Zori). Alapelv: a profi táncosok dinamikája, karaktere és stílusa megmarad; a túl szigorú korrekció robotikus mozgáshoz vezet.
- 2026-12-18 14:30 – Claude: Zori döntése szerint az Astra a koreográfiai rendszer elsődleges fejlesztője; feladatlista (ASTRA-001…006, INT-001…004) és integrációs szerződés; `tools/choreo/`, `tests/choreo/`, `data/choreo/`, `docs/choreo/` + CI; videók kizárása a repóból.
- 2026-12-18 – Claude: #127, #128, #129, #130 élesítve. Anatómiai mérés a valódi játék-úton (az első mérés a szerkesztő pont-alapú útját mérte).
- 2026-12-18 – Claude: együttműködési fájlok létrehozva; Astra audit ellenőrizve (minden pont helyes).

- 2026-12-18 – Astra · ASTRA-001 · astra/choreo-timeline · spec és tesztek: f6fc51e373. Idővonal v1 és 8 sikeres szintetikus teszt. Következő: Claude integrálhatósági ellenőrzés, majd ASTRA-002 és INT-002. Éles adatot és játékot nem érint.
- 2026-12-18 – ASTRA-002 · astra/timeline-build · 8f6cba4 + f49391a. 15/15 offline teszt a #133 példáival. A függő PR alapja astra/choreo-timeline. Claude feladata az INT-002 bekötése az alábbiak szerint. Nincs éles írás vagy automatikus jóváhagyás.

### INT-002 · A stúdió lejátszási listájának bekötése

- 2026-12-18 · ASTRA-002 · astra/timeline-source-isolation · a0140a4, 740d80c. A frázismodell számlálás előtt ellenőrzi a SAM mozgáslenyomatát, a snitt azonosítóját és a nyolcasok időrendjét. Hibás utolsó előfordulásnál sem kerül be fél videó. A sor státusza unavailable, az ismételt azonosító duplicate, az ép következő videó feldolgozható. 6/6 offline teszt. Claude ellenőrizze, hogy az előzetes adatbetöltésben (phrase_job.permissions és move_cache) is videónként kezelik a hibát, és az unavailable sor külön újrapróbálható. A kezelőfelület és az adatbázis nem változott.

- 2026-12-19 · #149 · READY_FOR_REVIEW · d07906d. A 21 offline teszt sikerült (8 szerződés, 7 idővonal, 6 frázismodell). Külön helyi próbában a változó ütemrácsú AABA négy nyolcasa 3600, 4400, 3800 és 4200 ms maradt. A második videó CDCD frázisa külön szerepelt, A→C átmenet nélkül. A köztes elérhetetlen és ismételt sor nem változtatta meg a súlyokat. Szintetikus adatokkal ellenőrizve. Claude a meglévő YouTube-importból a privát feldolgozón át ellenőrizze az egyedi újrapróbálást és az emberi jóváhagyást, külön MP4 nélkül.

A tools/choreo/timeline_build.py playlist(ids, process, completed) hívása a stúdióból érkező, sorrendben megtartott YouTube-videóazonosítókat várja. Egyedi videónként egyszer hívd a meglévő feldolgozót a process(sid) callbackben. Működő linknél külön MP4 nem kell. A privát SAM NPZ-t a törlése előtt add át a build(path, source_id=sid, created=..., beat_ms=..., tracker_version=..., dancer_id=..., first_one=..., pts_ms=...) függvénynek, majd a visszaadott dokumentumot add vissza a callbackből. A beat_ms az eredeti zenei határok listája egész ms-ban, záróhatárral. A first_one a hiteles zenei egyes indexe, bizonytalanságnál None. A pts_ms opcionális, N+1 képhatár, nélküle fps-becslés. Az eredeti követő és forrásverzió időpontja legyen rögzített. Ez az adapter SAM-70-et fogad, MediaPipe-ot ne jelölj SAM-nak.

Az items megőrzi a sorrendet. A duplicate az első pozícióra mutat, a timelines csak egyszer tartalmazza a videót. Az előfordulások kulcsa együtt a sourceId, sourceRevision, occurrenceId. Két videó között tilos átmenetet tanítani. A poseHash pontos mintaazonosságot jelez, a deltaRmsMicro az egymást követő 3D koordináták eltérésének négyzetes középértéke milliószoros skálán. Ezek nem mozdulatnevek. A teljes ütemrács őrzi a tempót. Csak azonos videón belüli join használható a jóváhagyási és jogosultsági szűrés után.

Tartós folytatáshoz minden sikeres videó után ments privát ellenőrzőpontot. A completed az adott feldolgozási verzió már kész dokumentumainak sourceId szerinti térképe, változott bemenetet érvényteleníts. A resumed újrahasználja a kész eredményt. Hozzáférési hibát a callback FileNotFoundError vagy PermissionError formában jelezzen (unavailable). Más hiba error, üres kiválasztás no_steps. Ezeket külön próbáld újra. Hosszú listánál a worker kapacitásához igazított adagok között is tartsd meg a sorrendet és az egyedi kulcsokat. A jelen teszt memóriában folytat, Firebase és valós YouTube-próba még szükséges.

- 2026-12-18 – ASTRA-004 · astra/pro-moves-ids · a93ca5e, c33bb3d, 75d41ed. 237/237 kiadott kulcs megmaradt, a #127 két b utótagja is. 6/6 offline próba az ID-képzésen, teljes nyers AIST++ újragenerálás nélkül. A régi számozás a következő keresési pozíciót kódolta (+1 sBM, +2 sFM). A rögzített tools/choreo/pro_ids_v1.json a valódi kezdőütést tárolja. Új ID: P/F + műfaj + X + SHA-256 első 16 hex karaktere a típus, teljes forrásnév és kezdőütés alapján. Ütközéskor a generálás kiírás előtt leáll.
- Claude ellenőrzése: a #135 után ellenőrizd a PR célágát, a generátor mellett a nyilvántartás elérhetőségét és a származtatott adatok fogyasztóit. Az új kulcsból ne olvass vissza ütésszámot. A kiadott adatokat, tiltásokat, mentéseket és gráfot ez a PR nem módosítja. Az INT-005 folytatható.

### ASTRA-003 · 2026-12-18 · astra/move-audit

8ed4e56 (elemző), b27ebfd (adat), c8680b7 (7/7 offline teszt), b31db22 ([riport](choreo/move_audit.md)). A 236 rot lépésnél a tartós −30° alatti könyökjel 20 → 0, a csavarási jel 15 → 4, a dőlési jel 4 → 6. Claude az INT-003 során ellenőrizze először FWA052520 és a három új PLO dőlésjelzés lejátszását JLIM KI/BE. A 4 IK és 126 méretlen lépés maradjon semleges. Nincs tiltásjelölt, nincs automatikus bekötés. ASTRA-005 külön indításra vár.

### ASTRA-005 · 2026-12-18 · astra/motion-graph-v3

f2dcd82 építő, b7549ae adat, b434a9a összevetés, 7ce2dfc tesztek, d295314 [jelentés](choreo/motion_graph_v3.md). 5/5 új és 7/7 audit teszt helyben. A #140-re épül. A várható csavarásugrás kb. 1%-kal kisebb, a régi kompatibilitási pont 48,162 → 47,879. Próbasúlyok, nincs igazolt TV-előny. Claude külön D-v3 kapcsolóval, új tervkulccsal, egyszeri Base64-dekódolással mérje a végleges dalokat, JLIM KI/BE, hidegindítás és FPS. Nincs automatikus bekapcsolás. A TV-s A/B-ről Zori dönt.
