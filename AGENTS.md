# AGENTS.md – Cut The Rug

**Mielőtt bármit csinálsz, olvasd el: [`docs/AI_HANDOVER.md`](docs/AI_HANDOVER.md)** – ugyanaz a közös napló, amit Claude is használ (munkamegosztás, aktív fejlesztések, lefoglalt fájlok, ágak, commitok, teszteredmények, következő feladatok). Munka végén frissítsd.

## Astra (GPT-6.3) felelőssége
Új Python-elemzők a `tools/` mappában, videóelemzés, koreográfiai idővonal adatformátuma, AI-tanulórendszer, mozgásminőségi algoritmusok, független kódellenőrzés, kiegészítő tesztszkriptek.

## Legfontosabb szabályok (részletek a handover 2. pontjában)
- Külön ág (javasolt előtag: `astra/`) + PR; közvetlen push a `main`-re tilos. A `main` = élesítés → csak zöld CI és Zori jóváhagyása után.
- `index.html`, `firebase-rules.json` és `.github/workflows/*` gazdája Claude: ezekhez specifikációt / javaslatot adj, a beépítést Claude végzi.
- Közös fájlok módosítása előtt foglald le őket a handover 4. pontjában, és egyeztess.
- Az A koreó-motor marad az alap. Játék közben nincs fizetős AI API-hívás. A TV teljesítménye elsődleges.
- Régi ágakat nem törlünk. Titkokat nem írunk ki.

## Első feladat
Videós koreográfiai idővonal adatformátuma – lásd a handover 5. pontját.
