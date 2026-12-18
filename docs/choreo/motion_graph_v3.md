# ASTRA-005 · Motion Graph v3 próba

**Döntési javaslat** · A v3 külön kapcsolós A/B jelölt. A jelenlegi D maradjon elérhető. A kis átlagos eltérés nem igazolja, hogy a TV-n láthatóan jobb a mozgás.

## Összehasonlítás

Az INT-005 poseQ útvonalán 236 mozdulatnak van összehasonlítható idősora. Mind az 55 460 irányított, tükrözés nélküli párra kiszámoltuk a [D szorzóival](../koreo_d.md) várható átlagot. Minden kezdőlépés azonos súlyt kap, soronként az összes többi jelölt azonos alapsúllyal indul. Az utolsó és első kép (191 → 0) körkörös szögtávolságát mérjük, a két kart átlagoljuk.

| Várható eltérés | v2 | v3 |
|---|---:|---:|
| Gerinc előredőlése, JLIM KI | 9,464° | 9,421° |
| Gerinc előredőlése, JLIM BE | 9,624° | 9,578° |
| Felkar csavarása, JLIM KI | 38,941° | 38,584° |
| Felkar csavarása, JLIM BE | 30,008° | 29,722° |
| Korábbi v2 szerinti kompatibilitás (nagyobb jobb) | 48,162 | 47,879 |

Az új szögek a pontozásban is szerepelnek. Ez belső összehasonlítás. A poseQ export különálló nyolcasokat tartalmaz, az összefűzött animáció rángását vagy a talpcsúszást nem méri. A régi összpontszám kissé csökkent.

### Változatosság

500 × 64 lépés, azonos 20261218 mag és véletlen számok, csak a D sávos szorzója, közvetlen önismétlés kizárva. A visszatérés az ötödik lépéstől az előző négyben szereplő azonosító aránya.

| Készlet | Egyedi / 64 v2 → v3 | Visszatérés v2 → v3 |
|---|---:|---:|
| 236 poseQ | 56,324 → 56,474 | 1,217% → 1,227% |
| Mind a 366 | 58,806 → 58,784 | 0,930% → 0,810% |

A kis eltérésekből nem következik biztos változatossági előny. A mintában a 236-os készleten bekapcsolt JLIM mellett a dőlésugrás 9,514° → 9,532° volt. Az egyenlő alapsúly, a zene, frázisok, láncok és játékbeli szűrés hiánya miatt ez nem kész dalokon végzett teszt.

## Pontozás és adat

A v2 testhelyzet, sebesség, lábkontaktus, súlypont, törzs, intenzitás és ritmus komponenseit az eredeti építő adja. A próbasúlyok rendre 20, 18, 18, 12, 12, 5 és 5 százalék, plusz 10 százalék felkar. A törzs fele a v2 forgás, fele a gerinc előre- és oldalirányú dőlése. A hiányzó kontaktus súlyát kihagyjuk és újranormalizálunk.

A 0–5 és 186–191. kép mediánjai között a legrövidebb szögkülönbséget vesszük. A dőlés és a kibontott armTwistUL/UR két komponensének átlagos eltérésére exp(−eltérés/skála) jár, 20° és 60° próbaszinttel. A JLIM két állapotának pontjai azonos súlyt kapnak. A tükrözés számított közelítés, karcsere és előjelváltás, az oldalirányú dőlés is előjelet vált. A játékban ne kapcsoljuk be emiatt a tükrözést.

A 4 IK és 126 méretlen lépés érintett párjain bitazonos v2 pont marad. Az ASTRA-003 minősítése nem szorzó, a path csak a mérési lefedettséget azonosítja. Az emberi jóváhagyás és a tiltások továbbra is elsőbbséget élveznek.

A data/choreo/motion_graph_v3.json önálló jelölt (720 715 bájt). Az ids és chain a v2 sorrendjét és folytatásait őrzi. A matrix szabványos Base64, dekódolva 535 824 bájt, sorfolytonos uint8. Index = 2 × lépéssorszám + tükrözés. A pont 0–100, a 255 ismeretlen, szorzója 1. A meta.sha256 a dekódolt mátrixé. A sourceHash a generátorban felsorolt hat forrásfájl bináris SHA-256 lenyomatainak összefűzéséből számolt SHA-256. A létrehozás napja a rögzített mérési verzió dátuma.

## Claude integrációs ellenőrzése

- Külön kikapcsolt D-v3 kapcsoló és verziózott tervkulcs. Csak kiválasztáskor töltsd le, ne töltsd mellé a teljes v2-t. Nincs v2-féle g lista. Ellenőrizd a fogyasztókat, a verziót, az ID-kat és a méretet. Egyszeri dekódolás, majd közvetlen táblázatolvasás. Hibánál A, hibás terv mentése nélkül.
- Azonos dalok, magok és végleges tervek mellett mérd a váltásokat JLIM KI/BE, külön a lábcsúszást, törzs- és karugrást, ismétlést, egyedi lépésszámot. A Mali-G52-n mérd a hidegindítást, a dekódolás idejét és az FPS-t. Lassulás vagy látható romlás esetén maradjon kikapcsolva. Zori dönt a TV-próbáról.

## Offline újrafuttatás a repó gyökeréből

```sh
python -m tools.choreo.motion_graph_v3
python -m tools.choreo.compare_v3
python -m unittest discover -s tests/choreo -p test_graph_v3.py
```
