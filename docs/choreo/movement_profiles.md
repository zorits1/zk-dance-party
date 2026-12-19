# ASTRA-007 · Közös mozgástár és választó

Állapot **INTEGRATION_REQUIRED**. Az alapból bekapcsolt változatosság a 63d5ad1 főágban már szerepel. Ez a csomag külön betölthető választó és előszámított adat. A játék jelenlegi kódját érintetlenül hagyja.

## Mit mértünk?

A 63d5ad1 főági választó kiválasztási részét és az új modult ugyanazzal a 416 mesterséges dalprofillal futtattuk. 13 stílus, stílusonként 32 profil, 90–138 BPM, 1–3 energia, haladó szint, profilonként nyolc választás. A stílusváltáskor ürülő nyolcdalos előzmény szándékosan terheli az azonos műfajon belüli változatosságot. A főági választó a játék saját súlyait és tempószabályát használja. Az új változat a Pop címkét 118–132 BPM között is megőrzi.

| Mutató | KI | BE, mai alap | Közös katalógus |
|---|---:|---:|---:|
| Különböző felhasznált lépés az egész futásban | 127 | 141 | 276 |
| Korábbi nyolc profil valamelyikében már szerepelt | 2853 | 2732 | 1666 |
| Közvetlen meglévő címkeegyezés | 3173 | 3163 | 3186 |
| Statikus műfajtiltás megsértése | 0 | 0 | 0 |
| Üres hely | 0 | 0 | 0 |
| Külön main szerepű Mixamo-felvétel | 0 | 0 | 24 |

Mindhárom futás 3328 választást tartalmaz. Az új forráseloszlás 1633 PRO2, 530 PRO, 786 MOVES2, 379 DANCE. A forrás és az azonosító együtt adja a kulcsot, az öt azonos 3D-felvételpárt közös alapazonosítóval számoljuk. A 15 azonos nevű, különböző forrású azonosítót külön kezeljük. A 675 alapazonosító között maradhatnak szemantikailag hasonló lépések.

A mérés kiválasztási próba. Nincs valódi hang, felhős könyvtár, teljes dalszerkezet, Motion Graph, utólagos energiaillesztés vagy TV-renderelés. A címkeegyezés ugyanazokat a címkéket használja, amelyek a pontozásba is bekerültek. Ez regressziós jelző. A zenei hitelességet független táncos értékeléssel kell megmérni. A végleges TV-s adatok eltérhetnek.

## Adat és pontozás

A movement_profiles_v1.json 552 felvételhez tartalmaz profilokat. A meta.sourceHash a pro_moves, mixamo_moves, moves_aist és move_tags JSON nyers bájtsorozatának SHA-256 lenyomata, a fájlok között egy nulla bájttal. A created a változat kiadási dátuma. A data/choreo/** útvonalat az assets-manifest már lefedi.

A moves[id].f a features kulcssorrendjében tárolt 0–100 percentilis. A bokák és csuklók csípőhöz viszonyított ütemenkénti útja, a csípő függőleges szórása és a bokákhoz viszonyított oldalkitérése, a váll és csípő relatív mélységkülönbségének változása, a sebesség relatív szórása, a félütések körüli aktivitás és az átlagos sebesség szerepel benne. Az oldalmozgás a súlyáthelyezés közelítése. A kamera és a klip kezdőfázisa befolyásolja a mérést.

A styles értékei szerkesztői súlyok. A forráscsalád és a korábbi címke adja az alapot, a mozgásjellemzők legfeljebb 25 százalékkal módosítják. A Northern Soul, Swing, Salsa és Samba külön forrásszabályt kapott. Ezek ellenőrizendő javaslatok. A többi forrás saját címkéket használ. A közvetlen, legalább 30 pontos és az eredeti címkével megerősített találat elsőbbséget kap. A többi jelölt súlyszorzója 0,05. A korábbi nyolc dal előfordulásonként 0,45 szorzót ad legfeljebb háromszor.

## Claude integrációja

1. A tools/choreo/movement_selector.js modult a legacy buildbe is vedd be. A profilokat a mozgásokkal együtt egyszer töltsd le. Hiányzó vagy hibás verziónál az eddigi generátor maradjon. A tervkulcs tartalmazza a verziót és a forráslenyomatot. Az új választót a TV-s és stúdiós generáláskor közösen hívd. A VARI alapértéke maradjon BE.
2. Betöltéskor és a könyvtár változásakor építs katalógust. A PRO2 tartalmazza a Mixamót is. A PRO csak betöltés után használható. A MOVES2 nyers kulcsait csak a kiválasztás után süsd ki r2Inst hívással. A mentett tervben a row.key, az előzményben a row.base szerepeljen. Régi ütköző kulcsnál a korábbi forrás szerinti feloldást használd.
3. A főrészben fogadd el az explicit main szerepet. A 75 ilyen felvételt a jelenlegi !m.role kiszűri. A freestyle, intro, outro és mese maradjon külön. Gyerek, torna, DC, saját vagy mentett koreográfia esetén a meglévő útvonal maradjon. A junior és senior fizikai korlátokat a gazda allowed függvénye kötelezően érvényesítse, addig csak haladó és profi szinten engedélyezd.
4. A kódvázban az eligible az adott szintre, forrásra, lejátszhatóságra, szerkesztői kijelölésre és tanult keretre vonatkozó gazdaszabály. Alapból zárjon ki minden ellenőrizetlen esetet. A banned a nyers azonosítót is vizsgálja, mert a jelenlegi adminBanned levágja a záró p betűt. Ne hagyd ki a teljes tiltást, a stílustiltást vagy az aliasokat. Felhős mozgásnál a friss jóváhagyás, minőség, forrásengedély és a meglévő adminisztrátori arány továbbra is kötelező. A régi tanult bekeverést ugyanarra a helyre másodszor ne futtasd.

```js
const rows = MovementSelector.catalog({PRO2, PRO, MOVES2, DANCE, LEARNED}, profiles);
const query = {
  tag, style: code, bpm: dbpm, energy: eS, length: 8, role: 'main',
  related: STY_REL, genreBan: GENRE_BAN, recent: recentByBase,
  approved: m => !!learnApproved(m) && learnQ(m) > 2,
  banned: (id, s) => !!(MOVEBAN[id]?.all || MOVEBAN[id]?.codes?.[s] || adminBanned(id,s)),
  allowed: (row,q) => eligible(row,q) === true
};
const pool = MovementSelector.candidates(rows, query);
const transition = (a,b) => mgOn() ? mgMul(a.m,b.m) : 1;
const selected = MovementSelector.pick(pool, R, usedBases, previousRow, transition);
```

5. Az energyFit 6/12-es cserelistája helyett hívd a replacement függvényt. Azonos hossz, azonos szűrés és a szakasz energiaszabálya szükséges. Tartsd meg a hot felső korlátját. Az engedélyezett jelöltek mindegyike kap esélyt. Üres eredménynél őrizd meg az eredeti érvényes lépést. A rampFit utólag se lazítson a korlátozásokon. A frázismodell keresési szélessége külön paraméter.

```js
const alt = MovementSelector.replacement(rows, {...query, length: s.m.len},
  m => energyOK(m,lev) && (lev !== 'hot' || moveSp(m) <= spQ(.8)),
  R, usedBases, previousRow, transition);
```

6. A pick és replacement a kiválasztott base kulcsot a kapott Setbe írja. Ha elfogyott a készlet, új ciklushoz ürítsd a foglalásokat a szűrők megtartásával. A refrén koreográfiáját változatlanul ismételd. Az új mintavétel csak az újonnan tervezett részekre vonatkozzon.
7. Ellenőrzés kiadás előtt ugyanazokkal a dalokkal, előzményekkel, A és D3 motorral. Mérd a lefedettséget, tiltásokat, a gyorsulásokat, a TV tervezési idejét és az FPS-t. Külön vaktesztben értékeld a stílushoz illeszkedést. A címkemódosításokat csak ezután rögzítsd a közös címketárban.

## Reprodukálás a repó gyökeréből

```sh
python tools/choreo/movement_profiles.py
python -m unittest discover -s tests/choreo -p 'test_movement*.py'
node tools/choreo/benchmark_movement.js
```

A mérés a helyi index.html deklarációit használja. A kiválasztó szerkezetének átalakításakor a kiinduló méréshez a 63d5ad1 index.html szükséges.
