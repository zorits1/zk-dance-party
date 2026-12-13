# Visszaállítási pontok

## Stabil – 2026-12-13 23:16 (Zori: „hibátlan, minden rendben")

- **Ág:** `restore/stabil-2026-12-13-2316`
- **Commit:** `5c0f759cf9ac4b46af42113be84e52e31bad94f4` (a főág ekkori állapota, kódzavarással)
- **Élő:** https://cutrug.pages.dev/ – TV-n és telefonon is hibátlan

### Mi van benne
Alap: a péntek déli (dec 11., 09:24, #66) állapot, erre ráépítve, a TV-n és telefonon tesztelve:
- #67 alapállapot, #68 adatbázis-jogosultságok
- #70 jogi kapcsolók + #74 (alapból BE)
- #75 GHOLD-sor HELYESEN (a `frameBody`-ban a `resize()` és `cx.clearRect()` lefut – az eredeti #75 megjegyzés elnyelte őket, ez okozta a fekete színpadot)
- #80 tanítás videóból (feltöltés/link, kötelező jogosultság), YouTube-link is mehet (yt-dlp a felhőben, Zori döntése)
- #81 tanult lépések csak jóváhagyással (a KB-hivatkozás kivéve)
- #84 Firebase-forgalom ~60-szor kisebb
- #91, #93, #95, #97 iPhone-javítások, belépés/kijelentkezés, profil (menü, Bezár, Kész gomb), alsó hely
- #85–#90, #96 CI/Cloudflare (a `.github` és `tools` mappa a legfrissebb)
- Kódzavarás (védett kiadás) BE a Cloudflare-en

### Szándékosan NINCS benne
- #64 utáni koreó-nyújtások: #77–#79 (koreó B / új motor – Zori: rosszabb tánc, TV-lassulás, visszavonva)
- #69 licenc-/asset-kapu tartalom, #71 (YouTube-tanítás UI eltávolítása), #82 (SAM 3D Body a játékban), #92 (Kész hibatűrő + hibanapló), #94 (adaptív kamera-felismerés)

### Visszaállítás
Szólj Claude-nak: „állítsd vissza a restore/stabil-2026-12-13-2316 pontra". Ő egy új commitban a főág alkalmazáskódját erre az ág tartalmára állítja (a `.github`/`tools` fájlokat a mostaniakból hagyja), és a Cloudflare újratelepít (kb. 2 perc). A korábbi mentések: `backup/main-2026-12-13`, `backup/main-dec10-restore`, `backup/main-dec11noon`.
