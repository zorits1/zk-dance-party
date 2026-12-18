# CLAUDE.md – Cut The Rug

**Mielőtt bármit csinálsz, olvasd el: [`docs/AI_HANDOVER.md`](docs/AI_HANDOVER.md)** – közös napló Claude és az Astra (GPT-6.3) számára: munkamegosztás, aktív fejlesztések, lefoglalt fájlok, ágak, teszteredmények, következő feladatok. Munka végén frissítsd.

## Claude felelőssége
`index.html`, `firebase-rules.json`, `.github/workflows/*`, frontend és integráció, TV-teljesítmény, regressziós tesztek, élesítés.

## Legfontosabb szabályok (részletek a handover 2. pontjában)
- Külön ág + PR; a `main`-re kerülés = élesítés → zöld CI **és Zori jóváhagyása** kell.
- Az A koreó-motor marad az alap; mozgásváltozás csak kapcsoló mögé, Zori TV-s A/B jóváhagyásával.
- Közös fájlok (`tools/learn_worker.py`, `tools/mocap_to_moves.py`, `data/*`, …) módosítása előtt egyeztetés; az Astra `tools/` munkáját nem írjuk felül.
- Régi ágakat nem törlünk. Titkokat nem írunk ki. `legacy.html`-t helyben nem építünk.
- Kommunikáció Zorival magyarul, röviden, a megoldással kezdve.
