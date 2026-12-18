# Cut The Rug – AI átadás-átvételi napló (közös)

Ezt a fájlt **Claude és az Astra (GPT-6.3) is olvassa és frissíti**. A `CLAUDE.md` és az `AGENTS.md` erre a fájlra hivatkozik.
Minden munka elején olvasd el, minden munka végén frissítsd (aktív fejlesztés, lefoglalt fájlok, ág, commit, teszteredmény, következő lépés).

Utolsó frissítés: 2026-12-18 (délután) – Claude

---

## 1. Szerepek és felelősség (Zori jóváhagyásával, 2026-12-18)

| Ki | Felelősség |
|---|---|
| **Zori (Kohuth Zorán)** | Product Owner: prioritások, TV-s tesztelés, **minden élesítés végső jóváhagyása** |
| **Claude** | `index.html`, `firebase-rules.json`, `.github/workflows/*`, frontend és integráció, TV-teljesítmény, regressziós tesztek, élesítés (Zori jóváhagyása után) |
| **Astra** | új Python-elemzők a `tools/` mappában, videóelemzés, koreográfiai idővonal adatformátuma, AI-tanulórendszer, mozgásminőségi algoritmusok, független kódellenőrzés, kiegészítő tesztszkriptek |

**Közös fájlok** (módosítás előtt egyeztetni kell, itt a 4. pontban lefoglalni): `tools/learn_worker.py`, `tools/mocap_to_moves.py`, `tools/pro_moves.py`, `tools/build_motion_graph.py`, `data/*`, `tests/browser/choreo_qa.py`, `assets-manifest.json`, ez a fájl.

## 2. Kötelező szabályok

1. **Minden fejlesztés külön ágon**, PR-ral; közvetlen push a `main`-re tilos.
2. **A `main`-re kerülés = élesítés** (a Cloudflare Pages workflow azonnal kiteszi a cutrug.pages.dev-re). Ezért: zöld CI **és Zori kifejezett jóváhagyása** nélkül nincs merge. Kivétel: csak dokumentációt érintő PR, ha Zori kérte.
3. **Az A koreó-motor marad az alapértelmezett.** Minden mozgás-/koreóváltozás kapcsoló mögé kerül, és csak Zori TV-s A/B összevetése után lehet alap.
4. **`index.html` gazdája Claude.** Az Astra ehhez specifikációt vagy javaslatot ad (issue / PR-leírás / `docs/` fájl); a beépítést Claude végzi. Így nincs ütközés a 9500+ soros fájlban.
5. **Egymás munkáját nem írjuk felül.** Mielőtt fájlhoz nyúlsz, nézd meg a 4. pont „Lefoglalt fájlok” táblázatát; ha más foglalta, egyeztess (Zorin keresztül).
6. **Titkok**: a GitHub-secretek (FB_ADMIN_EMAIL, FB_ADMIN_PASSWORD, YT_API_KEY, FIREBASE_SERVICE_ACCOUNT, HF_TOKEN, CLOUDFLARE_API_TOKEN, CLOUDFLARE_ACCOUNT_ID) értékét soha nem írjuk ki, nem kérjük chatben.
7. **Régi ágakat egyelőre nem törlünk** (Zori döntése, 2026-12-18).
8. Fizetős AI API-hívás **játék közben nincs**; a TV (Mali-G52, 26–35 FPS) teljesítménye elsődleges.
9. Commit/PR végén: `Co-Authored-By:` sor a szerzővel.

## 3. Technikai alapok

- Repo: `zorits1/zk-dance-party` · Élő: https://cutrug.pages.dev/ (Cloudflare Pages, védett/obfuszkált build: `tools/build_protected.mjs`, `renameGlobals:false`)
- Backend: Firebase RTDB `zk-dance-party-default-rtdb` (europe-west1), Google Cloud projekt `zk-dance-party`
- Mozgáskinyerés: Hugging Face Space `Zorits1/cutrug-mocap` (SAM 3D Body, ZeroGPU), tartalék: MediaPipe
- Belépők: `?editor` (Koreográfia-stúdió), `?studio` (Tanuló stúdió), `?admin`, `?stats`, `?edprev` (szerkesztő 3D-előnézet), `legacy.html` (régi TV-böngészők – **a CI építi, helyben ne!**)
- `i18n-en.js` a `data/i18n/en.json`-ból: `node tools/i18n_build.mjs`
- Koreó-motor: `KOREO` = `a` (alap) / `b` / `c` / `d` (Motion Graph-súly); `VARI` (változatosság, alapból KI). Részletek: `docs/koreo_d.md`, `docs/motion_graph_report.md`
- Tanult lépés csak `movemeta/<id>.ok===true` esetén kerül játékba (Zori jóváhagyása, #81).
- Visszaállítási pont: ág `restore/stabil-2026-12-13-2316` (lásd `docs/visszaallitasi-pontok.md`).

### Tesztek (merge előtt)

```
python3 tests/browser/choreo_qa.py --check     # A motor tervhash-paritás (a baseline NEM változhat automatikusan)
python3 tests/test_motion_graph.py             # Motion Graph egységtesztek
node tests/scoring.test.cjs; node tests/style.test.cjs; node tests/charts.test.mjs
node tools/asset_gate.mjs                      # licenc-jegyzék (új data/ fájl → assets-manifest.json)
```
CI: „Szabály- és pontozási tesztek”, „Koreográfia-minőségkapu” – mindkettő zöld kell.

## 4. Aktív fejlesztések és lefoglalt fájlok

| Feladat | Felelős | Ág | Lefoglalt fájlok | Állapot |
|---|---|---|---|---|
| Ízület-korlát (JLIM) kapcsoló mögött, alapból KI | Claude | `feat/joint-limits` | `index.html` | PR – Zori TV-s A/B-re vár |
| Mentett tervek visszatöltése szinte sosem működik (egyszerűsített / szabad / frázis-azonosítók nem oldódnak fel) | Claude | – | `index.html` | felmérve, javítás Zori döntésére vár |
| **Videós koreográfiai idővonal adatformátuma** | **Astra** | `astra/choreo-timeline` (javasolt) | új: `docs/choreo_timeline_spec.md`, új `tools/` fájlok | **első feladat** |

## 5. Az Astra első feladata – videós koreográfiai idővonal (2026-12-18)

Cél: a tanítás ne veszítse el a videó eredeti szerkezetét. Ma a `tools/mocap_to_moves.py` legfeljebb 12 (koreográfia módban 8) klipet tart meg, hasonlóság szerint szűr, és a kezdőidő (`t`) **nem kerül** a Firebase `moves/<id>` csomagba (`tools/learn_worker.py` ~575. sor) – így elvész a sorrend, az ismétlődés és a ritmikai szerkezet.

A tervnek meg kell őriznie:
- az **eredeti mozdulatsorrendet**, az **ismétléseket** (egy mozdulat több előfordulása), az **időzítést** (ms és ütem), a **frázisokat** (8/16/32 ütem) és az **átmeneteket**;
- a szűrés és loopfix **előtti** időadatokat; a jelölteket és a kiválasztott, nem átfedő előfordulásokat külön;
- a vágásokat / kihagyott részeket **megszakításként** (szomszédos rekordokból ne következzen folytonos tánc);
- a mozgáskövető helyes megjelölését (SAM / MediaPipe – ma SAM esetén is „MediaPipe” felirat kerül az `extract` hívásba).

Javasolt mezők (Astra audit): `sourceId, sourceRevision, occurrenceId, startMs, endMs, beatStart, beatCount, cutId, tracker, moveId, reviewState`.

Kimenet: `docs/choreo_timeline_spec.md` (formátum, Firebase-útvonal javaslat – privát, verziózott –, migráció), szükség esetén `tools/` prototípus és teszt. Az `index.html`-be és a Firebase-szabályokba a beépítést Claude végzi, a spec alapján.

## 6. Nyitott hibák / ismert kockázatok (Astra audit, Claude által ellenőrizve 2026-12-18)

- ~~P0 mentett terv tiltás/jóváhagyás~~ – javítva (#128). Mellékfelfedezés: a `lockPlan` visszatöltése a gyakorlatban szinte sosem sikerül, mert a `moveById` nem oldja fel az egyszerűsített (`…_aNNg`), a szabad (`F…p`) és a frázis (`X…_n`) azonosítókat → minden indításkor friss terv készül (a tiltások ezért eddig is érvényesültek). Javítása régi tervek visszatérését okozhatja – külön döntés.
- ~~P0 duplikált azonosítók~~ – javítva (#127): `PMH05224b`, `PWA08256b`; az első példány eddig a második forgásadatával animált. Gráf v2, D-tervkulcs `t8d_g2`. A `tools/pro_moves.py` azonosító-képzése (a zene-sorszám kimarad) okozta – **Astra/`tools`: a generátorban egyedivé kell tenni**, különben újragenerálásnál visszajön.
- Anatómia (valódi játék-út, 237 profi lépés, 3D figura): könyök >15° hátra 66 lépésnél (>30°: 16, legrosszabb 90°), előre dőlés >25° 30 lépésnél, felkar-csavarás >140° 21-nél. JLIM BE: könyök >15° → 10, >30° → 0, csavarás >140° → 6. A dőlés még nyitott.
- **P1** Koreó D nem tükröz (szándékos); a tükrözött folytatás külön kísérlet.
- **P1** A Motion Graph hatását a **végleges** koreón (energyFit, tanult beillesztés után, hangtérképpel) is mérni kell; A vs D objektív összevetés.
- **P1** Hugging Face hiba esetén a tanítás leáll, nincs MediaPipe-tartalék; tracker-felirat hibás.
- Kb. 70 régi ág – egyelőre maradnak.

## 7. Elkészült módosítások (legutóbbiak a main-en)

| PR | Tartalom | Teszt |
|---|---|---|
| #116 | Motion Graph D1 (offline, csak adat) | `test_motion_graph.py` 7/7, A-motor alapmérés |
| #117 | Asset-kapu javítás; `moves_aist.json` vissza a stabilra; heti AIST-bot kikapcsolva | CI zöld |
| #118 | Koreó D kapcsoló mögött | tervhash-paritás A-ra, tartalék-ágak böngészőben |
| #119 | Telefon: koppintás kamera mellett (#94 vissza) | `phone_scoring` OK |
| #120 | Koreó-motor gombok aktív állapota | TV–telefon teszt |
| #121 | Nyitóvideó folyamatos, beélesedés | asztali + TV-UA teszt |
| #122, #123 | Változatosság kapcsoló (alapból KI), minőségi tényezők teljes erővel, tervkulcs `v2` | 70 dalos változatosság-mérés, A-paritás |
| #124 | Nyugodt álló póz visszaszámláláskor | 3D fej-rázkódás 13,5 → 0,7 mm |
| #125 | Tanulás Manager laptopra + YouTube-lejátszási listák (másik Claude-munkamenet) | – |
| #126 | CLAUDE.md, AGENTS.md, docs/AI_HANDOVER.md | – |
| #127 | Duplikált azonosítók + Motion Graph v2 | koreók lépésre azonosak, tervhash szándékosan újramentve |
| #128 | Mentett terv ellenőrzése (tiltás, jóváhagyás) | tiltás-teszt böngészőben, tervhash RENDBEN |
| #129 | Licenc-jegyzék: CLAUDE.md, AGENTS.md (CI-javítás) | asset-kapu RENDBEN |

## 8. Következő feladatok (Zori sorrendje, 2026-12-18)

1. Duplikált ID-k + gráf (Claude)
2. Mentett tervek ellenőrzése (Claude)
3. Anatómiai mérés → tiltólista-javaslat / ízület-korlát kapcsoló mögött (Claude)
4. Videós koreográfiai idővonal – spec (Astra), beépítés (Claude)
5. A vs D összevetés végleges koreókon (Claude, Astra független ellenőrzéssel)
6. Tükrözés-kísérlet a D motorban

## 9. Napló (fordított időrend)

- 2026-12-18 – Claude: #127, #128, #129 élesítve (Zori: „belátásod szerint”). Ízület-korlát PR kapcsoló mögött. Anatómiai mérés a valódi játék-úton (az első mérés a szerkesztő pont-alapú útját mérte – tanulság: profi lépésnél `PRO2RAW` + forgásadat a játék útja).
- 2026-12-18 – Claude: együttműködési fájlok létrehozva; Astra audit ellenőrizve (minden pont helyes); munkamegosztás Zori által jóváhagyva.
