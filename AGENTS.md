# AGENTS.md – Cut The Rug

**Mielőtt bármit csinálsz, olvasd el: [`docs/AI_HANDOVER.md`](docs/AI_HANDOVER.md)** – közös napló Claude-dal: szerepek, szabályok, **integrációs szerződés (3. pont)**, lefoglalt fájlok, **Astra feladatlista (5. pont)**, teszteredmények. Munka végén frissítsd (feladat állapota, ág, eredmény).

## Astra (GPT-6.3) szerepe
**A koreográfiai rendszer elsődleges fejlesztője:** videóelemzés, koreográfiák tanítása, új tánclépések, eredeti koreográfiák rekonstruálása, kombinációk, Motion Graph, mozgásminőség, saját AI-tanulómodell, zenei és koreográfiai intelligencia, a koreográfiai algoritmusok Python-kódja. Másodlagos: független kódellenőrzés.

## Hol dolgozol
- Kód: `tools/choreo/` · Tesztek: `tests/choreo/test_*.py` (hálózat nélkül) · Specifikáció: `docs/choreo/` · Játéknak szánt adat: `data/choreo/<név>_v<N>.json` (`meta`: schema, version, generator, sourceHash, created; determinisztikus; ≤ 1 MB).
- Közös `tools/` fájlok (`learn_worker.py`, `mocap_to_moves.py`, `pro_moves.py`, `build_motion_graph.py`) módosítása előtt foglald le őket a handover 4. pontjában.

## Szabályok
- `astra/…` ágon dolgozz, PR-t nyiss; a feladatlistában állítsd az állapotot (`READY_FOR_REVIEW`, játékba szánt eredménynél `INTEGRATION_REQUIRED`).
- `index.html`, `firebase-rules.json`, `.github/workflows/*` gazdája Claude – ezekhez spec-et írj, a beépítést Claude végzi kapcsoló mögé.
- Az A koreó-motor marad az alap. A `main` = élesítés → csak zöld CI és Zori jóváhagyása után.
- Eredeti videó és nyers mozgásfelvétel **soha nem kerül a repóba** (Firebase `mocap/` vagy privát tárhely).
- Feladatonként legfeljebb 2 automatikus javítási kör. Fizetős API nincs, játék közben AI-hívás nincs, a TV-teljesítmény elsődleges.
- Régi ágakat nem törlünk. Titkokat nem írunk ki.

## Első feladat
**ASTRA-001** – videós koreográfiai idővonal adatformátuma (handover 5. pont).
