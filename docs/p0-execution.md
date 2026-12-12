# P0 végrehajtási terv

Forrás: „Cut The Rug – P0 fejlesztési specifikáció” (v1.0, 2026-12-11) és az átfogó specifikáció (35 oldal).
A repó az igazságforrás: ahol a blueprint és a kód eltér, itt rögzítjük. Jelölés: **[tény]** = a repóban ellenőrizve, **[hipotézis]** = javasolt küszöb/súly, mérni kell.

## Szabályok minden PR-ra

- Egy PR = egy ellenőrizhető cél. Animáció, pontozás és grafikai minőségszint nem változik ugyanabban a PR-ban.
- Új viselkedés kapcsoló mögött (`FLAG_DEFS`, alapból ki). Kikapcsolva a tervhash bitre egyezik az alapvonallal (`choreo_qa.py --check`).
- Mozgás alapértelmezése csak Zori TV-s A/B jóváhagyása után változhat. A rosszabb látvány NO-GO, akkor is, ha a gépi mérőszám jobb.
- Új könyvtár csak megengedő licenccel és rögzített verzióval. Fizetős szolgáltatás vagy API nincs engedély nélkül.
- Biztonsági javítás visszavonása nem nyithat újra ismert rést.
- Biztonsági mentés: `backup/stable-2026-12-11` ág (59cdd3e). Teljes visszaállítás: a `main` erre visszaállítása egy revert-PR-ral.

## PR-jelentés formája

```
PR: ID / összefoglaló / commit / fájlok
Állapot: PASS | FAIL | BLOCKED | NEEDS_TV_REVIEW
Tesztek: futtatva + eredmény + link
Alapvonal vs. jelölt: mérőszámok + korlátok
Licenc/költség/biztonság hatás: …
Visszaállítás: pontos kapcsoló vagy revert
Zori teendője: nincs | konkrét döntés vagy próba
```

## Backlog és függőségek

| PR | Téma | Függ | Állapot | Zori kell? |
| --- | --- | --- | --- | --- |
| 01 | Alapállapot: `docs/baseline.md`, kapcsoló-regiszter, tervhash-paritás (6 szint) | – | ✅ #67 | nem |
| 02 | Adatbázis-jogosultságok: `mocap*`, `moves`, `movemeta` lezárása, emulátoros mátrix (relé: későbbi kör) | 01 | ✅ #68 | közzététel: amíg nincs szolgáltatásfiók, a szabályt be kell másolni |
| 03 | Licencszűrés: asset-jegyzék + CI-kapu (#69), jogi kapcsolók (#70), YouTube-alapú tanítás eltávolítása (03c) | 01 | ✅ #69, #70, 03c | jogi döntés a review-tételekről és a kapcsolókról |
| 04 | YouTube-lejátszó saját panelben | – | **elvetve** (Zori, 2026-12-12) | – |
| 05 | CMF: kanonikus csontváz, importer, oda-vissza tesztek | 01 | tervezve | nem |
| 06 | Kontaktus: FK, kontaktus-megbízhatóság, 3 avatar QA (offline) | 05 | tervezve | nem |
| 07 | Mozdulatgráf: offline építő, élek, minőségjelentés | 05, 06 | tervezve | nem |
| 08 | Tervező: beam search, rejtett párhuzamos futtatás, visszaesés a régi tervre | 07 | tervezve | TV-s A/B az alapértelmezés előtt |
| 09 | Nyelvtan: szakaszszerepek, hook, tervverzió a kihívásokhoz | 08 | tervezve | TV-s A/B |
| 10 | BeatMap: jogtiszta audio-pipeline, kézi szerkesztő-adapter | 03 | tervezve | jogtiszta tesztzenék |
| 11 | Óra: szinkronprotokoll, állapotgép, kalibrálás | 01 | tervezve | 3 dal × 2 telefon próba |
| 12 | Pontozási jellemzők: `features()`, láthatóság, replay-korpusz | 11 | tervezve | nem |
| 13 | Pontozás v2: többdimenziós képlet, szintkonfig, külön ranglista | 12 | tervezve | próba |
| 14 | Avatar-audit: háromszög/anyag/textúra/rig leltár | 01 | tervezve | nem |
| 15 | LOD: jóváhagyott GLB/VRM változatok | 14 | tervezve | TV-próba |
| 16 | Finomabb minőség-létra, telemetria | 14 | tervezve | TV-próba |
| 17 | Hitelesített ranglista (Cloudflare Worker) | 02, 13 | tervezve | Cloudflare-fiók + token |
| 18 | Költségmérés, kvóták, vészkapcsoló | 02 | tervezve | Blaze + riasztás |
| 19 | CI: böngészős tesztek, aláírt kiadási jegyzék, függőség-audit | 01 | tervezve | nem |
| 20 | Kiadás: staging, DNS, auth-domain, zárt pilot | 03, 04, 19 | tervezve | DNS, hosting, jogi adatok |
| 21 | Pilotjelentés: minőség, költség, adatvédelem | 20 | tervezve | jóváhagyás |

Prioritás (Zori, 2026-12-12): a koreó-motor (05–09) jön előbb. Zárt pilot minimuma: 01–03, 11, 20 (+ a már élő #66). A v2-es kísérletek nélkül is lehet GO, ha az alap stabil és jogszerű.

## Zori döntésére vár (addig az alapérték érvényes)

| Döntés | Alapérték addig |
| --- | --- |
| Nyilvános kiadás jogi státusza | zárt, csak engedélyezett assetes pilot |
| Jogi kapcsolók (előzene, Zenetérkép-lapfelvétel, mikrofon) | 2026-12-12 Zori döntése: mind BE; ő kapcsolja ki az Adminban, ha kell |
| Blaze / hitelesített ranglista | csak „casual”, ranked ki; nincs fizetős frissítés |
| Hosting / domain | staging-terv, nincs DNS-átállítás |
| Saját előadói felvételek | nincs idegen klip másolása; felvételi útmutató készül |
| Mozgás v2 / pontozás v2 | kapcsoló ki, a referencia motor marad |

## Eltérések a blueprinttől (tény)

- A blueprint `src/` modulszerkezete még nincs; a kivonatolás a hosting-váltással (Actionsből épített kiadás) együtt indul. Addig az új kód az `index.html`-ben, tiszta függvényként, kapcsoló mögött.
- A TV–telefon párosítás ma is titkos kulcsot használ (`?phone=KÓD&k=KULCS`); a kulcs hosszát és a relé-jogosultságot a PR 02 méri fel.
- A `relay` ág ma szobakóddal védett (4 vagy 21 karakter); UID-kötés csak a legacy/REST út ellenőrzése után.
