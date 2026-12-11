# Alapállapot (P0-00) – 2026-12-11

Ez a referencia, amihez minden P0-változást mérünk. Ha egy kísérleti kapcsoló ki van kapcsolva, a játéknak bitre ezt kell adnia.

## Verziók

| Mi | Érték |
| --- | --- |
| Éles kód (GitHub Pages, `main`) | `59cdd3e` – #66 merge (TV-GPU-optimalizálás) |
| Biztonsági mentés | ág: `backup/stable-2026-12-11` → `59cdd3e` (tag a proxy miatt nem tolható; az ág ugyanazt őrzi) |
| Mozgás-referencia („jó mozgás”) | `c51fcea` (2026-12-08 reggel) – a #65 ezt állította vissza verbatim |
| Visszavont kísérlet | #64 (koreó-gráf, Viterbi-fázisillesztés, inerciális átmenet, ízületi korlát) – **nem állítjuk vissza** |
| Renderelési referencia | #66 (egy WebGL-kontextus, háttér a 3D jelenetben, kártya-/szöveg-/sziluett-cache, TV 1,6 MP plafon, `zk_perf4` létra) |

## Kulcsfájlok (sha256 első 16 jegye, `main` 59cdd3e)

| Fájl | sha256 | Bájt |
| --- | --- | --- |
| `index.html` | `77202f9944a357ed` | 1 269 009 |
| `legacy.html` | `3c8b630ceca5638d` | 1 501 404 |
| `i18n-en.js` | `b4ccd8d046de8fa0` | 131 885 |
| `data/pro_moves.json` | `7b32baf6cc9d8488` | 3 447 034 |
| `data/pro_rot.bin` | `cd4f0411f9529ff0` | 2 730 240 |
| `data/pro_rot.json` | `da0cf21a6183171b` | 10 321 |
| `data/pro_phrases.json` | `1074e2e14eb07557` | 1 168 359 |
| `data/pro_phrases.bin` | `d3551174fde79da1` | 921 600 |
| `data/mixamo_moves.json` | `a836b5ea79a0853e` | 1 876 229 |
| `data/moves_aist.json` | `1d437b784f90260b` | 2 610 873 |
| `data/move_tags.json` | `ca7454608ea00569` | 27 592 |
| `avatars/index.json` | `10df1ea541069c45` | 16 446 |
| `avatars/` (127 fájl együtt) | `22c410c7055705d2` | ~118 MB |
| `firebase-rules.json` | `a44d21820b10d041` | 36 862 |

## Koreográfia-alapvonal (`tests/choreo_qa_baseline.json`)

6 dalprofil × 2 mag, 150 s, minden szinten. Mozgásmutatók 4 szinten (kid, junior, halado, profi), tervhash mind a 6 szinten:

| Szint | Tervhash | Nyolcas-szegmens |
| --- | --- | --- |
| kid | `686052d2` | 312 |
| junior | `e07419a4` | 386 |
| halado | `24650bf7` | 386 |
| senior | `e4b3daf8` | 312 |
| profi | `a8862120` | 386 |
| torna | `e2c76571` | 720 |

Igazolva: a `main` (59cdd3e) és a P0-01 ág ugyanazokat a hash-eket adja (a kapcsolók kikapcsolva semmit nem változtatnak).
A CI (`choreo-qa.yml`) minden PR-nál pontos tervhash-egyezést és legfeljebb 10%-os mutatóromlást enged.

## Tesztek állapota (2026-12-11)

| Teszt | Eredmény | CI-ben |
| --- | --- | --- |
| `tests/scoring.test.cjs` | zöld | igen |
| `tests/style.test.cjs` | 36/36 | igen |
| `tests/charts.test.mjs` | zöld | igen |
| `tests/rules.test.mjs` (emulátor) | zöld a #66-on | igen |
| `tests/browser/choreo_qa.py --check` | RENDBEN, tervhash egyezik | igen |
| `phone_chal`, `cam_match`, `admin_hub`, `invite_login` | MINDEN RENDBEN (helyben, #66) | nem (P0-19) |
| `phone_scoring` | `drawImage` hiba a homokozóban `main`-en is (környezeti) | nem |
| `editor.py` | elavult: Google-belépés kell | nem |

## Ismert eltérések a P0-blueprinthez képest

- A blueprint `src/…` modulszerkezete még nem létezik; minden kód az `index.html`-ben van. A kivonatolás fokozatos, build-lépéssel együtt (hosting-váltáskor).
- A blueprint `planKeyV2`-je helyett ma `planKey()` + `t6` motorverzió + dalonként legfeljebb 4 terv él (`lockPlan`).
- A pontozás a telefonon fut (`scoreBeat`, `W8`, `scoreFree`, `stillGuard`), a TV csak ítéletet kap – ez megegyezik a blueprinttel.
- TV-referencia: Zori TV-je, Mali-G52; a `perf-report.yml` js/v3 kosarai #66 óta gyűlnek.
- Valódi webOS TV-teszt csak Zori TV-jén lehetséges (2019-es LG SM8200PLA, webOS 4.5 – legacy út).
