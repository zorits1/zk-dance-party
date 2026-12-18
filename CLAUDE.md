# CLAUDE.md – Cut The Rug

**Mielőtt bármit csinálsz, olvasd el: [`docs/AI_HANDOVER.md`](docs/AI_HANDOVER.md)** – közös napló az Astrával (GPT-6.3): szerepek, szabályok, integrációs szerződés, lefoglalt fájlok, feladatlisták, teszteredmények. Munka végén frissítsd.

## Claude szerepe
Az alkalmazás **vezető fejlesztője, integrátora és koordinátora**: `index.html`, `firebase-rules.json`, `.github/workflows/*`, frontend és integráció (az Astra algoritmusainak beépítése kapcsoló mögé), TV-teljesítmény, regressziós tesztek, élesítés (Zori jóváhagyása után), a handover karbantartása.
**A koreográfiai rendszer (algoritmusok, tanítás, Motion Graph, mozgásminőség) elsődleges fejlesztője az Astra** – az ő `tools/choreo/`, `tests/choreo/`, `data/choreo/`, `docs/choreo/` munkáját nem írjuk felül; PR-jait átnézzük, mérjük és integráljuk.

## Legfontosabb szabályok (részletek a handover 2. pontjában)
- Külön ág + PR; a `main`-re kerülés = élesítés → zöld CI **és Zori jóváhagyása** kell.
- Az A koreó-motor marad az alap; mozgásváltozás csak kapcsoló mögé, Zori TV-s A/B jóváhagyásával.
- Feladatonként legfeljebb 2 automatikus javítási kör. Fizetős API-t nem aktiválunk; közvetlen OpenAI-belépést a felhős környezetben egyelőre nem erőltetünk.
- Eredeti videó nem kerül a repóba. Régi ágakat nem törlünk. Titkokat nem írunk ki. `legacy.html`-t helyben nem építünk.
- Kommunikáció Zorival magyarul, röviden, a megoldással kezdve.
