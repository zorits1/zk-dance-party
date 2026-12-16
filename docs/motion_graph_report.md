# Motion Graph v1 – riport

Generálva: `tools/build_motion_graph.py` · mozdulat: **366** (változat: 732, tükrözéssel) · átmenet-kombináció (önkapcsolat nélkül): **534360** pontszámmal

## 1. Eloszlás (minden irányított, önkapcsolat nélküli pár, mind a 4 tükrözési kombináció)

- irányított mozdulatpár: **133590** → ×4 kombináció = **534360**; pontszámmal rendelkező: 534360, ismeretlen (kevés adat): 0
- kompatibilitás %: átlag 40.2 · medián 41 · p10 23 · p25 32 · p75 49 · p90 56 · p99 68

Sávok (a javasolt szorzókkal):

| sáv | szorzó | arány |
|---|---|---|
| 90–100 | 1.30× | 0.0% |
| 75–89 | 1.15× | 0.1% |
| 60–74 | 1.00× | 6.0% |
| 40–59 | 0.75× | 48.1% |
| 20–39 | 0.40× | 38.5% |
| 0–19 | 0.10× | 7.2% |

**Fontos megfigyelés:** a pontszámok a 20–70% tartományba esnek (a legjobb ~90%), ezért a 90–100 / 75–89 sávok szinte üresek; a rögzített %-sávos szorzók alig hatnának. A D2 szorzóit ezért **percentilis alapon** javaslom (az eloszláshoz igazítva):

| a pár helye az eloszlásban | pontszám-határ | szorzó |
|---|---|---|
| felső 10% | ≥ 56 | 1.30× |
| felső 10–25% | ≥ 49 | 1.15× |
| közép (25–60%) | ≥ 38 | 1.00× |
| alsó 40–20% | ≥ 30 | 0.75× |
| alsó 20–5% | ≥ 16 | 0.40× |
| alsó 5% | ≥ 0 | 0.10× |

Tükrözési ellenőrzés: az „eredeti→eredeti” és „tükrözött→tükrözött” pontszám átlagos eltérése 0.000 pont (elvben 0; a lebegőpontos kerekítés miatt lehet ≤1).
Átlag: eredeti→eredeti 40.20%, eredeti→tükrözött 40.19%; a kettő közül a jobbik 42.48% → a tükrözés választása átlagosan **+2.3 pontot** ad páronként, és a párok 45%-ában a tükrözött folytatás a jobb.

Saját hurok-záródás (egy mozdulat vége → saját eleje; referencia „jó” átmenetre): átlag 74.4% · p10 36% · min 4%

## 2. Jellemzők átlaga (csak ahol megbízható)

| jellemző | súly | átlag | hiányzik |
|---|---|---|---|
| pose | 0.25 | 0.34 | 0.0% |
| jvel | 0.20 | 0.37 | 0.0% |
| foot | 0.20 | 0.54 | 21.2% |
| com | 0.15 | 0.38 | 0.0% |
| torso | 0.10 | 0.39 | 0.0% |
| intensity | 0.05 | 0.44 | 0.0% |
| rhythm | 0.05 | 0.56 | 0.0% |

## 3. A 20 legjobb átmenet

| % | A (vége) → B (eleje) |
|---|---|
| 93 | MX343eaf00 · Bolondos tánc → MX343eaf00v2 · Bolondos tánc |
| 93 | MX343eaf00v2 · Bolondos tánc → MX343eaf00 · Bolondos tánc |
| 91 | PJS05023 · Jazz lép-zár · kar oldalra → PJS05024 · Jazz lép-zár · kar oldalra |
| 89 | PJS01034 · Jazz rugózás · kar fel → PJS01025 · Jazz rugózás · kar fel |
| 88 | PJS01025 · Jazz rugózás · kar fel → PJS01034 · Jazz rugózás · kar fel |
| 86 | PKR02298 · Krump rugózás · kar oldalra → PPO04127 (tükr.) · Popping rugózás · kar oldalra |
| 86 | PJS05024 · Jazz lép-zár · kar oldalra → PJS05023 · Jazz lép-zár · kar oldalra |
| 86 | PJS07038 · Jazz térdemelés · ütés előre → PJS07037 · Jazz térdemelés · ütés előre |
| 86 | MX766a4702 · Hokey Pokey 3 → MX852afa00 · Hokey Pokey 1 |
| 85 | PPO01106 · Popping oldallépés · ütés előre → PPO01112 · Popping oldallépés · ütés előre |
| 85 | PPO04101 · Popping rugózás · vállmozgás → PPO05105 · Popping rugózás · vállmozgás |
| 85 | PPO05105 · Popping rugózás · vállmozgás → PPO04101 · Popping rugózás · vállmozgás |
| 85 | MX7cd5ea00 · Hip-hop keresztlépés · kar oldalra → MX7cd5ea02 · Hip-hop keresztlépés · kar oldalra |
| 85 | MX8ab96000 · B-boy mozdulat → MX8ab96000v2 · B-boy mozdulat |
| 85 | MX8ab96000v2 · B-boy mozdulat → MX8ab96000 · B-boy mozdulat |
| 85 | MX1d8ed703v2 · Szabad tánc 4 → MX4e100904v2 · Szabad tánc 5 |
| 84 | PJS03012 · Jazz rugózás · ütés előre → PJS03021 · Jazz rugózás · ütés előre |
| 83 | PPO04127 · Popping rugózás · kar oldalra → PKR02298 · Krump rugózás · kar oldalra |
| 83 | PJS02021 · Jazz oldallépés · kar oldalra → PJS01034 · Jazz rugózás · kar fel |
| 83 | PJS02021 · Jazz oldallépés · kar oldalra → PJS01025 · Jazz rugózás · kar fel |

### A 20 legjobb átmenet KÜLÖNBÖZŐ nevű mozdulatok között (a „ugyanaz a mozdulat másik változata” párok nélkül)

| % | A (vége) → B (eleje) |
|---|---|
| 86 | PKR02298 · Krump rugózás · kar oldalra → PPO04127 (tükr.) · Popping rugózás · kar oldalra |
| 86 | MX766a4702 · Hokey Pokey 3 → MX852afa00 · Hokey Pokey 1 |
| 85 | MX1d8ed703v2 · Szabad tánc 4 → MX4e100904v2 · Szabad tánc 5 |
| 83 | PPO04127 · Popping rugózás · kar oldalra → PKR02298 · Krump rugózás · kar oldalra |
| 83 | PJS02021 · Jazz oldallépés · kar oldalra → PJS01034 · Jazz rugózás · kar fel |
| 83 | PJS02021 · Jazz oldallépés · kar oldalra → PJS01025 · Jazz rugózás · kar fel |
| 83 | MX72025000 · Hip-hop oldallépés · karlendítés → MXa8223800 · Breakdance belépő |
| 82 | PJS01025 · Jazz rugózás · kar fel → PKR02298 · Krump rugózás · kar oldalra |
| 82 | PJS01025 · Jazz rugózás · kar fel → PJS02021 · Jazz oldallépés · kar oldalra |
| 82 | PJS05023 · Jazz lép-zár · kar oldalra → PKR02298 · Krump rugózás · kar oldalra |
| 82 | MX8fb1b902v2 · Szabad tánc 3 → MX1d8ed703v2 (tükr.) · Szabad tánc 4 |
| 81 | PPO04101 · Popping rugózás · vállmozgás → PJS05024 · Jazz lép-zár · kar oldalra |
| 81 | PPO04127 · Popping rugózás · kar oldalra → PJS05024 · Jazz lép-zár · kar oldalra |
| 81 | PPO10124 · Popping rugózás · karlendítés → FPO161232 (tükr.) · Popping freestyle |
| 81 | PLO04158 · Locking rugózás · karkörzés → PLO04155 · Locking lép-zár · karkörzés |
| 81 | PKR02298 · Krump rugózás · kar oldalra → PJS01025 · Jazz rugózás · kar fel |
| 81 | PJS01034 · Jazz rugózás · kar fel → PJS02021 · Jazz oldallépés · kar oldalra |
| 81 | PJS05023 · Jazz lép-zár · kar oldalra → PJS01025 · Jazz rugózás · kar fel |
| 81 | MXef976c02v5 · Hip-hop tánc 3 → PLO09156 (tükr.) · Locking ugrás · karkörzés |
| 80 | PPO05105 · Popping rugózás · vállmozgás → PJS01025 (tükr.) · Jazz rugózás · kar fel |

## 4. A 20 legrosszabb átmenet

| % | A (vége) → B (eleje) |
|---|---|
| 2 | PPO07116 · Popping lép-zár · karlendítés → MX97167100 (tükr.) · Breakdance fagyasztás |
| 2 | PLH05188 · LA style térdemelés · karlendítés → MX97167100 (tükr.) · Breakdance fagyasztás |
| 2 | FHO102048 · House freestyle → MX97167100 · Breakdance fagyasztás |
| 2 | MXc8994300 · Hip-hop ugrás · ütés előre → MX97167100 · Breakdance fagyasztás |
| 2 | MXe3517b00 · Breakdance záró póz → MX97167100 · Breakdance fagyasztás |
| 2 | MX9c62da00 · Breakdance záró póz → MX171cb900 · Padlókombó |
| 2 | MX8fb1b902v2 · Szabad tánc 3 → MX97167100 (tükr.) · Breakdance fagyasztás |
| 2 | MX00266a05 · Thriller 6 → MX171cb900 · Padlókombó |
| 3 | PBR01055 · Toprock rúgás · kar oldalra → MX97167100 · Breakdance fagyasztás |
| 3 | PBR03051 · Toprock rúgás · karkörzés → MX97167100 · Breakdance fagyasztás |
| 3 | PPO01112 · Popping oldallépés · ütés előre → MX97167100 · Breakdance fagyasztás |
| 3 | PPO01106 · Popping oldallépés · ütés előre → MX97167100 · Breakdance fagyasztás |
| 3 | PPO02106 · Popping keresztlépés · karlendítés → MX97167100 · Breakdance fagyasztás |
| 3 | PPO02112 · Popping keresztlépés · karlendítés → MX97167100 · Breakdance fagyasztás |
| 3 | PPO03108 · Popping térdemelés · ütés előre → MX97167100 · Breakdance fagyasztás |
| 3 | PPO03114 · Popping térdemelés · ütés előre → MX97167100 · Breakdance fagyasztás |
| 3 | PPO04101 · Popping rugózás · vállmozgás → MX97167100 · Breakdance fagyasztás |
| 3 | PPO04127 · Popping rugózás · kar oldalra → MX97167100 · Breakdance fagyasztás |
| 3 | PPO05105 · Popping rugózás · vállmozgás → MX97167100 · Breakdance fagyasztás |
| 3 | PPO05111 · Popping rugózás · vállmozgás → MX97167100 · Breakdance fagyasztás |

## 5. Elszigetelt és problémás mozdulatok

Elszigetelt (a „jó” = a felső 10% (≥56%) kimenő vagy bejövő átmenetből < 3): **81** mozdulat (összes 366). A 25 legszigetelt:

| mozdulat | jó kimenő | jó bejövő | legjobb ki | legjobb be |
|---|---|---|---|---|
| FLO041350 · Locking freestyle (gLO) | 0 | 0 | 52 | 55 |
| MX188e1900 · Hip-hop ugrás · ütés előre (gBR) | 0 | 0 | 39 | 44 |
| MXe9583103 · Hip-hop ugrás · ütés előre (gBR) | 0 | 0 | 38 | 48 |
| MXc8994300 · Hip-hop ugrás · ütés előre (gBR) | 0 | 0 | 49 | 48 |
| MX3aa3b100 · Hip-hop rúgás · karlendítés (gMH) | 0 | 0 | 53 | 54 |
| MXdef6e302 · House térdemelés · karlendítés (gHO) | 0 | 0 | 47 | 48 |
| MXdef6e303 · House ugrás · karlendítés (gHO) | 0 | 0 | 49 | 49 |
| MX720d9f01 · Hip-hop ugrás · karlendítés (gLO) | 0 | 0 | 46 | 47 |
| MX2c13cd00 · Hip-hop oldallépés · kar fel (gMH) | 0 | 0 | 54 | 55 |
| MXe3517b00 · Breakdance záró póz (gPW, outro) | 0 | 0 | 52 | 23 |
| MX9c62da00 · Breakdance záró póz (gPW, outro) | 0 | 0 | 44 | 22 |
| MX97167100 · Breakdance fagyasztás (gPW, outro) | 0 | 0 | 22 | 15 |
| MXe1b7e800 · Breakdance fagyasztás (gPW, outro) | 0 | 0 | 22 | 16 |
| MX67094300 · Uprock záró (gPW, outro) | 0 | 0 | 32 | 43 |
| MX7677a400 · Brooklyn uprock (gBR, main) | 0 | 0 | 42 | 41 |
| MXa94e7400 · Szabad tánc 1 (gLH, main) | 0 | 0 | 48 | 49 |
| MX972c9401 · Szabad tánc 2 (gLH, main) | 0 | 0 | 31 | 31 |
| MX8fb1b902 · Szabad tánc 3 (gLH, main) | 0 | 0 | 34 | 42 |
| MXa94e7400v2 · Szabad tánc 1 (gLH, main) | 0 | 0 | 53 | 44 |
| MXef976c02v4 · Hip-hop tánc 3 (gMH, main) | 0 | 0 | 55 | 50 |
| MX171cb900 · Padlókombó (gPW, outro) | 0 | 0 | 44 | 24 |
| MX91b60400 · Hip-hop lépés 1 (gMH, main) | 0 | 0 | 43 | 37 |
| MXae90f201 · Hip-hop lépés 2 (gMH, main) | 0 | 0 | 40 | 39 |
| MX675ab704 · Thriller 5 (gFN, main) | 0 | 0 | 37 | 47 |
| MX00266a05 · Thriller 6 (gFN, main) | 0 | 0 | 15 | 29 |

Megbízhatatlan lábkontaktus (a mozdulat <25%-ában van láb a talajon – padló / levegő): **41** mozdulat; náluk a „foot” jellemző kimarad.

`FJS130348`, `FJS130354`, `FJS030116`, `FJS030316`, `MX188e1900`, `MXe9583100`, `MXe9583101`, `MXe9583102`, `MXe9583103`, `MXc8994300`, `MXb5eea700`, `MXb5eea701`, `MXb5eea704`, `MXdef6e302`, `MX720d9f00`, `MX720d9f01`, `MXe3517b00`, `MX9c62da00`, `MX97167100`, `MXe1b7e800`, `MX67094300`, `MX7677a400`, `MX972c9401`, `MX8fb1b902`, `MXa94e7400v2`, `MX171cb900`, `MX4d842b00v2`, `MX22b3fa01v2`, `MX40224a03v2`, `MX91b60400`, `MXae90f201`, `MXc3731800`, `MXc3731800v2`, `MX9da63001v2`, `MXe334ec02v2`, `MX0fe6c903v2`, `MXda2be404v2`, `MX6b96a400`, `MX3faad701`, `MX95c99002` …

Nem egyenértékű adat: a `role=intro/outro` mozdulatok (belépő / kilépő) és a kisgyerek-készlet (`MOVES2`, kézzel tervezett, nincs j3) **nincs a gráfban** – a gráf csak a mozgásrögzített (j3) mozdulatokat fedi.

## 6. Méret és memória

- motion_graph_v1.json: 84.8 kB (top-16, 366 mozdulat × 2 változat)
- motion_graph_v1.bin: 523.3 kB (teljes 732×732 uint8 mátrix)
- memória (betöltve): ≈ 608 kB (mátrix) + a JSON objektumai – a TV-n ez elhanyagolható a mozdulat-adathoz (j3) képest

A játék ebből jelenleg SEMMIT nem tölt be. Becslés a későbbi használatra: a teljes mátrix uint8-ként a memóriában ugyanennyi (nincs dekódolás), a JSON-t egyszer kell feldolgozni induláskor.

## 7. Hiányzó adat, mérési megbízhatóság

- A `j3` a csípőt vízszintesen az origóba teszi: **a gyökér-pálya (haladási irány) nincs az adatban** → ezt a jellemzőt nem becsüljük (csak a `trav` összesítő szám van). A `com` ezért a támaszpont + csípő-magasság alapján közelít.
- A lábkontaktus magasság + vízszintes sebesség küszöbből jön (nem érzékelő); a megbízhatatlan mozdulatoknál kimarad (7 jellemzőből 6-tal számolunk, a súlyok újraosztódnak).
- A torzó-forgás a váll- és csípővonal vízszintes elfordulása; ha a mozgásrögzítés ezt zajosan adja, a `torso` pontszám is zajos – ezért csak 10% a súlya.
- Az ablak 200 ms a mozdulat saját tempójában (2–6 kép); a játék más tempóra igazít → a sebességek ütem-egységben vannak.
- A súlyok és skálák (`DEFAULTS`) KEZDŐÉRTÉKEK; a TV-s összehasonlítás és mérés alapján hangolandók (`--weights`).
- Az egyszerűsített változatok (`simpleOf`, junior / senior / kisgyerek) a játékban módosított pózokat adnak; a gráf a nyers mozgásrögzítésből számol → ezeken a szinteken a kompatibilitás közelítő.
- A jóváhagyott, tanult mozdulatok (movemeta.ok) később ugyanezzel a számítással adhatók hozzá: `load_moves` bővíthető egy `--extra moves.json` bemenettel (még nincs bekötve).

## 8. Az A motor átmenetei (alapmérés a későbbi összehasonlításhoz)

A jelenlegi stabil motor (A) által épített koreográfiák (6 dalprofil × 2 véletlen mag szintenként) szomszédos mozdulatpárjai a gráf szerint. A vágatlan (nx) folytatások, a nem szomszédos párok és a gráfban nem szereplő mozdulatok (kisgyerek-készlet, profi vágatlan frázis-darabok `X…`, belépő / kilépő) külön vannak jelölve. Az egyszerűsített változatok (`…_a90g`, Junior/Senior/Haladó alaplépés-felépítés) a nyers mozdulat gráf-értékével közelítve szerepelnek.

| szint | koreó | átmenet | pontozott (ebből egyszerűsített) | láncolt (nx) | nem szomszédos | nincs a gráfban | átlag % | medián | p10 | <40% | <60% | ≥75% |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| kid | 12 | 300 | 15 (0) | 0 | 0 | 285 | 56.0 | 60 | 38 | 20% | 47% | 0% |
| junior | 12 | 374 | 175 (158) | 12 | 0 | 187 | 56.9 | 57 | 44 | 6% | 63% | 2% |
| halado | 12 | 374 | 269 (243) | 12 | 0 | 93 | 47.9 | 47 | 35 | 20% | 88% | 0% |
| senior | 12 | 300 | 155 (141) | 8 | 0 | 137 | 52.8 | 53 | 41 | 8% | 77% | 0% |
| profi | 12 | 374 | 159 (0) | 32 | 0 | 183 | 49.7 | 48 | 40 | 9% | 80% | 0% |

Összesen: 773 pontozott átmenet, átlag 51.4%, medián 52%, a gyenge (<40%) átmenetek aránya **12.4%**, a gyenge+közepes (<60%) **77.6%**.
Viszonyításul: a gráf VÉLETLEN párjainak átlaga 40.2%, a gyenge (<40%) arány 45.7%. Az A motor átmenetei tehát átlagosan jobbak a véletlennél (a stílus-, tempó- és családszűrés közvetve segít), de a jó (≥75%) átmenet gyakorlatilag nincs – itt van a javítható rész. Ez az érték a D motor későbbi összehasonlításának alapja (KÉT oszlop: átlag és <40% arány).
