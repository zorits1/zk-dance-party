# INT-005 · Idősoros anatómiai mérés (2026-12-18)

Fájl: `docs/measurements/anatomy_ts_2026-12-18.csv.gz` (gzip, UTF-8 CSV, egy fejléc). A mérőszkript: `tools/measure/anatomy_ts.py`, az átalakító: `tools/measure/anatomy_ts_export.py`.

## Hogyan készült
- A valódi játék-út: `index.html?edprev`, `PRO2=PRO2RAW`, vagyis a forgásadatos `poseQ` animáció, talpzárral. Ugyanez fut a TV-n.
- 240 lépés (a `PRO2RAW` teljes listája: 237 profi + 3 `MX…`), lépésenként egy teljes nyolcas, 120 BPM-en, **192 minta / nyolcas** (24 minta ütésenként, a kért 96 kétszerese, egyenletesen, így az eleje és a vége is sűrű). Előtte 1 ütés ráfutás, ez nincs rögzítve.
- Minden lépés kétszer szerepel: `jlim=0` (KI) és `jlim=1` (BE).
- Avatar: a játék alap-VRM-je. Szoftveres renderelés (swiftshader), ez a mérést nem befolyásolja.

## Oszlopok
| Oszlop | Jelentés |
|---|---|
| id | lépés-azonosító (`data/pro_moves.json`) |
| path | `rot` = forgásadatos út (poseQ), `ik` = pont/IK út |
| frame | 0–192, beat = frame·8/192 (0–8, a nyolcason belül) |
| jlim | 0 / 1 |
| torsoPitch | gerinc (csípő→nyak) dőlése a függőlegeshez a test előre-síkjában, fok. **+ = előre.** (Az előjelet a térdhajlítás iránya igazolja.) |
| torsoRoll | ugyanez oldalra, fok (+ = a test jobb oldala felé) |
| torsoYaw | mellkas elfordulása a csípőhöz képest, fok |
| hipHeight | csípőmagasság a talaj fölött / lábhossz (≈1 egyenes állásban) |
| kneeL/R | térdhajlítás, fok (0 = nyújtott) |
| elbowL/R | könyökszög, fok: + normál hajlítás, **− hátratörés** |
| armTwistL/R | felkar-csavarás a mellkashoz képest, swing–twist felbontással a csont saját tengelyén, (−180, 180] fok |
| armTwistUL/UR | ugyanez időben „kibontva” (nincs ±180°-os ugrás) – a tartós csavaráshoz ezt használd |
| footHeightL/R | talp magassága a nyugalmi szint fölött / lábhossz |
| footSpeedL/R | talp vízszintes sebessége, lábhossz / mp |

## Eltérés a korábbi CSV-től
- A könyökértékek egyeznek a `anatomy_rot_2026-12-18.csv`-vel (±1°).
- A régi „dőlés” a **medence** dőlése volt; az új `torsoPitch` a **teljes gerincé** (medence + mellkas). Ezért nagyobb, és nem 1:1 összevethető. A roskadáshoz ez a megfelelőbb.
- A korábbi CSV-ből hiányzó „csavarás JLIM BE” most megvan: a `jlim=1` sorok `armTwist*` oszlopai.

## Ismert korlát
- A gráf 129 Mixamo-lépése (`MX…`) nem a forgásadatos úton animál; ezek nincsenek benne (külön mérés, ha kell).
- A talpsebességben a fókusz (középre húzás) is benne van; rövid csúcsok előfordulhatnak.
- Könyök-előjel: ha a könyök közel teljesen össze van hajtva (|szög| > 150°), vagy nem a csuklótengelye körül hajlik (oldalra), az előjel bizonytalan; 1–2 képkockás előjelváltás lehet. JLIM BE mellett ilyen –30° alatti tüske 3 lépésnél van: FMH042248 (181. kép), PLO10131 (152.), PWA06262 (115.). Tartós hibának csak a több egymást követő képkockán át tartó érték számít.

## Gyors számok (lépésenként a nyolcas maximuma/minimuma; részletek: `anatomy_ts_2026-12-18_summary.json`)
| Mérés | JLIM KI | JLIM BE |
|---|---|---|
| gerinc előre >25° (bármikor) | 110 | – |
| gerinc előre >25° több mint 2 ütésen át | 28 | – |
| gerinc előre >40° | 10 | – |
| gerinc előre >55° | 0 | – |
| könyök hátra >15° | 76 | 22 |
| könyök hátra >30° | 31 | 3 (egykockás tüskék, lásd fent) |
| felkar-csavarás >140° | 23 | 6 |
| csípő <0,8 lábhossz | 1 | – |
