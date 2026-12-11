# cutrug

Böngészős táncjáték TV-re (Android TV-n is), telefonkamerás pontozással – a Just Dance / Dance Central hangulatában, bármilyen YouTube-klipre.

**Játék:** https://zorits1.github.io/zk-dance-party/

## Hogyan működik

1. Nyisd meg a fenti linket a TV böngészőjében, és nyomd meg a **Belépés** gombot. Ennyi a TV-n – onnantól **a TV csak kijelző, minden a telefonról megy**.
2. Olvasd be a QR-kódot a telefonnal. Első alkalommal a telefonon **egyetlen oldalon** minden beállítható – nem kell fülek / ablakok között lépkedni:
   TV-kapcsolat, **kamera + mikrofon**, ki táncol (fiú / lány / férfi / nő), **saját fotó** (galériából vagy a kamerával), **bőrtónus**, a **saját táncosod**
   (bármelyik figura, vagy **saját 3D avatar a fotóidból**), nehézség. A végén **„Kész – áttekintés”** összefoglalót mutat, a **„Rendben, mentés”** után
   a profil a telefonon marad, és minden csatlakozáskor magától átmegy a TV-re – legközelebb csak dalt (ha kell, nehézséget vagy figurát) kell választani.
   A profil bármikor módosítható: **✎ Profil** gomb.
3. **A telefon a teljes távirányító** (egy oldal, görgetve):
   - fent a **Most** kártya mindig a TV állapotához illő gombokat mutatja (Indulás, Gyakorlás, Szünet, Kilépés, Még egyszer, Következő dal…),
     tánc közben pedig az **ütemjelet** is (4 pötty a zenére, BPM, refrén / kiállás / nyugodt rész) – és hogy a mikrofon **élőben figyeli a zenét**,
   - alatta a dalválasztás (keresés / link beillesztése), a **nehézség** és a **figura** gyors váltása, lejátszási lista, korábbi és népszerű dalok,
   - **⚙️ További beállítások** (lenyitható): stílus, táncos csapat, fotó a figurához, szinkron-finomhangolás, mikrofonos szinkron, újraelemzés, gyakorlás,
     tanulás videóból, demó, toplista, kamera-előnézet és -váltás, TV váltása, YouTube-kulcs, Firebase.
   - **Saját 3D avatar:** a profilban „＋ Saját 3D avatar a fotóidból” – az ingyenes **Avaturn** néhány szelfiből élethű 3D avatart készít (a telefonon belül nyílik meg);
     vagy bármilyen **.glb** avatar feltölthető (Avaturn, Ready Player Me-szerű / Mixamo csontváz). A textúrák 1024 px-re kicsinyítve egyszer átmennek a TV-re,
     ott is megmaradnak – a saját avatar lesz a fő táncos.
4. A dalok kezelése – a TV-n nem kell linket bepötyögni:
   - 📋 gomb: a kimásolt YouTube-linket beilleszti; **▶ Lejátszás most** vagy **＋ Sorba**,
   - keresés a már táncolt és a népszerű dalok között (opcionálisan a YouTube-on is, saját ingyenes API-kulccsal),
   - **YouTube app → Megosztás → ZK Dance** (ha a telefonos oldalt telepíted: böngésző menü → „Hozzáadás a kezdőképernyőhöz”),
   - **lejátszási lista**: sorrend (↑↓), törlés, azonnali indítás, „Következő”. A TV a dal végén magától tölti a következőt, és 8 mp múlva indul.
   - A TV-kód állandó, a telefon megjegyzi – nem kell minden alkalommal QR-kódot olvasni.
5. **A dalt az alkalmazás maga ismeri fel**, telefon-mikrofon nélkül:
   - a klip címéből megkeresi a dalt az **iTunes** és a **Deezer** nyilvános zene-adatbázisában (műfaj, megjelenés éve, Deezer-BPM),
   - letölti a 30 másodperces hivatalos előzenét, és a böngészőben elemzi: tempó, lábdob-minta, lábcin, pergő, hangszín,
   - ebből jön a **finom stílus** (House, Deep House, Techno, EDM, Drum & Bass, Hip-hop / Rap, Trap, R&B, Pop, Rock, Metal, Latin / Reggaeton, Disco / Funk, Retro, Magyar, Gyerekdal).
6. **Ütemszinkron tapssal:** az első indításnál a táncosok kb. 8-at tapsolnak a zenére – a telefon kamerája látja a tapsot, és ebből áll be pontosan az ütem. Dalonként egyszer kell, utána elmentjük (a globális adatbázisba is), így legközelebb – és más játékosoknál – azonnal indul. Ha a tempót sem találta meg az adatbázis, kb. 16 taps kell.
7. Indulhat a tánc, vagy előbb a **Lépések begyakorlása** fél tempóban.
8. A telefon kamerája figyeli a mozgást (max. 2 játékos), a TV pontoz: Perfect / Szuper / Jó / Hoppá.

## Központi admin lap, fiókok és előfizetések; a fő tárból nem törölhető mozdulat (2026. december 9.)

- **Központ (`?admin`, PIN + Firebase admin-belépés):** az admin lap tetején egy kártya: **Játék**, **Koreográfia-stúdió** (`?editor`), **Tanulás Manager és elemzések** (`?studio`: zenetérkép, videóból tanulás, mozdulatkönyvtár), **Statisztika** (`?stats`), **Automata feladatok** (a GitHub Actions oldala: elemzések és építések futtatása a „Run workflow” gombbal) és **Fiókok és előfizetések**.
- **Fiókok és előfizetések (új fül az admin lapon):** a játékosok listája (becenév, név, e-mail, ország, pont, csomag) keresővel; egy sorra kattintva a részletek (születési év, hírlevél, feltételek elfogadása, uid) és a csomag: +1 / +3 / +12 hónap vagy visszavonás; **előfizetés-kapcsoló** (`cfg/pay/on`); **CSV (számlázáshoz)**. Az `accounts` és a `plans` ág teljes listáját csak az admin olvashatja (új szabály). A játékos saját fiókja továbbra is a telefonon van (Fiók).
- **A fő mozgástárból nem lehet mozdulatot törölni:** a Tanulás Managerből kikerült a „Videó törlése a lépéseivel”; a `moves` ágon a Firebase-szabály sem enged törlést senkinek (az admin sem). Mozdulatot kizárni (egészben vagy stílusonként), visszaengedni és átsorolni lehet; a „Törlöm” gomb az átnézésben „Kizárom a játékból” lett. **Saját listát bárki törölhet** (a „↺ Törölt listák” visszahozza). Ha valamit mégis végleg törölni kell, azt a Firebase-konzolban lehet.
- Böngészős próba: `tests/browser/admin_hub.py`.

## Kihívás, csoportok, ranglista (2026. december 9.)

- **Kihívás (alapfunkció, ingyenes):** tánc után a telefonon (vagy a TV eredménykártyáján) **Kihívás küldése** → **Barátnak – link küldése**: a telefon saját megosztás-menüje nyílik (WhatsApp, Messenger, Viber, SMS…). A link (`?c=<azonosító>`) telefonon a kihívás-lapot nyitja: ki hívott ki, melyik dalra, milyen szinten, hány ponttal. A meghívott regisztrál / belép, **Elfogadom**, majd a TV-hez csatlakozva a **Kihívások** kártyáról indítja (a TV a dalt a kihívás szintjén tölti be, és az eredménynél a kihívó pontjához méri). Az eredmény mindkét félnél megjelenik (a kihívónál „új eredmény” jelzéssel).
- **Csoportok:** **＋ Új csoport** → meghívó link (`?g=<azonosító>`) bármilyen üzenetben; a tagok a csoportnak is küldhetnek kihívást. **Csoport-ranglista:** győzelmek és pontok a csoport kihívásaiból.
- **Ranglista:** heti és összesített, világ vagy saját ország. Csak regisztrált fiókkal; minden eltáncolt dal pontja hozzáadódik (Firebase-szabály: dalonként legfeljebb 200 000 pont, a dalszám pontosan eggyel nő, a becenév a fiókból jön).
- **Előfizetés (előkészítve, alapból KI):** a `cfg/pay/on = true` kapcsolóval a csoportok, a ranglistára kerülés és a profi koreográfusok (jóváhagyott, `pro` jelölésű) koreói csak csomaggal érhetők el (`plans/<uid>/until`, csak admin írja). Az egy-egy elleni kihívás mindig ingyenes.
- **Csoport a csoport ellen (párbaj):** tánc után **Kihívás küldése** → **Csoport a csoport ellen** → a saját csoport nevére koppintva link készül, amit a másik csoport **vezetője** (aki létrehozta) a megnyitás után a saját csoportjával elfogad (`chal/<id>/g2`, csak a vezető, csak egyszer; a saját csoport nem lehet saját ellenfele). Mindkét csoport tagjai táncolhatják; a csoport pontja a **legjobb 5 tag eredményének összege** (így a létszám nem dönt, de a részvétel számít). Az állás a Kihívások kártyán és a csoport ablakában a ⚔ gombbal látszik. Csoportot kell létrehozni (előfizetéshez kötött funkció, ha a kapcsoló be van kapcsolva).
- **Eredmény visszaküldése (értesítés szerver nélkül):** ha a kihívott eltáncolta a dalt, a telefon felajánlja, hogy a megosztás-menün át (WhatsApp, Messenger, Viber…) elküldi a kihívónak az eredményt a linkkel – így a kihívó a saját üzenetküldőjében kap jelzést, és a kör zárul. Az appban a Kihívások kártya továbbra is jelzi az új eredményt (nyitáskor üzenet, és kétpercenként frissül). Valódi push / e-mail értesítés szervert igényel (Firebase Cloud Functions, Blaze csomag) – nincs bekötve.
- **Csomagok (stúdió → Csomagok, csak fő admin):** becenév alapján +1 / +3 / +12 hónap csomag adása vagy visszavonása (`plans/<uid>`), és az előfizetés-kapcsoló (`cfg/pay/on`) be-/kikapcsolása. Fizetési szolgáltató nincs bekötve: a csomagot te adod ki (pl. átutalás vagy számla után).
- Angol fordítás az új szövegekhez. Böngészős próba: `tests/browser/phone_chal.py` (párbajjal és visszaküldéssel), `tests/browser/editor_crew.py` (csomagokkal). A szabálytesztek (`tests/rules.test.mjs`) a CI-ben futnak emulátorban.

## Koreográfusok a stúdióban: meghívás, beküldés, jóváhagyás, riport (2026. december 9.)

- **Meghívás (fő admin):** stúdió → **Koreográfusok** → e-mail + név → **Meghívás**. A meghívó szövege másolható, WhatsAppon vagy e-mailben küldhető. A koreográfus számítógépen a `?editor&inv=1` linket nyitja meg, és azzal a Google-fiókkal lép be, amelyre a meghívó szól. A hozzáférés bármikor visszavonható (a munkái és a riport megmaradnak).
- **Koreográfus:** saját mozdulatlistákat és piszkozatokat kezel (a fiókjához kötve, más nem látja). Élesíteni, lockolni, mozdulatot kizárni nem tud. Ha kész: **Beküldés jóváhagyásra** (üzenettel). A **Beküldéseim** alatt látja az állapotot (Jóváhagyásra vár / Élesítve / Visszaküldve) és a jóváhagyó megjegyzését; visszaküldöttet javíthat és újraküldhet.
- **Jóváhagyás (fő admin):** **Jóváhagyásra vár (N)** → **Átnézés**: a koreó betöltődik a szerkesztőbe, végignézhető, javítható. **Jóváhagyás és élesítés** → a játékban ez megy; vagy **Visszaküldés** megjegyzéssel.
- **Szerzőség:** élesítéskor rögzül, ki állította össze (és hogy az admin javított-e rajta) – `credits/<dal>/<szint>`, csak a fő admin olvassa, sehol nem jelenik meg nyilvánosan.
- **Riport:** **Koreográfusok** ablak: koreográfusonként beküldött / jóváhagyott / most élesben / várakozó / visszaküldött, időszak-szűrővel; **Riport letöltése (CSV)** soronként minden beküldéssel (a javadalmazáshoz). A **Listái** gombbal a koreográfus mozdulatlistái megnézhetők és átvehetők.
- Firebase-ágak: `invites`, `editors`, `subs`, `credits` (új), `adminlib` (a meghívott koreográfus is a sajátját). A szabályokat közzé kell tenni (firebase-rules.json).

## Automata koreó csak a kiválasztott stílusból (2026. december 8. este)

- Az **✨ Automata koreó** csak abból a mozdulatkészletből dolgozik, amit a mozdulattárban éppen kiválasztottál: stílus-chip (pl. Hip-hop / Rap), forrás-szűrő (Tanult / Profi / Okt. 23 / Tervezett) és/vagy saját lista. Ha semmi nincs kiválasztva (Mind), az egész tárból.
- A gomb felirata kiírja a hatókört („– csak: Hip-hop / Rap”); a kész-üzenet a mozdulatok számát. Ha kevés mozdulat van (pl. EDM: 4), jelzi, hogy ismétlődni fog; ha a szűrő üres, az egész tárból dolgozik és szól.
- Dal megnyitásakor a kezdő javaslat továbbra is az egész tárból készül, a szűrőtől függetlenül.
- **Több stílus egyszerre**: a stílus-chipek kapcsolók – kattintásra be/ki, tetszőleges számú jelölhető ki (a „Mind” mindet törli). A tár a kijelölt stílusok szakaszait mutatja, az Automata koreó a kijelölt stílusok egyesített készletéből dolgozik („– csak: Hip-hop / Rap + R&B”).

## Finomabb kar, fej-utánmozgás, popping-csuklóütés (2026. december 8. este)

- **Mérés** (AIST++ SMPL, 60 Hz forrás → a játék 12 minta/ütem adata → a 30 ms-os rángásvédő szűrő): a mintavétel popping alkarnál csak ~1°-ot veszt, a szűrő viszont a csúcs-szögsebességet ~10–25%-kal csökkentette (gPO 12,8 → 11,5 rad/s; gHO 20,2 → 16,9; gLO 26,9 → 21,9).
- **Élesebb kar**: a váll, felkar, alkar és kéz forgásainak szűrője 30 → 12 ms (gPO 11,5 → 12,6; gHO 16,9 → 19,4; gLO 21,8 → 25,6 rad/s). A törzs és a láb marad a régi (`V3D.crisp=false` visszaállítja).
- **Fej-utánmozgás** (`V3D.follow`): a mellkas / nyak / fej a törzs mozgását kis késéssel követi; a lemaradás legfeljebb ~3° (mellkas) – 8° (fej); a karok és a vállak világbeli állása változatlan (mérve: < 0,2°).
- **Popping-csuklóütés** (`V3D.popHit`): csak popping (gPO) mozdulatnál, a negyedekre a csukló rövid ±9°-os ütése (váltakozó irány) – az AIST++ nem rögzít csuklót. Más mozdulatnál nincs hatása.
- Az utánmozgás és az ütés a 3. teljesítményfokozattól kikapcsol (`V3D.fineOff`).
- Nyitott: valódi kéz-/csuklóadat (pl. MediaPipe Hands a tanító videókból) – ez adná a „hiteles” finom mozgást.

## Élő ujjak és lábujjak (2026. december 8. este)

- Az ujjak élő mozgása (nyílt ↔ laza a kéz sebessége szerint, enyhe hullámzás) a 12-08-i visszavonás óta ki volt kapcsolva; most újra be van kötve, **csak az ujjcsontokat mozgatja** – a csukló, a kar és a törzs nem változik (az ugráló kezet a törzs-korlátozó okozta, az továbbra is ki van kapcsolva).
- Az ujjak a VRM-karaktereken is élnek (humanoid csontnevekből: 4 ujj × 2–3 perc; a hüvelykujj ott kimarad).
- **Lábujjak**: talajon a lábujjak a talajon maradnak (sarokemelésnél a lábfejhez képest felhajlanak), levegőben lazán lehajlanak.
- Teljesítmény: a 3. teljesítményfokozattól (kisebb felbontás) az ujj- és lábujj-animáció kikapcsol (`V3D.fineOff`).
- Szándékosan nincs gerinc/fej „utánmozgás”: a mellkas elforgatása a karokat is vinné (ugyanaz, mint az ugráló kéz).

## Stúdió: nagyobb, háttér nélküli 3D figura + élethű előnézet a tár fölött (2026. december 8. este)

- A stúdió 3D-színpada nagyobb (a sorok újraosztva), a figura közelebbi kamerával, háttér nélkül (sötét lap, nincs szintetizátor-rács, nincs fénycsóva).
- **Élethű előnézet**: ha az egeret egy mozdulattár-kártya fölé viszed, felette egy nagy ablakban az élethű 3D táncos hurokban eltáncolja azt a mozdulatot (a szerkesztett dal tempójában, a kiválasztott szinten). A pálcikaember a kicsinyített kártyákon marad. A második 3D-ablak a főelőnézet betöltése után 2,5 mp-cel indul.

## Stúdió: stílusokra osztott tár, tanuló Automata koreó, listába-tétel és behúzás javítva (2026. december 8. este)

- **Tár**: függőlegesen görgethető rács, stílusonként szakaszokra bontva (a dal stílusa van elöl), stílus-chipekkel szűrhető; nincs 300-as limit, mind a ~600 mozdulat elérhető. A tár magasabb. Minden mozdulat a legjobban illő stílusába kerül (profi mozdulatoknál a műfaj-kód alapján).
- **Behúzás hiba**: a tárból húzott kártyát a böngésző „tiltott” műveletként kezelte (copy vs move), ezért nem esett be – javítva.
- **♥ Listába szürke (auto) lépésnél**: a javasolt mozdulat kerül a listába.
- **✨ Automata koreó**: a SAJÁT publikált koreóidból tanul (mozdulat-gyakoriság dalstílusonként + melyik mozdulat után mi jön), a stílus-illeszkedéssel és ismétlés-büntetéssel együtt; újra megnyomva új változat, Ctrl+Z visszavon. Új dal megnyitásakor is ez ad kezdő javaslatot, ha van már saját koreód.

## Stúdió: nincs több magától újratöltés (2026. december 8.)

- Az „új verzió esetén az oldal újratölt” figyelő a `?editor`, `?studio`, `?admin`, `?edprev` és `?stats` oldalakon már ki van kapcsolva, így szerkesztés közben soha nem töltődik újra az oldal (korábban egy friss kiadás után a kijelölés közben is megtörtént, a mentetlen munka rovására).

## Stílushoz illő tánc, tanult lépések kikapcsolva (2026. december 5.)
- **Mérés előbb:** a koreográfia-építőt fejléc nélkül (Playwright) lefuttattuk a saját dalokkal. Eredmény: hip-hop felismerés esetén 100% „Middle Hip-hop” lépés (jazz nem), de
  Pop / Magyar / R&B felismerésnél (110 BPM alatt) a Pop = 100% street jazz, a „Dance Central” módban pedig slágermozdulatok (Thriller-zombi, menetelés) is bekeveredtek hip-hop dalokba.
- **Javítás:** a stílus MINDEN rokon műfaja együtt szerepel (hip-hop: Middle + LA + popping + breaking toprock; pop: jazz + LA + waacking; R&B: LA + jazz + Middle), nem egyetlen zárt műfaj.
  Ha a stílus nem derült ki (alap = Pop), vegyes keverék jön (LA, jazz, Middle, house), nem 100% jazz. A slágermozdulatok csak akkor kerülnek be, ha legalább félig illenek a stílushoz.
- **Tanult lépések:** a videóból tanult lépések alapból NEM kerülnek a táncba (eddig 25–35%); csak az admin oldalon beállított aránnyal („Tanult mozdulatok aránya stílusonként”).
  Ok: mind a 139 tanult lépés „Pop” címkét kapott, 33 féle névre oszlanak (oldallépés / lép-zár / térdemelés / ugrás + karlendítés), és az automatikus osztályzat 66-ot „kiváló”-nak minősített.

## Firebase-biztonság: belépés és szigorított szabályok (2026. december 5.)
- **Mi változik:** eddig az adatbázist bárki írhatta (pl. bármelyik mozdulatot letilthatta, bármelyik dal koreográfiáját felülírhatta).
  Most minden eszköz **névtelenül belép** (a játékos semmit nem lát belőle), az admin pedig **e-maillel + jelszóval** az admin oldalon.
- **Szabályok** (`firebase-rules.json`): írni csak belépve lehet; a mozdulat-tiltás (`moveban`), az osztályzat (`movemeta`), a koreográfia (`custom`)
  és a tanulási arány (`learnmix`) csak adminnak (`admins/<uid> = true`); a mozdulatokat (`moves`) bárki létrehozhatja, felülírni csak az admin.
  Az olvasás és a telefon–TV relé változatlan.
- **Hogyan:** a játék egyetlen helyen, a `fetch` körül teszi a saját adatbázis hívásaira az `?auth=<token>` paramétert (`FIREBASE_API_KEY`, `fbToken`);
  lejárt tokennél egyszer újrapróbál. API-kulcs nélkül, vagy ha a belépés nem sikerül, a hívás token nélkül megy – a régi szabályokkal így semmi nem áll le.
  A felhős tanító (GitHub-titkok: `FB_ADMIN_EMAIL`, `FB_ADMIN_PASSWORD`) adminként, a Colab, a Hugging Face-tér és a laptopos segéd névtelenül lép be.
- **Bekapcsolás sorrendje:** Firebase-konzolban Anonymous + Email/Password belépés, admin fiók → API-kulcs a kódba → admin-belépés az admin oldalon,
  az uid felvétele az `admins` ág alá → GitHub-titkok → **csak ezután** az új szabályok közzététele.

## Gyerekmese, élethű torna, egyenletes tempó, pont a szabad részekért (2026. december 4. este)
- **Kisgyerek = mese a zenére:** a táncosok is gyerekek (Panni, Tomi, Bazsi), a versszakok egy kis történetet mesélnek el sorban:
  két lépés jobbra a **kiskutyához**, leguggolás és simogatás, integetés; ugyanez balra a **cicával**; a cicát **ölbe veszi** és ringatja jobbra-balra,
  majd leteszi; **lufi** száll le felülről – felugrik és két kézzel elkapja, a zsinórját fogja, a nyolcas végén elengedi; a refrénben **kerget a kutyus**,
  és nagy kört fut (közben színes lufik szállnak fel a színpad két oldalán), meg a pörgés. A kellékek (kutya, cica, lufi) egyszerű, kerek 3D-s formák
  (nincs letöltés), és a vezető táncos mozdulatához igazodnak: odaszaladnak, a simogató kéz alá állnak, a táncos kezébe kerülnek. Mozdulatok:
  `kidpetR`, `kidpetL`, `kidcradle`, `kidballoon`, `kidchase` (MOVES2), kellékek: `V3D.propTick`, állapot: `kidProp()`.
- **Torna – élethű gyakorlatok:** mind a 17 gyakorlat térben, valódi testtartással készül (ugyanaz a mozdulat-motor, mint a táncoknál, groove nélkül):
  guggolásnál a csípő hátra megy, a térd előre, a törzs előredől, a kar előre nyúlik; oldalkitörésnél a hátsó láb nyújtott; menetelésnél a térd
  tényleg felemelkedik; ugrás előtt lendületvétel, érkezéskor fékezés; a talp nem csúszik (talpzár). A régi, szemből rajzolt 2D-s szögek: `?oldtorna`.
- **Egyenletes tempó:** egy dalon belül a mozdulatok sűrűsége a szinthez és a dal energiájához illő célérték körül marad – a sűrűbb mozdulat karja
  nyugodtabb (a lépés változatlan); a szabad részek (intro, kifutás, háttértáncosok, profi szakaszok) sem „robbannak be” (Junior intro 1,4 → 0,9).
- **Pont a szabad részekért is:** az intro, a híd, a kifutás (és a freestyle) alatt az energiádért, intenzitásodért és az ütemre mozgásért kapsz pontot;
  a felirat: „Mozogj szabadon a zenére – az energiádért kapsz pontot”. Egy dalban több szabad rész is lehet.
- **Gyorsabb indulás:** dalonként nem töltjük újra a csapatot (figura-betöltés, színezés, shader-fordítás), a kártyák sziluettjei előre elkészülnek,
  és tánc közben ritkábban frissülnek – az elején nem akad meg a kép.
- **Felület:** a dal címe tánc közben csak a képernyő tetején látszik (a videó alatti ismétlés eltűnt).

## Váll, csavarás, felépített koreográfia, vágatlan profi szakaszok (2026. december 4. délután)
- **Váll:** a kulcscsont a karral együtt mozog, mint az embernél – 45° karemelés fölött emelkedik (fent kb. 30°), előre nyúló karnál előre jön.
  Így a fej fölé emelt karnál nem lapul össze a deltaizom, nem keskenyedik el a váll. Az új mozgásban ez váltja a felvétel kulcscsont-forgását
  (a 17 pontból nem mérhető; a férfi figuráknál 20–35°-kal lehúzta a vállat – „lecsúszott váll”). Mérés (Rocketbox férfi, locking): a kar gyökere
  legfeljebb ~1 cm-rel kerül a nyugalmi helyzet alá (korábban 7 cm-rel).
- **Felkar-csavarás a régi úton** (Kisgyerek, Dance Central, videóból tanult lépések): a természetes helyzethez képest számoljuk, legfeljebb ±110°,
  a túlfeszített könyök-irányt csak erős hajlításnál fogadjuk el. Korábban 160–170°-ra is elcsavarodott – ettől tűnt el / vékonyodott el a váll
  és fordult ki a kéz (a mérésben a legnagyobb csavarás 170° → 121°).
- **Alkar-csavarás az új úton:** legfeljebb ±45° a felkarhoz képest, a kézfej az alkarral együtt fordul vissza.
- **Felépített koreográfia** (Junior, Haladó, Senior): minden új mozdulat először „– alap” változatban jön (a lépés teljes, a kar csak 30%-ban mozog
  a mozdulat átlagos karállása körül), utána teljes egészében; az első refrén „– könnyítve” (50%), a következő már teljes; a versszak a legegyszerűbb
  mozdulattal kezd, és egyre összetettebb lesz. Az egyszerűsített változat pontjai és pontozási szögkulcsai a forgásokból készülnek – a figura és a
  pontozás ugyanazt kéri. Profin nincs (ott rögtön a teljes mozdulat), a Kisgyerek szint saját készlete változatlan.
- **Vágatlan profi szakaszok:** az intro, a híd („Nézd a profit” – az egész csapat), a kifutás és a háttértáncosok egy profi táncos 32 ütemes,
  vágatlan koreográfiáját táncolják (20 szakasz, 9 stílus, AIST++ szabad koreográfiák). A darabok között nincs átúszás, a mozgás folytonos.
  Ezekért az energiád alapján jár pont (lásd fent). `data/pro_phrases.json` + `.bin`, készítője `tools/pro_phrases.py`.
- **Tempó:** a dal tempójához közelebbi felvételek jönnek (szigorúbb illesztés) – kevesebb gyorsítás / lassítás.

## Élethű mozgás: a profi táncosok ízületi forgásai, talpzárral (2026. december 4.)
- **Mi változott:** eddig a figura a profi táncos 17 pontjának helyzetéből „rakta össze” a mozgását – a felkar és az alkar csavarását becsülni kellett
  (ettől csavarodott ki a kéz), és a karakter lába más hosszú, mint a táncosé (ettől csúszott a talp). Most mind a 237 profi mozdulathoz megvan a táncos
  **valódi ízületi forgása** (AIST++ SMPL, 20 ízület, ütemenként 12 minta), és a figura ezt kapja: ugyanaz a nyolcas, ugyanaz az ütemrács, ugyanaz a tükrözés.
- **Talpzár:** a láb kétcsontú inverz kinematikával a táncos (a karakter lábhosszára arányosított) bokahelyére kerül; ha a talp a talajon áll és alig mozog,
  a helye rögzül, felemeléskor lágyan elenged; csúsztatott lépésnél (house, locking) nem fog meg. Ha a cél nem érhető el, a csípő ereszkedik egy kicsit.
- **A pontozás azt kéri, amit a figura mutat:** a nyolcasok körbezárt végén (utolsó 2 ütem) a `j3` végtagjai is a forgásokból készülnek, a szögkulcsok (`k`) ebből –
  így nincs eltérés a látott és a pontozott mozdulat között (és a régi úton sem „megy át” a kar a vállon).
- Ahol nincs forgásadat (videóból tanult, kézzel tervezett, ikonikus mozdulatok; a „Profi + ikonikus” és a „Dance Central” motor simított kezű nyolcasai),
  a régi út fut, és a kettő csontonként, lágyan úszik át.
- **Kapcsoló:** telefon → Táncosok → *Mozgás: Új – élethű / Régi* (a TV megjegyzi). A címben `?rot=0` a régi, `?rot=1` az új. Alapból az új.
- **Mérés** (a játékban, ugyanazon a koreográfián, régi → új; house, disco, pop, hip-hop, 20–20 mp): a felkar csavarása (p95) 54–111° → 20–24°;
  csavarás-ugrás (> 600°/s) 0–63 → 0–8 (a maradék a fej fölé emelt karnál a mérés szingularitása); talpcsúszás talajon (medián) house 24 → 2 cm/s,
  disco 30 → 11 cm/s, pop / hip-hop ~0; a kar iránya a forráshoz képest ugyanolyan pontos (medián 2–4°, p95 ≤ 9°). Gépidő: ~0,1 ms / táncos / képkocka (mint eddig).
- **Adat:** `data/pro_rot.bin` (2,6 MB, 236 mozdulat) + `data/pro_rot.json`, készítője `tools/build_pro_rot.py` (az `aist-raw` és az `aist-smpl` ágból;
  ugyanaz a parancs a `data/pro_moves.json` körbezárt végét is frissíti, és ellenőrzi, hogy a többi minta bitre egyezik). Az AIST++ hivatalos `motions.zip`-je
  csak 411 / 1408 felvételt tartalmaz (google/aistplusplus_dataset#2); a hiányzókat az EDGE (Stanford) csomagjából pótoljuk – az átfedő 411 fájl bájtra azonos,
  a pickle-t korlátozott betöltő olvassa (`.github/workflows/aist-smpl.yml`, `tools/proto/export_aist_smpl.py`).

## Táncos a kamerából + saját 3D avatar (2026. november 26. késő éjjel)
- **Kamera alapján (fotó nélkül):** a telefon a ruha mellett a **bőr- és hajszínt** is leolvassa (orcák, fejtető). A vezető figura: a bőrszínhez legközelebbi, a ruha a látott színekre színeződik, a haj a látott hajszínt kapja. **38 év fölött** felnőtt (Rocketbox) figura, a ruhájához leginkább illő (ezeket nem színezzük át – az atlasz-textúrán elcsúszna).
- **Telefon főoldal:** „🎨 Táncos a kamerámból” (azonnal újraöltözteti a vezető táncost a kamerakép alapján) és „🧑 Saját 3D avatar (fotókból)” (Avaturn, 3 szelfi) gomb.

## Cut The Rug logó, változó háttér, gyerekmozgások (2026. november 26. késő éjjel)
- **Logó és név a felületen: „Cut The Rug”** (új neon logó: táncparkett + villám; a rendszer belül továbbra is cutrug).
- **Változó háttér a táncosok mögött:** dalonként más téma (neon rács, fénycsóvák, lebegő fények, hangszínkép, hullámok) és színvilág, a refrénben váltás és felvillanás, ütemre lüktet.
- **Kisgyerek:** a legegyszerűbb profi (AIST++) alaplépések + vidám gyerekmozdulatok (pörgés, szökdelés, térdemelés, körbefutás), Dance Central-szerkezettel (taps, pörgés, záró póz), gyorsabb dalnál fél tempóban.
- **Változatosabb haladó koreográfia:** 3 különböző versszak-mozdulat (eddig 2).
- **Hang kattintás nélkül:** ha a böngésző engedi az automatikus lejátszást (Edge: edge://settings/content/mediaAutoplay → a webhely engedélyezése), a TV-n egyáltalán nem kell kattintani; különben egy kattintás az egész estére.

## Automatikus tanulás Google Drive-ról (2026. november 26. éjjel)
- Drive-mappa: **„cutrug tanulás / 1 - ide tedd a videókat”** (a fájlnév elején lehet a stílus: `House - shuffle.mp4`). A Colab-jegyzetfüzet (`tools/cutrug_mocap.ipynb`, „Mindegyik futtatása”) minden új videót feldolgoz, az eredményt a Firebase-be küldi (`mocap/<id>` + `mocap_idx/<id>`), a videót és a JSON-t a „2 - feldolgozva” mappába teszi. A testmodell (SMPL-X) a Drive-ra mentődik, így a belépés csak egyszer kell.
- A Tanuló stúdió „Feldolgozott videók” listája magától frissül (30 mp-enként); ha egy videó minden lépéséről döntöttél, lekerül a listáról.
- Firebase-szabályok: új `mocap`, `mocap_idx` ágak.

## Tanuló stúdió – profi lépések videóból 3D mozgáskövetéssel (2026. november 26. éjjel)
- **`index.html?studio`** (admin PIN): bal oldalt a stúdió-panel, jobbra a 3D figura. 1) Videóból mozgásfájl a Google Colabban, 2) a fájl betöltése, 3) átnézés: a figura egyenként, a lépés saját tempójában eltáncolja; név, stílus, ✓ Mentés / ✕. A mentett lépés a stílus-könyvtárba kerül (Firebase `moves`, tempóval).
- **`tools/cutrug_mocap.ipynb`** (Colab, ingyenes T4 GPU): videó (feltöltés vagy saját/engedélyezett link) → ütem a zenéből (librosa) → **GVHMR** világkoordinátás 3D mozgáskövetés (SMPL, a táncos útja is: oldalra lépés, forgás) → `tools/mocap_to_moves.py` → nyolcasok ugyanazzal a feldolgozással, mint az AIST++ profi lépések (`tools/pro_moves.py`: ütemrács, minőségpont, körbezárás, név, szögek) → `…_cutrug.json`. Első alkalommal ingyenes SMPL-X regisztráció kell (smpl-x.is.tue.mpg.de).
- `data/mocap_example.json`: példafájl (AIST++ house-részletek a mozgáskövetés kimeneti formátumában) – a stúdió „Példa betöltése” gombja.
- Admin → Tanítás fül: a stúdió kártyája legfelül; a böngészős gyors tanítás megmaradt.

## Javítások (2026. november 26. éjjel)
- **Alapértelmezett koreográfia-motor: „Eredeti profi”** (a felhasználó szerint ez a legjobb); a Dance Central / Okt. 23-i / Profi + ikonikus továbbra is választható. Ebben a motorban tanult lépés csak akkor kerül be, ha az admin az adott stílushoz kifejezetten beállította az arányt.
- **Nehézségváltás tánc közben:** az új koreográfia a következő nyolcastól érvényes, a kártyák újraindulnak (eddig a régi maradt, a kártyák „beragadtak”).
- **Új dal indulása:** ha az ütemet a telefon mikrofonja méri, az automatikus indulás a mérés UTÁN jön (eddig a Kész képernyőn megállt); a tapsos szinkron legfeljebb 10 mp-et vár (25 helyett), utána becsült ütemmel megy.
- **Mentett dal:** a betöltés nem írja felül az elemzés állapotát (a rejtett videót a böngésző nem indította el).
- **Oldalra járás:** egyedül a fő táncos szélesebben mozoghat oldalra (±1,7 egység a korábbi ±1,1 helyett).

## Tanító mód egy képernyőn, átnézés 3D figurán (2026. november 26. késő este)
- **Telefon: 🎓 Tanító mód** (admin PIN-nel feloldott telefonon a főoldalon egy gomb): egy képernyő – link → „Indítás a TV-n” → a telefon magától a hátsó kamerára vált, élőben mutatja, mit lát, és jelzi: „✓ Látom a táncost / ✗ Nem látom” + haladás → a végén a lépések listája.
- **TV tanuló módban:** a YouTube-videó **középen, a tánc közbeni keret kb. négyszeresén** (kétszeres szélesség); fölötte az állapot, jobbra kicsiben, amit a telefon lát.
- **Átnézés:** a megtanult lépéseket a **3D figura** táncolja el (eredeti tempóban, kétszer egymás után, a kártyákkal). A telefonon mindegyikhez **javasolt név** (a mozgásból: pl. „House oldallépés · taps”, „térdemelés”, „rúgás”, „forgás”, „karok fel”) és **javasolt stílus**; ▶ TV-n / ✓ Mentés / ✕ Elvetem. Csak a mentett lépések kerülnek a stílus-könyvtárba (Firebase + helyben).
- **Tempó:** a lépés ütemenként tárolódik (8 ütem, 64 kulcskép), így bármilyen dalhoz igazodik (gyors dalnál fél tempóban); a forrás tempója is mentődik (`b`), és a hasonló tempójú dalokba kerül be gyakrabban.
- Firebase-szabály: `moves.b` (tempó) – a `firebase-rules.json` újra közzéteendő.

## Tanítás YouTube-linkből, stílus-könyvtár, saját adatok, biztonság (2026. november 26. este)
- **Belső (előlapi) kamera alapból** – a telefon képernyője a táncosok felé néz. A „Kamera váltás” megmarad, és megjegyzi a választást. Videóból tanuláskor (a telefon a TV-t filmezi) magától a hátsó kamerára vált, utána vissza.
- **Admin → 🎓 Tanult mozdulatok → „Tanítás YouTube-linkből”:** elég bemásolni egy táncos / oktató videó linkjét. A videó az admin oldalon szól, a böngésző a saját lapját rögzíti („Ez a lap” megosztása a lap hangjával – asztali Chrome / Edge). A képből MediaPipe ismeri fel a táncost, a hangból jön az ütem (ha nincs zene: a dal-adatbázisból, végső esetben a mozgás ismétlődéséből). Az ismétlődő nyolcasok a stílus könyvtárába kerülnek (a stílus a videó címéből, vagy kézzel).
- **Stílus-könyvtár:** a tanult mozdulatok stílusonként csoportosítva (szűrő), és **osztályozhatók (1–5 ★)**. Azonos stílusú dalnál a Dance Central-motor véletlenszerűen (dalonként állandóan) tesz be lépéseket a könyvtárból a versszakba és a hídba (magas aránynál a refrénbe is). Arány: stílusonként állítható, automatikus = kb. 35 %. A több csillagos gyakrabban jön, az 1–2 csillagos automatikusan nem kerül be (a szerkesztőben kézzel igen).
- **Értékelés a tánc végén:** a dal végén (és korai kilépéskor) 1–5 csillag a TV-n és a telefonon – mint eddig; a csillag most a játékos saját eredményei közé is bekerül.
- **Saját adatok regisztráció nélkül (⚙ → ⭐ Saját):** kedvencek (♡ a „Most szól” sávban; a Gyors dalok elején), eredményeim (pontszám, pontosság, csillag, szint, dátum, 🏆 legjobb), mentett lejátszási listák (💾 a lejátszási listánál, ▶ egyben indítható). Tárolás: a telefonon + Firebase `users/<22 karakteres titkos azonosító>` (listázni nem lehet). Másik telefonra: „Átvitel” link. „Adataim törlése” mindent töröl. Fotó soha nem kerül fel.
- **Biztonsági javítások:**
  - a TV csak valódi Firebase-címet fogad el egy telefonról (eddig bármilyen címre át lehetett állítani);
  - a telefonról jövő fotó csak beágyazott kép lehet, méretkorláttal;
  - a videócím-lekérés JSONP (idegen szkript futtatása) helyett sima lekéréssel megy;
  - a Firebase-relay (régi TV-k) titkos, 16 karakteres kulccsal megy (a QR-kódban van), így a 4 betűs kód ismeretében nem lehet belehallgatni (pl. a profilfotókba);
  - a service worker csak oldalbetöltésnél ad tartalék oldalt.
- **Hibajavítás:** kártyaváltáskor a régi és az új mozdulat neve nem csúszik egymásra.
- **Firebase-szabályok frissítése kell** (`firebase-rules.json`: új `users` ág, `movemeta.q`, titkos kulcsos relay) – konzol → Realtime Database → Rules → bemásolás → Publish.
- **Ismert, még nyitott kockázat:** az admin-ágakat (kizárás, koreográfia, nevek, arány) technikailag bárki írhatja, a PIN csak a felületet zárja. Valódi lezáráshoz Firebase-bejelentkezés (Anonymous/Google Auth) vagy adatbázis-titok kell.

## Új, letisztult felület – YouTube-kompatibilis elrendezés (2026. november 26.)
A „UX / UI Optimalizációs és YouTube-Kompatibilis Újratervezési Terv” alapján. **Egyetlen funkció sem került ki** – ami nem a fő úton kell, az a ⚙ Beállításokba vagy az admin PIN mögé költözött.
- **TV – tánc közben:** a YouTube-videó saját, rendes 16:9-es keretben bal oldalt (legalább 480×270, semmi nem takarja – a YouTube szabályai szerint), középen a 3D táncos a világító körön, jobbra 3 nagy Dance Central-kártya. Fent logó + „Dalcím • BPM” + pontszám; Szünet / Kilépés jobbra lent. A videó alatt a játékos kamera-doboza.
- **TV – nyitó képernyő:** azonnal a váró képernyő jön (nincs külön kezdőoldal): balra QR + 4 betűs kód, jobbra élő „Kamera-keret” (a telefon kamerájának pálcikaalakjai), lent a BELÉPÉS sáv csak a hang engedélyezéséhez (bármely gomb / kattintás is jó).
- **Nincs taps, nincs 24 mp-es várakozás:** dalválasztás után, ha a kamera fut, magától indul a beállás; ha a kamera látja a játékosokat 1,5 mp-ig, indul a 3-2-1 (legkésőbb 6 mp után mindenképp).
- **Telefon – egy képernyő:** fejléc (állapot + ⚙), kamera-kapszula (egy koppintás; ha a böngésző már engedélyezte, magától indul), YouTube-keresés / link, „Gyors dalok” kártyák (korábbi és népszerű dalok, egy koppintás → indul), 3 szint (**Könnyű / Közepes / Nehéz** = Junior / Haladó / Profi), „Most szól” sáv a gombokkal. A lejátszási lista csak akkor látszik, ha van benne valami.
- **Nincs 6 lépéses varázsló első indításkor:** alapprofil mentődik; a varázsló a ⚙ Beállítások → Profil alatt bármikor elérhető.
- **⚙ Beállítások:** profil, pontos nehézség és speciális módok (Kisgyerek, Senior, Torna, Profi), saját táncos, stílus, táncosok/csapat, gyakorlás/demó, toplista, korábbi és népszerű dalok listája, kamera-előnézet, TV váltása.
- **Fejlesztői eszközök (admin PIN-nel oldható fel a telefonon is):** koreográfia-motor, ms-szinkron és mikrofonos szinkron, újraelemzés, tanulás YouTube-videóból, TV-napló, YouTube API-kulcs, Firebase-cím, admin oldal.
- Neon színek: magenta `#EC4899`, cián `#06B6D4`, mély éjkék-fekete háttér. A YouTube-lejátszó `origin` paramétert kap.
- Még nincs kész a tervből: a fájl szétbontása `tv.html` / `phone.html` / `admin.html`-re, a dalok előre kiszámolt adatainak Firebase-gyorsítótára, a Kisgyerek mód COPPA-szigorítása (felhős fotó tiltása).

## Koreográfia – profi táncosok mozgásrögzítéséből (2026. október, 3. generáció)

- **Forrás:** az AIST++ (Google LLC, CC BY 4.0) 1408 profi felvétele, 10 stílus, 30 táncos. A `tools/export_aist_raw.py` (GitHub Actions: „AIST++ nyers export”) a nyers 3D-adatot az `aist-raw` ágra teszi, a `tools/pro_moves.py` ebből készíti a `data/pro_moves.json`-t.
- **Egész nyolcasok egyetlen profi előadásából** – nincs átlagolás, nincs 4 ütemes vágás, nincs kar-csillapítás; ütemenként 12 mintával, simán.
- **Válogatás:** a kar mozgása mintázatos-e (1/2/4 ütemenként ismétlődik – tánc, nem hadonászás), ütemre ül-e, álló helyzet (nincs padlómunka), kevés fordulás, körbezárható-e. Mind a 10 alaplépésből stílusonként a legjobb előadás (12-ből) a tanított mozdulat; a táncosok saját koreográfiáiból a legjobb nyolcasok a szabad tánc.
- **Dalszerkezet:** az intro és a kifutás **freestyle** (nem kell utánozni, nem pontozzuk, a képernyő visszaszámol a koreográfia kezdetéig); versszakban a háttértáncosok szabadon táncolnak; a **refrénben az egész csapat egyszerre ugyanazt táncolja**, erősebb fényekkel (REFRÉN jelzés).
- **Egy stílus egy dalon belül:** csak a dal stílusához illő profi táncosok mozdulatai (House-ra house, R&B-re LA hip-hop + street jazz, diszkóra waacking + locking; balett-jazz soha), az eredeti tempójuk közel a dalhoz – nincs lassú–gyors és stílusváltogatás. A 118–132 BPM-es pop house-táncot kap.
- **Műfaji tiltólista:** zenei stílusonként rögzítve, mely profi táncstílusok soha nem jöhetnek (pl. house-ra krump, breaking, locking, waacking; balett-jazz sehova) – és **dinamikusan** a visszajelzésekből: ha egy mozdulatra egy zenei stílusnál legalább kétszer jön „Nem illett a zenéhez”, ott kimarad; ha egy profi táncstílusra legalább 3 ilyen jelzés gyűlik (a jelzések 40%-a), az egész táncstílus kimarad annál a zenénél. A „Darabos / Túl nehéz” jelzések és a 4–5 csillagok a választási súlyt módosítják.
- **Értékelés:** a dal végén vagy korai kilépéskor (15 mp tánc után) kihagyható 1–5 csillagos értékelés a TV-n (egér / távirányító) és a telefonon is; 3 vagy kevesebb csillagnál gyors ok a felkínáltakból (több is jelölhető). Helyben és a közös adatbázis `ratings` ágában tároljuk (a `firebase-rules.json` kiegészült a `ratings` és a refrén-idők `chz` mezőjével – **újra kell publikálni** a Firebase-konzolon).
- **Graffiti-strigula és dupla pont:** minden 4-es ütem, amelyben a mozdulatok legalább felét eltalálod (legalább JÓ), egy festékszóró-vonást kap a hátsó falon (1-2-3-4); az ötödik áthúzza őket → csillag-konfetti a táncos körül egy ütemig, és a következő ütemben dupla pont. Elrontott ütemnél a számolás újraindul.
- **Késés-tűrés:** a pontozás 0–0,56 mp kamera- és hálózati késést kiegyenlít (telefonon gyakori). Profi szinten minden mozdulat kétszer jön (tanulható), kb. 14 különböző mozdulat dalonként.
- **Fotó → 3D vezető táncos:** a „Fotó a figurához” a fotón méri a bőrtónust (arc közepe) és a felső / alsó ruha színét; a vezető a legközelebbi bőrtónusú, azonos nemű figura lesz, a ruhája a fotó színeit kapja (`tools/avatar_skin.py` méri a figurák bőrtónusát). Felnőtteknél mindig az egységes minőségű VALID figurák táncolnak.
- **Kamera-őrszem a telefonon:** ha a mozgásfelismerő hibázni kezd (pl. a GPU-t elvette az arcfelismerés), magától újraindul CPU-n; ha a kamera megáll, újraindítja. Az arcfelismerés és a fotó-kivágás CPU-n fut.
- **Mikrofon:** zajszűrés, visszhangszűrés, automatikus erősítés és hangkiemelés kikapcsolva, a telefon Beállítás fülén ellenőrizve kiírva; iPhone-on tipp: Mikrofon mód → Széles spektrum. (A kihangosító módot a böngésző nem tudja átkapcsolni.)
- **Junior:** négy egyszerű, mintázatos mozdulat, amelyben a kar is dolgozik (kevés ugrás és helyváltoztatás), részenként tanítva (mindegyik kétszer), 130 BPM felett fél tempóban.
- **Kisgyerek:** új játékos mozdulatok – Pörgés jobbra–balra (refrén), Térdemelés karlendítéssel, Indián szökdelés, Körbefutás –, a régiek (Békaugrás, Y-M-C-A, Úszás…) mellett.
- **Indítás:** az eredmény-képernyőn (TV és telefon) a fő gomb a „▶ Indulás újra” (azonnal indul, nem kell visszalépni a dalhoz), mellette szintválasztó; a telefonon a kész- és az eredmény-képernyőn is ott a szintválasztó.
- **Ikonikus mozdulatok:** Haladó és Profi refrénben felismerhető, megnevezett mozdulatok – Moonwalk, Thriller zombi-lépés, Menetelés jobbra–balra, Forgás tapssal (Junior/Senior: Menetelés) –, a csapat együtt táncolja.
- **Nyugodt, folyékony kar:** a profi felvételeken a kar iránya a mozdulat átlagos karállásához képest csak ~70%-ban tér ki, és időben simított (nincs hadonászás, nincs remegés miatti csavarodás); a pontozás az így kapott mozgást várja. Nem-profi szinten kevesebb „karkörzés”.
- **Telefon – beállítás lépésről lépésre:** első indításkor végigvezet: TV-kapcsolat → kamera + mikrofon → ki táncol → nehézség → dal. A Beállítás fülön újraindítható. YouTube-API-kulcs és Firebase-cím nem kell (a „Haladó” részben megmaradt); cím szerinti kereséskor egy gomb megnyitja a YouTube-keresést, onnan a link a 📋 gombbal jön vissza.
- **Kiállás és belassulás:** a telefon mikrofonja a dal alatt folyamatosan figyel (hangerő + „ütősség”). Ha a zene hirtelen elhallgat (kiállás), a táncosok megállnak a pózukban, nincs pontozás, és amikor a zene visszajön, ütemre folytatják. Ha egy rész halkabb és kevésbé ütős (breakdown, belassulás), a következő nyolcas egy nyugodt mozdulat fél tempóban.
- **Refrén-felismerés élőben:** a telefon mikrofonja a dal alatt ~4×/mp hangerőt és kromagramot (melyik hangok szólnak) küld; a TV minden nyolcas 6. ütemén összeveti a refrén-mintával (a Deezer/iTunes előzene – ez legtöbbször a refrén – és a már felismert refrén-nyolcasok) és a hangerővel. Ha refrén szól, a következő nyolcas a refrén-koreográfia (és fordítva, ha a terv szerinti refrén mégsem az). A telefonon a **„🎤 Most a refrén szól!”** gombbal kézzel is jelölhető. A felismert refrén-időket a dalhoz mentjük (helyben és a közös adatbázisban) – legközelebb már a dal elejétől pontos a szerkezet.
- **Profi szint:** nehezebb, összetettebb – csak nagy mozgású nyolcasok, a legmintázatosabb profi szabad-tánc frázisok is tanított „kombóként”, nincs ismétlés (minden nyolcas új mozdulat), kb. másfélszer annyi különböző mozdulat. Minden szinten kimaradnak a túl kis mozgású nyolcasok (a vezető soha nem „álldogál”).
- A fénykör mindig a vezető táncos(ok) talpa alatt van.
- Kisgyerek szinten a megtervezett, vidám mozdulatok maradnak (lásd lent); `?designed` paraméterrel minden szinten a megtervezett motor, `?oldchoreo`-val a régi hurkos motor fut.

## Koreográfia – megtervezett, megnevezett mozdulatok (Kisgyerek szint, `?designed`)

A táncot egy saját 3D-s táncos-rig adja: a mozdulatokat koreográfus módjára írtuk le (hol a kéz, hol a láb, melyik ütemre üt), és a program ebből számolja a teljes test mozgását (láb-IK – a talp a talajon marad, kar-IK – a taps tényleg összeér).

- **~45 mozdulat stílusonként:** Lép-zár taps, Grapevine, Térd fel – taps, Csípőlökés, Karforgatás, Disco mutató, Travolta-mutató, Hustle, Stoppolás, Ököl az égbe, Tenyér az égbe, Hullámzó karok, Testhullám, Hip-hop two-step, Cabbage patch, Running man, Wop, Dougie, Whip – Nae Nae, Lasszó, Ütések előre, Popping karhullám, House jack, Shuffle T-step, Korcsolya, Dobbantás, Salsa, Merengue, Reggaeton rugó, Cumbia, Léggitár, Fejrázás, Rock ugrás, Y-M-C-A, Repülő, Úszás, Békaugrás, Csirketánc, Záró póz…
- **Stílus-groove:** a zene stílusa szerint a test folyamatosan dolgozik (hip-hop: mély rugó és mellkas; house: „jack”; latin: csípő; rock/metal: fej) – ettől tánc, nem tornagyakorlat.
- **Dalszerkezet, mint a Dance Centralban:** intro → versszak → emelés → **refrén** → 2. versszak → refrén → híd → refrén → záró póz. A refrén minden alkalommal pontosan ugyanaz a 4 mozdulat (a legikonikusabbak), így megtanulható. A kész-képernyő kiírja a refrén mozdulatait.
- **Szintek:** Kisgyerek (vidám mozdulatok), Junior (egyszerűbb, minden kétszer), Haladó (teljes rutin), Senior (ugrás és forgás nélkül, kisebb lépések), Profi (több mozdulat, forgások, erősebb groove), Torna (változatlan).
- A videóból tanult mozdulatok (Tanuló mód) az adott dal versszakába kerülnek. A korábbi, mozgásrögzítésből vágott hurkos koreográfia a `?oldchoreo` paraméterrel továbbra is elérhető; az AIST++ heti tanulása is fut tovább.

## Piktogramok nyilakkal (mint a Just Dance-ben)

Lent jobbról beúsznak a következő mozdulatok sziluett-képei, 2 ütemenként; akkor érnek a sárga célkeretbe, amikor a pózt fel kell venni. A nyilak színe testrészenként más: **narancs = jobb kéz, zöld = bal kéz, rózsaszín = jobb láb, kék = bal láb** – az edzőfigura kesztyűje és cipőtalpa is ilyen színű, így azonnal látszik, melyik kezed mozdul. A **nagy fehér nyíl** az oldalra haladást jelzi.

**Élethű mozgás:** minden táncszinten (Kisgyerek kivételével) valódi, mozgásrögzítéssel felvett táncosmozdulatok mennek – egyetlen táncos tényleges mozgása (nem átlag), nyolcadütemes 3D-kulcsokkal, és a dal tempójához legközelebbi tempóban felvett mozdulatok közül (gyors dalnál fél tempóban). A kézzel írt mozdulatok csak Kisgyerek szinten és latin/gyerekdalnál kapnak szerepet.

## Szintek

| Szint | Mit kapsz |
|---|---|
| **Kisgyerek** | Vidám mozdulatok (repülő, békaugrás, taps-dobbantás, úszás, YMCA), mindegyik 16 ütemig, fél tempó |
| **Junior** | Valódi táncosok egyszerű alaplépései (house, jazz, waacking, hip-hop…), egy mozdulat 32 ütemig |
| **Haladó** | Valódi táncosok alaplépései és kombinációi, a dal tempójához válogatva, egy mozdulat 32 ütemig |
| **Senior** | Kíméletes, ugrásmentes mozgás, fél tempó gyors daloknál |
| **Profi** | Profi táncosok koreográfiái az AIST++ adatbázisból – összetett, gyors (csak ezen a szinten) |
| **Torna** | Fitnesz edzés a zene ütemére: bemelegítés → gyakorlatok (guggolás, kitörés, csillagugrás, korcsolyázó ugrás…) ismétlésszámlálóval → levezető nyújtás |

A koreográfia **8 ütemes („egy nyolcas”) mozdulatokból** áll, ahogy a tánc- és fitnesz-oktatóvideókban: oldallépés tapssal, keresztlépés, two-step, salsa, merengue, cha-cha, reggaeton, disco-mutató, hustle, twist, léggitár, running man, shuffle, whip, vogue… Kisgyerek–Haladó szinten minden mozdulat 16 ütemig ismétlődik, Profin 16 ütemes kombinációk jönnek. A mozgás folyamatos (Hermite-interpoláció), a figura ütemre rugózik.

## Profi koreográfia – az AIST++ adatbázisból tanulva

A rendszer a **profi táncosok** mozgásából tanul: az [AIST++](https://google.github.io/aistplusplus_dataset) adatbázis (Google LLC, CC BY 4.0) 1408 profi táncfelvételt tartalmaz 3D-s mozgásadatokkal, 30 táncostól, 10 stílusban.

- `tools/learn_aist.py` minden felvételt szemből vetít, a zene tempója és a csípő rugózása alapján ütemekre vág, kiszűri a padlómunkát és a forgásokat, majd **stílusonként** megtanulja:
  - az **alaplépéseket** (stílusonként 10 alap-koreográfia, mindegyiket több táncos táncolja – ezek átlagából lesz a kanonikus mozdulat),
  - a **profi kombinációkat** (a táncosok saját koreográfiáiból).
- és a táncosok saját koreográfiáiból **egybefüggő, 32 ütemes profi koreográfiákat** (a táncos saját átmeneteivel és fordulásaival, egy rögzített közönség-iránnyal vetítve, nyolcadütemes 3D-kulcsokkal).
- Eredmény: `data/moves_aist.json` (kb. 190 mozdulat, ebből ~23 teljes koreográfia) – negyedütemenként egy kulcspóz, a játék szögrendszerében **és teljes 3D-s ízületi pozíciókkal** (17 ízület). A játék induláskor betölti, és a zene stílusához illő profi mozdulatok előnyt kapnak.

## Folyékony, profi koreográfia

- **Dalonként rögzített mozdulatkészlet és szerkezet** (Kisgyerek–Haladó): versszak A–B, **refrén C–D – mindig ugyanaz**, híd E; így megtanulható, mint egy valódi koreográfia. A balett-jazz mozdulatok táncdalokhoz nem kerülnek be.
- **Profi szinten** a dal gerince egy-egy profi táncos **teljes, 32 ütemes koreográfiája**: a „refrén” mindig ugyanaz a koreográfia (mint a Just Dance-ben, így megtanulható), Profin a versszakok is profi koreográfiák. A rendszer a dal tempójához legközelebbi tempóban felvett koreográfiákat választja, a stílus szerint.
- Ha egy stílushoz elég profi mozdulat van, a kézzel írt, egyszerűbb mozdulatok háttérbe szorulnak.

- A profi mozdulatok **varratmentesen ismétlődnek**: a tanulás a nyolcas végén mért eltérést az utolsó 3 ütemen simán eltünteti, így nincs ugrás 8 ütemenként.
- Minden pózt **egy közös csontvázra** igazítunk, így nem ugrál a figura mérete a különböző táncosok mozdulatai között.
- A mozdulatváltás **1,5 ütemes, szimmetrikus átúszás** (fél ütemmel a határ előtt kezd).
- A következő mozdulatot – és azt, hogy melyik ütemével indul – a rendszer úgy választja, hogy **a lehető legközelebb legyen az előző mozdulat végpózához**.

## Admin oldal (`index.html?admin`): jelzések, tanult mozdulatok, saját koreográfia

- **⚠️ Jelzések:** a játékosok értékelései – semmi nem tiltódik ki magától, te zárod ki kézzel (stílusonként vagy mindenhol).
- **🎓 Tanult mozdulatok:** amit a játék videókból tanult, pálcikaember-animációval; átnevezhető, kizárható, koreográfiába fűzhető.
  - **Tanulás feltöltött videóból:** táncvideó (MP4/MOV) feltöltése – a böngésző a zenéből méri az ütemet, MediaPipe-pal (full modell) felismeri a táncos
    3D mozgását, és az ismétlődő nyolcasokat új mozdulatként menti (Firebase `moves`, minden TV-n elérhető).
  - **YouTube-linkből:** telefon → További beállítások → „Tanulás YouTube-videóból”: a TV betölti és ütemet mér, a telefon kamerája a TV-t figyeli.
    (Szerveren – GitHub Actions – a YouTube letiltja a letöltést: „Sign in to confirm you’re not a bot”, ezért ez az ingyenes út.)
- **⚖️ Tanult mozdulatok aránya stílusonként:** csúszkával (0–100%) beállítható, hogy egy-egy zenei stílusnál a koreográfia alapmozdulatainak
  hány százaléka jöjjön a tanult mozdulatok közül (Firebase `learnmix`; „Automatikus” = a játék dönt). Az alapértelmezett (október 23-i) motorban érvényes.
- **🎬 Koreográfia-szerkesztő (idővonal a zenén):** fent a klip és egy pálcikaember, ami a ZENÉVEL EGYÜTT táncolja az éppen szóló nyolcast;
  alatta az idővonal – egy kocka = egy nyolcas (időponttal). Koppintás = kijelölés és odaugrás a zenében; a mozdulattárból „＋ Ide” (vagy ×4)
  a kijelölt nyolcasba; ▶ Meghallgatom, 🔁 a kijelölt nyolcas ismétlése, ⟲/⟳ 8 ütem. Az üresen hagyott nyolcasokban a játék automatikus
  koreográfiája megy. Az ütem (BPM, első ütem) a dal elemzéséből jön; ha csúszik, ± gombokkal vagy tappolással igazítható.
  A dal stílusához illő mozdulatok elöl (★). Mentés: Firebase `custom` (v2: nyolcasonként, BPM-mel és első ütemmel).
- Az admin oldalt **PIN-kód** védi (a forrásban csak a kód SHA-256 lenyomata van); a belépés az eszközön megmarad, „🔒 Kilépés” gombbal törölhető.

## Koreográfia-motor és háttértáncosok

- Alapértelmezés: az **október 23-i motor** (4 ütemes, mozgásrögzítésből vágott, ismételt mozdulatok). A telefonon átváltható: Eredeti profi / Profi + ikonikus.
- **Háttértáncosok** alapból kikapcsolva: csak a fő táncos (közelebbi kép, 2048 px textúra, gyorsabb). A telefonon bekapcsolható.

## Admin: mozdulat-visszajelzések (kézi kizárás)

- A dal végi 1–5 csillagos értékelés **semmit nem tilt ki magától** és nem is súlyoz – csak jelzés.
- Az admin oldalon (`index.html?admin`, a telefonon: További beállítások → Admin) látszik minden értékelt mozdulat:
  pálcikaember-animációval, átlagos csillaggal, az okokkal (nem illett a zenéhez, darabos, túl nehéz…) és stílusonkénti bontással.
- Te döntöd el: **kizárod egy stílusnál** (pl. csak House-on), **mindenhol**, vagy visszaengeded. A döntés a Firebase `moveban` ágába kerül, és minden TV követi
  (belépéskor és 10 percenként frissül). Ehhez a `firebase-rules.json` frissített változatát egyszer közzé kell tenni.

## Beállás a dal előtt – rögzített játékosszám (2026. október 27.)

- Indításkor a TV megkérdezi: **hányan táncoltok?** – a kamera látja, egyedül vagy ketten álltok-e be.
- A zene egy **mozdulatra** indul: egyedül **egy taps**, ketten **egy pacsi (high five)**. (Biztonsági út: a telefonon „▶ Indulás most – 1/2 játékos”, vagy 30 mp után magától.)
- A létszám **a dal végéig rögzül**: tánc közben nem vált 1 ↔ 2 játékos között. A telefon kamerája a rögzített játékos(oka)t **követi** –
  a játékosokat a mozgásuk folytonossága azonosítja (nem a képen elfoglalt helyük), így helycserénél sem keveredik az 1. és a 2. játékos,
  egyjátékos módban pedig a képbe belépő más ember nem számít.

## Élethűbb forgás, ugrás, profilos mozdulatok

- Forgásnál a talp a testtel együtt fordul – nem gabalyodik össze a láb.
- Ugrásnál nekifutás (guggolásba lendül), a levegőben az egész test felemelkedik, érkezéskor térdből fékez; a torna-ugrások magasabbak, behajlított térdes talajfogással.
- Az indián szökdelés valódi szökdelés (rövid levegőben töltött pillanattal).
- Új, **profilból** (oldalra fordulva) táncolt mozdulatok: **Oldalazás profilból** és a vicces **Egyiptomi séta** – néha bekerülnek a koreográfiába.
- A karok ritkábban szállnak a fej fölé, kevesebb a karkörzés, a csukló kevésbé fordul ki.

## Új alapértelmezett koreográfia-motor: „Dance Central” (2026. november 7.)
- **Forrás:** az AIST++ stílusonkénti **alaplépései** (valódi profi táncosok mozgásrögzítése, 237 nyolcas, 9 stílus: house, hip-hop, LA style, jazz, locking, waacking, popping, krump, breaking) – a dal stílusához tartozó táncosoké.
- **Csak követhető lépések:** megnevezett lábmunka (lép-zár, oldallépés, keresztlépés, térdemelés, rugózás, rúgás), ismétlődő minta, kevés ugrás, de mindig van lépés; krump és breaking csak Profin; a kar nyugodtabb (72%-os kitérés, simítva).
- **Dalszerkezet, mint a Dance Centralban:** bevezető = lép-zár tapssal; versszak = 2 alaplépés ×2; refrén előtt felvezetés + „Térd fel – taps”; **refrén = mindig ugyanazok a mozdulatok ×2** (köztük egy ikonikus: Menetelés, Moonwalk, Thriller…); híd = **lassú, ütemre forgás tapssal**; a végén taps és záró póz.
- Kisgyerek szinten a tervezett gyerekmozdulatok (taps, lassú pörgés, szökdelés); Torna változatlan.
- A régi motorok (okt. 23-i, eredeti profi, profi + ikonikus) a telefonon (További beállítások → Koreográfia-motor) továbbra is választhatók.
- Mérés (60 kép/mp): az alkar irányhibája 0°, a legnagyobb képkockánkénti elfordulás 23,5° (az okt. 23-i motornál 36°).

## Dance Central-kártyák 2. és lágyabb, élethűbb mozgás (2026. november 5. este)
- **Kártyák, mint a Dance Centralban:** a mozdulat neve a kártya FÖLÖTT; a kártyán a mozdulat két póza (innen → ide) egymás mellett, **fehér, valódi emberalakú sziluettként** – a fő 3D táncos modelljéből renderelve (matcap fehér anyag, ortografikus kamera, képkockánként legfeljebb egy kép, csak a látható kártyáké marad a memóriában); egyetlen kis fehér nyíl a fő mozgásnál. 3D nélkül (régi TV) rajzolt fehér sziluett ugyanebben az elrendezésben.
- **Lágy mozgás:** a végső pózon kritikusan csillapított rugó (másodrendű simítás) – a mozdulatok indulása és megállása lágy, nincs rántás (a legnagyobb képkockánkénti elfordulás 57° → 36°).
- **Lépkedés:** a táncos teljes hosszában lép jobbra-balra (korábban a középre húzás ±9 cm-re vágta a lépést, és a talp csúszott).
- **Forgás:** lassú, ütemre forduló pörgés – 3 ütem egy kör, a 4. ütemen taps (korábban 1,5–2 ütem); a „pattanós” mozdulatok (pl. Robot) nem egy képkockás rántások.

## Tiszta karmozgás és Dance Central-kártyák (2026. november 5.)
- **Nincs több kicsavart kéz:** a felkar csavarása most pontosan a valódi táncos könyökének hajlítási síkjából jön (korábban ±75°-ra vágtuk és sebességkorláttal fékeztük – az alkar átlagosan 15–34°-kal, gyakran 80–140°-kal máshová mutatott, mint a mozgásadatban). Mérés (60 kép/mp, 60 mp koreográfia): az alkar irányhibája **0°** (korábban átlag 26°, p90 79°).
- Az alkar a felkar keretét a legrövidebb hajlítással viszi tovább (párhuzamos eltolás) – nem pördül át; ha a könyök 150°-nál jobban hajlana, az alkar elöl fordul át, nem a vállon keresztül.
- A síkban rajzolt (régi, 2D-s) mozdulatok mélységet kaptak: minél jobban hajlik a könyök, annál inkább előre jön az alkar (pl. a „Robot” lefelé→felfelé fordulása elöl történik).
- **Kártyák:** tömör, világos sziluett a játékos színű izzó kontúrral, a kártyát kitölti (nem lóg ki), alatta a mozdulat **neve** nagy betűkkel; a mozgó végtag színnel kiemelve, vastagabb nyilak; nagy változásnál a kiinduló póz szaggatott körvonallal mögötte (honnan → hová).

## Folyékony, természetes mozgás (2026. október 27.)

- A könyök és a térd **zsanérízület**: csak a természetes irányba hajlik (0–150°), nem tud hátrafelé kicsavarodni, és nincs egy képkockás „átcsapás”
  (mérés 60 kép/mp-en egy teljes dalon: korábban 140°-os ugrások és hátrafelé hajló könyök, most legfeljebb ~15° képkockánként, hátrahajlás 0).
- A megtervezett mozdulatoknál a kar iránya simított és sebességkorlátozott, az „ütés”-mozdulatok rántás nélkül érnek célba;
  a forgásoknál a medence pontosan körbeér (nem csap vissza 250°-ot).
- Az ujjak lazán behajlítva (nem merev T-póz kéz).
- Egyenletes videó-óra: a TV-k darabosan frissülő YouTube-ideje nem „lökdösi” a tempót; lassú gépen a 3D felbontása fokozatosan csökken, hogy ne akadozzon.
- Amíg a 3D táncosok töltődnek, nem a fotós karikatúra ugrik be.
- **Újraelemzés tánc közben:** utána a dal ott folytatódik, ahol abbahagytátok; ha az elemzés nem sikerül, a „Kész” képernyő marad (nem a dalválasztás).

## 3D táncosok – mint a Dance Centralban

- A színpadon **három valódi 3D-s karakter** táncol (egy vezető és két háttértáncos), **minden dalnál más csapat** – a kész-képernyőn a 🔀 gombbal cserélhető.
- **Stúdió csapat (alap):** két igényes, VRoid-stílusú karakter – **Seed-san © VirtualCast, Inc.** és a **VRM1 Constraint Twist Sample © pixiv Inc.** (mindkettő VRM Public License 1.0, újraterjesztés és módosítás engedélyezett) –, a háttértáncosok minden dalnál más színű ruhában.
- **Vicces csapat:** [100Avatars](https://opensourceavatars.com) (Polygonal Mind), **CC0** – 23 stilizált figura. A kész-képernyőn a ⭐/😜 gombbal váltható, a 🔀 új csapatot / színeket sorsol.
- A karakterek a repó `avatars/` mappájában vannak (`tools/get_avatars.py` + GitHub Actions tölti le; a textúrák 1024 px-esek, az átlátszatlanok JPEG-ek).
- **Fókusz:** a felvett táncos vándorlását kiszűrjük, a táncosok a helyükön maradnak (a helyi lépések megmaradnak). **Kamera:** rögzített, nyugodt nagytotál – nincs vágás és nincs ütemre zoomolás. **Végtagok:** „lengés + csavarás” felbontás, mint a profi animációs rigekben – a felkar/comb a legrövidebb elfordulással követi az irányt, a csavarás külön, korlátozva (kar ±95°, láb ±40°) és simítva, így a váll és a könyök nem csavarodik ki. A vezető táncos a fénykörben marad (helyi lépések max. ~30 cm), a fénykör nyugodtan áll alatta.
- **Grafika:** filmes tónusleképezés (ACES), stúdió-környezeti fény (softboxok, színes ellenfények), 2048 px-es bőr- és ruhatextúra, normáltérkép (ráncok, varratok); a fénycsóvák a táncosok mögött.
- Gyenge eszközön (24 kép/mp alatt) automatikusan könnyített mód: csak a vezető táncos marad, kisebb felbontással.
- A mozgás a profi táncosok 3D-s mozgásrögzítése (AIST++), amit minden képkockában a karakter csontvázára vezetünk: törzs (medence és mellkas külön), fej, végtagok iránya **és** a könyök/térd hajlítási síkja, a talp a talajon; a haj és a ruha rugalmasan követi (VRM spring bone), a karakterek pislognak és a nézőre néznek.
- **A zenei klip továbbra is a táncosok mögött megy** – a 3D-s színpad átlátszó, csak fénykör, padlófény és fénycsóvák kerülnek a klip elé.
- Jobb oldalt **mozdulatkártyák** (mint a Dance Centralban): az aktuális mozdulat nagyban, ×N = hány nyolcas van még belőle, alatta a következő kettő; a nyilak színe kezenként/lábanként más. A pontozás nagy felirata (PERFECT / SZUPER / JÓ / HOPPÁ) a színpad előtt jelenik meg.
- Ha a böngésző nem tud WebGL-t, vagy a karakterek nem töltenek be, a rajzolt edzőfigura táncol. (`?coach2d` paraméterrel ki is kapcsolható.)

## Ti táncoltok a képernyőn – karikatúra-figura a fotótokból

- Az első indításkor (vagy a kész-képernyőn a **📸 Fotó a figurához** gombbal) a TV visszaszámol, a telefon lefotózza a játékosokat.
- A telefon a fotón **kivágja a játékosokat a háttérből** (MediaPipe szegmentálás) és megkeresi az ízületeiket, majd elküldi a TV-nek.
- A TV a fotóból **testrész-matricákat** készít (törzs, felkar, alkar+kéz, comb, lábszár+lábfej, fej), és ezeket a **profi táncosok 3D-s mozgására** feszíti: rövidüléssel, mélységi sorrendben (ami hátul van, a törzs mögé kerül), a fej karikatúrásan nagyobb.
- A figura a játékos **saját testarányait** kapja a fotóból. Két játékosnál két figura táncol egymás mellett, mindegyik a saját színével.
- A fotók a TV böngészőjében megmaradnak; a kész-képernyőn újrafotózhatók vagy törölhetők. Fotó nélkül egy rajzolt alapfigura táncol – pálcikaember sehol, a kis előnéző kártyákon és a játékos-paneleken sem (ott a játékos a saját karikatúrájaként, élőben mozog).
- **Kerek, folyékony mozgás:** Catmull–Rom interpoláció nyolcadütemes 3D-kulcsok között, 1,5 ütemes átúszás a mozdulatok határán, és időbeli simítás (kritikusan csillapított követés előre-kiértékeléssel, így nincs késés).

Fotó nélkül egy rajzolt, Just Dance-hangulatú edzőfigura táncol (árnyalt ruha, haj, cipő, ragyogó körvonal). A régi 3D-s „próbababa” figura az `?coach3d` paraméterrel még elérhető.
- Szintek az összetettség alapján: egyszerű alaplépések → Kisgyerek/Junior/Senior, összetett kombinációk → Haladó/Profi; ugrás és erős lábmunka nem kerül Senior szintre.
- Újratanítás: GitHub → Actions → „Profi mozdulatok tanulása (AIST++)” → Run workflow (letölti az adatbázist és frissíti a fájlt).

Stílusok megfeleltetése (AIST++ → játék): House → House, Deep House, Techno, EDM · Popping → Hip-hop, Techno, Trap, EDM · Locking → Disco/Funk, Hip-hop · Waacking → Disco/Funk, Pop · Krump → Trap, Hip-hop, Rock, Metal · Breaking, Middle hip-hop → Hip-hop / Rap · LA hip-hop → Hip-hop, Rap, R&B, Trap · Street jazz, Balett-jazz → Pop, R&B. A Latin stílushoz a kézzel írt mozdulatkönyvtár (salsa, merengue, cha-cha, reggaeton) adja a lépéseket.

## Stílusfelismerés és stílushoz igazított koreográfia

A stílus sorrendben ebből jön:
1. kifejezett kulcsszó a címben (pl. „deep house”, „techno”, „trap”, „reggaeton”, „baby shark”),
2. zene-adatbázis műfaja (iTunes + Deezer), a tempóval és a hangzással finomítva – pl. Dance/Electro: 112–121 BPM → Deep House, 122–129 → House, 130+ → Techno, 160+ → Drum & Bass; Hip-hop 125 BPM fölött → Trap; 1990 előtti pop → Retro,
3. az előzene saját hangelemzése (lábdob minden ütemen, felütéses lábcin, backbeat, dembow).

A kész-képernyőn látszik, honnan jött (pl. „zeneadatbázis: Dance, Electro, 124 BPM”), és egy gombbal átállítható.

**A koreográfia a stílushoz igazodik:** minden stílusnak saját mozdulat-súlytáblája van (pl. Deep House → House-alaplépések, nyugodtabb energia; Trap → Krump/Popping/LA hip-hop; Rock/Metal → Krump; Disco/Funk → Locking/Waacking; Latin → salsa, cha-cha, reggaeton). Ha egy szinten legalább 4 kifejezetten illő mozdulat van, csak az illő és a rokon stílusú mozdulatok kerülnek be; ha kevés, a szomszéd szintről pótol.

## Hang és lejátszás

Ha a böngésző (iPhone Safari, egyes TV-böngészők) nem engedi magától elindítani a videót, megjelenik a **„▶ Lejátszás indítása”** gomb – egy OK / koppintás, és megy tovább. Az **Indulás** gomb megnyomása eleve „feloldja” a lejátszót, így a visszaszámlálás után biztosan szól a zene.

A régi, telefon-mikrofonos mérés megmaradt opcionálisnak: **🎤 Szinkron telefon-mikrofonnal** (kész-képernyő, vagy a telefon távirányítóján „Mikrofonos szinkron”).

## Tanuló mód – mozdulatok videóból

1. Tölts be egy táncvideót (pl. FitLara Dance tutorialt), és elemeztesd, mint egy dalt.
2. A kész-képernyőn: **🎓 Tanulás ebből a videóból**.
3. Fordítsd a telefon kameráját a TV képernyőjére, hogy a táncos tetőtől talpig látszódjon.
4. A platform végignézi a videót, ütemre vágja a táncos mozdulatait, kiszűri az állást/magyarázást, és az **ismétlődő nyolcasokat** új mozdulatként menti, szinttel és stílussal együtt.
5. A tanult mozdulatok a koreográfiákban előnyt kapnak, és a globális adatbázison keresztül más játékosoknál is megjelennek.

A `firebase-rules.json` ehhez kiegészült a `moves` ággal – a Firebase Rules fülön újra kell publikálni.

## Mentett dalok és toplista

- Minden elemzett dal elmentődik a TV böngészőjében. A „Korábbi dalok” sorból (vagy a telefon „Mentett dalok” listájából) újraelemzés nélkül, azonnal indítható.
- A dalokhoz stílust lehet rendelni (Pop, Latin, Disco / Retro …). A toplista ez alapján is szűrhető.
- **Toplista – Ez a TV:** mindig működik, a helyben lejátszott dalokból.
- **Toplista – Világ / Ország:** globális adatbázis kell hozzá (ingyenes Firebase Realtime Database):
  1. console.firebase.google.com → új projekt.
  2. Build → Realtime Database → Create database (Europe-west1), „locked mode”.
  3. A **Rules** fülön cseréld le a tartalmat a `firebase-rules.json` fájléra → Publish.
  4. Másold ki az adatbázis címét (`https://…firebasedatabase.app`), és a telefonon a Távirányító → „Globális toplista beállítása” mezőbe írd be.
  
  A játék már a saját adatbázisunkat használja (`FIREBASE_URL` az `index.html`-ben), így minden játékosnál automatikusan működik, és a mások által már elemzett dalok is azonnal indíthatók.

## Tippek

- A telefont tedd a TV alá, kamerával a táncosok felé, kb. 2,5–3 m-re, hogy tetőtől talpig látszódjatok.
- Ha egy klipnél tiltott a beágyazás (gyakori a VEVO-klipeknél), próbálj egy másik feltöltést (pl. lyric video).
- Ha a figura csúszik a zenéhez képest, a **Szinkron finomhangolás** csúszkával igazíthatsz.
- **Demó zene nélkül:** metronómmal kipróbálható a kamera és a pontozás YouTube nélkül is.

## Élethű táncosok és játékos-felismerés

- **Fiatal, modern csapat (alapértelmezett):** 18 élethű, 20–30 év körüli figura a [VALID Avatar Library](https://github.com/google/valid-avatar-library)-ből (Google + University of Central Florida, MIT, `avatars/valid/LICENSE`), webre alakítva (`tools/valid_glb.py`: morph targetek nélkül, 2048 px JPEG textúra + 1024 px normáltérkép, ~3 MB/fő). A ruhájukat futásidőben divatos, élénk színekre festjük át (a textúrán a felső / alsó ruhadarab a csontsúlyok és a színek alapján, a bőr bármilyen tónusú érintetlen marad, az eredeti árnyékolás megmarad).
- **Ki táncol? (telefon → Beállítás):** Automatikus / Férfi / Nő / Fiú / Lány – a kézi választás felülírja az arcfelismerést (sötétben vagy messziről az téved). Automatikusan csak a közeli, nagy arcok számítanak (a háttérben futó videó arcai nem), és ha az arcból nem derül ki a nem, a váll/csípő arány dönt. Második játékos csak hasonló méretű alakból lesz (a TV-kép alakjai nem kapcsolnak két játékosra).
- **A vezető táncos a játékost másolja:** a telefon több mérésből (medián) becsüli a nemet és a kort (face-api); gyereknél (14 év alatt) gyerek-figura, 38 felett idősebb (Rocketbox), egyébként fiatal VALID figura azonos nemmel – és **a kamerán látott ruhaszíneket kapja** (felső + alsó). Ha a ruhaszín a dal előtt megváltozik, csak átöltöztetjük (ugyanaz a csapat).
- **Játékos-doboz:** a kamera képe csak fehér sziluett, mint a Dance Centralban (nem színes, nem vonja el a figyelmet). A YouTube-feliratok ki vannak kapcsolva, hogy ne takarják a táncosokat.
- **Élethű csapat (korábbi):** 21 realisztikus figura – nők, férfiak, gyerekek, party-, sport- és utcai ruhában – a [Microsoft Rocketbox Avatar Library](https://github.com/microsoft/Microsoft-Rocketbox)-ból (MIT, `avatars/rb/LICENSE`), webre alakítva (`tools/rocketbox_glb.py`). Dalonként más három; Kisgyerek szinten gyerekek. A gombbal választható még a Vicces (100Avatars) és a Stúdió (VRoid) csapat.
- **Ki táncol?** A telefon az arc alapján megbecsüli, hogy fiú/lány, gyerek/felnőtt táncol (face-api, a kép nem hagyja el a telefont), és a ruha színét is figyeli – a TV ehhez illő vezető táncost választ.
- **Pontozás:** ütemenként a mozgást is nézi (irány, sebesség, kiterjedés), nem csak a pózt; egy helyben állva nem jár pont.
- **Súgókártyák (Dance Central-logika):** egy mozdulat = egy kártya leíró névvel (pl. „Oldallépés · taps”), egyetlen kulcspóz, a mozgó végtag a saját színével kiemelve és nyíllal; ×N = hányszor ismétled még; alul 4 pont számolja az ütemet (1-2-3-4).
- **Követhető koreográfia:** a `tools/dc_moves.py` a valódi (AIST++) mozgásokból 4 ütemes, varratmentesen ismételhető hurkokat vág ki, kiszűri a padlómunkát, a mély guggolást (térdhajlítás-mérés a tartó lábon) és az előredőlést (a táncos nem „esik el”), és leíró nevet ad. Felépítő koreográfia (mint egy táncórán): előbb egy elem ×4, aztán a második, harmadik, negyedik, majd ezek összekötve kombinációként (A B C D), amely a dalban visszatér; a második felében két új elem (E, F) épül be. A hurkok simítva vannak, a túl gyors (kapkodó) karmozgás kiszűrve; a videóból tanult 3D mozdulat csak akkor kerül be, ha álló és ép a test. A 32 ütemes profi rutinok kikerültek.
- **Két játékos:** két vezető táncos elöl két körgyűrűn (cián és pink), mindkét oldalon a saját pontszám, kamera-doboz és kártyaoszlop.
- **Tanuló mód 3D-ben:** a telefon a TV-n futó (pl. YouTube-oktató) videó táncosáról térbeli pontokat is küld; a TV az ismétlődő nyolcasokból valódi 3D mozdulatot épít (átlagolás, simítás, hurokzárás), és elmenti a közös mozdulatkönyvtárba (a `firebase-rules.json` `moves` ága kiegészült a `j3` mezővel – újra kell publikálni).

## Régi TV-böngészők (LG webOS, Samsung, régebbi Android TV)

A régebbi TV-k böngészője (pl. LG webOS 5 és korábbi) nem ismeri a modern JavaScriptet. Ezeken az oldal magától átvált a **legacy.html**-re: ugyanaz a játék, régi böngészőre fordítva, a 3D-könyvtár és a PeerJS saját példányával (`vendor/`). Ha valamiért mégsem váltana, nyisd meg közvetlenül: https://zorits1.github.io/zk-dance-party/legacy.html

**Telefon–TV kapcsolat WebRTC nélkül:** az LG webOS böngészője nem tud WebRTC-t, ezért ott a telefon és a TV a projekt Firebase-adatbázisán keresztül beszélget (`relay/<TV-kód>` ág, az üzenetek feldolgozás után törlődnek). Ehhez a Firebase konzolban egyszer újra kell publikálni a szabályokat: **Realtime Database → Rules** → a tartalmat cseréld a `firebase-rules.json` fájléra → **Publish**.

A `legacy.html` generált fájl – ne szerkeszd; az `index.html` minden módosításakor a GitHub magától újraépíti (`tools/build_legacy.py`).

## Technika

- Egyetlen `index.html`, külön szerver nélkül.
- Kapcsolat a telefon és a TV között: WebRTC (PeerJS).
- Mozgásfelismerés a telefonon: MediaPipe Pose Landmarker, böngészőben futtatva.
- Dalfelismerés: iTunes Search API és Deezer API (JSONP), előzene-elemzés Web Audio API-val.
- Tempó- és ütemkeresés: spektrális fluxus, autokorreláció és fésűszűrő; ütemfázis a tapsokból (csuklótávolság-minimumok, körkörös átlag / regresszió).
- A koreográfia egy mozdulatkönyvtárból áll össze. Következő lépés: YouTube-táncvideókból tanult mozdulatok, ugyanebben a formátumban.

### 2026-11-26 este – Kisgyerek szint, indulás kattintás nélkül
- **Kisgyerek szint = saját mozdulatkészlet**: profi felvétel (hip-hop oldallépés, keresztlépés…) nem kerül bele, csak vidám gyerekmozdulatok (repülő, úszás, békaugrás, csirketánc, Y-M-C-A, indián szökdelés, pörgés, körbefutás…). A dal stílusa csak súlyoz. A versszak 2 és a híd is új mozdulatot kap.
- **A TV-n beállított szint megmarad**: eddig a telefon újracsatlakozáskor visszaírta a saját (pl. Profi) szintjét. Most a később választott szint nyer (TV vagy telefon), és a telefon profilja is átveszi.
- Telefonon a főoldali szintválasztóban ott a **Gyerek** gomb is.
- **Dalválasztás = indítás**: elemzés után 3 mp-es visszaszámlálással magától indul, telefon-kamera nélkül is (TV-n a könyvtárból választva is). Bármely gomb megállítja.

### 2026-11-27 – Egy kattintás a TV-n (legfeljebb), egylépéses tanítás videóból
- **Hangkapu a TV-n**: a böngésző csak egy érintés után enged hangot. Ha még nem volt érintés, a dal kiválasztásakor (a telefonról is) EGY nagy „▶ Nyomj egyszer OK-t” képernyő jön, és ez az egy érintés viszi tovább az elemzést és az indulást. Utána oldalbetöltésig nincs több kattintás. Végleg kikapcsolható: Edge → 🔒 → Engedélyek ehhez a webhelyhez → Média automatikus lejátszása: Engedélyezés (vagy a `tools/windows/Cut The Rug TV.bat` parancsikon).
- Új dalnál a mikrofonos ütemmérés már nem fut bele a letiltott hangba (ez akasztotta meg az első indítást), és utána nem marad fenn a „koppints” réteg.
- **Tanítás videóból – egy lépés** (admin → Tanítás, ill. telefon → Tanító mód): YouTube-link → „☁️ Tanítsd meg”. Vagy saját videó feltöltése. A lépések magától a stílus-könyvtárba kerülnek (kb. 10–30 perc).
  - A YouTube a felhőből nem enged letölteni, ezért a laptopon futó segéd (`tools/windows/cutrug-helper.ps1`, a „Cut The Rug TV” parancsikon indítja rejtve, magától frissül) tölti le (yt-dlp + Deno), és darabokban feltölti (Firebase `mocap/c_<id>_<k>`).
  - A felhő (`.github/workflows/learn-video.yml`, 5 percenként) a `tools/learn_worker.py`-jal dolgozza fel: zene-ütem (librosa), MediaPipe Pose „heavy” 3D-követés, táncos-követés több ember közt, vágásfelismerés, a csípő 3D útja a képből (oldalra lépés), nyolcasok az AIST++-szal azonos szűrővel → `moves/<id>`.
  - Állapot a sorban (`mocap_idx/q_<id>`): n=0 bpm=0 letöltésre vár · bpm=-3 a laptop tölti · bpm=-1 feltöltve · n=-1 feldolgozás · n>0 kész (lépésszám) · n=-2 hiba. A segéd élő jelzése: `mocap_idx/h_helper`.
- **2026-12-11 (P0-03) – megszűnt minden YouTube-letöltő és -felvevő tanítási út** (laptop-segéd, felhős yt-dlp-próba, lapfelvétel): a YouTube feltételei ezt nem engedik. Tanítás csak saját vagy engedélyezett, feltöltött videóból. Az alábbi két bekezdés történeti.
- **2026-11-27 este – tanítás lapfelvétellel (nincs szükség a laptop-segédre)**: a felhőből minden YouTube-út tiltott (yt-dlp, Invidious, Piped, cobalt – kipróbálva, `tools/yt_fetch.py`), a laptopon pedig a Windows letiltja a rejtett PowerShell-segédet. Ezért: a telefonról beküldött link a TV-n „▶ Megtanítom” sávként jelenik meg (adminban gomb); egy kattintás + a böngésző „Megosztás” engedélye → a lap nagyban lejátssza és felveszi a videót (csak a videó része, 480p + hang, webm), feltölti, és a felhő ugyanúgy 3D-ben feldolgozza (a feltöltést 30 kép/mp-es mp4-re kódolja át). Állapot: bpm=-4 felvétel folyik.
- **2026-11-27 este – Tanulás Manager (`?studio`, admin PIN)**: új tanítás (YouTube-link lapfelvétellel / saját videó), a tanítások állapota lépésenként (🎥 Felvétel → ☁️ Feltöltve → ⚙️ Felhő dolgozik → ✓ Kész / ✕ Hiba), „▶ Lépések átnézése”: a 3D figura egyenként eltáncolja a videóból tanult lépéseket; ★ osztályzat (movemeta q), ⛔ törlés / ↺ visszaállítás (moveban), 💾 átnevezés (movemeta n). Értesítés: a felhő kész tanításkor ntfy-értesítést küld (téma: `cutrug-683683966fb7`, rákoppintva a Managerbe visz `?studio&job=<id>`); nyitott Managerben felugró jelzés is. A felhő feltöltéskor 30 percig figyel, az időzítés 15 percenként (páratlan percben).
- **2026-11-27 késő este – rángatózás javítása**: mérés a felhőből tanult 16 lépésen: a mélység (előre-hátra) 2–3× jobban remegett, mint az AIST++ profi felvételeknél, és a végtaghossz ~7%-ot ingadozott. Javítás: (1) a játékban minden tanult lépés betöltéskor ciklikus kiugrásszűrést, Gauss-simítást (x,y enyhén, z erősen) és rögzített végtaghosszt kap (`smoothJ3`) – mérve: z-remegés −57%, végtaghossz-ingadozás 0,6%; (2) a felhőben (`learn_worker.clean`) képkockánként Hampel-szűrő, fázistorzítás nélküli Butterworth (x,y 6 Hz, z 2 Hz) és rögzített végtaghossz, a naplóban remegés-mérés; (3) a lapfelvétel régiókivágással (Region Capture) egyenletes 30 kép/mp-mel, vászonra rajzolás nélkül. `tools/learn_diag.py`: diagnosztika.
- **2026-11-27 éjjel – koreográfia-videók**: a felhasználó feltöltött (tánciskolai, 5 táncosos, telefonról képernyőfelvett) videóján mérve: (1) a követés 12-szer átugrott másik táncosra → új követés (`select_person`): egy táncos helye/mérete alapján képkockánként ugyanazt keressük, fél mp-es kiesést átvészel, váltásnál megszakítja a mozgást; (2) bal-jobb felcserélés javítása; (3) a törzsméretből becsült előre-hátra távolság zajos (hajdobás, előrehajlás) → snitten belül állandó távolság (oldalra lépés, ugrás megmarad); (4) koreográfia-mód: ha alig van ismétlődő alaplépés, guggolást, fordulást, hajdobást is elfogad, sorban, nem átfedő nyolcasokkal. Eredmény ugyanazon a videón: 0 → 3 lépés, táncosváltás 12 → 0. Hibánál a feltöltés megmarad („↻ Újrafeldolgozás”). A felhő minden pusholás után 5 óráig figyel (a GitHub-időzítő eddig egyszer sem indult el).

### 2026-12-03 – nagyobb táncos, látványos színpad, élő lábfej, önfenntartó tanulás
- **Elrendezés:** a YouTube-klip kisebb (a képernyő negyede, bal felül: 1080p-n pontosan 480×270), a táncos sokkal nagyobb (a színpad főszereplője). A YouTube előírásai: a lejátszó legalább 200×200 képpont (ajánlott 16:9-nél 480×270), semmi nem takarhatja, és látszania kell, amíg szól – a keret ezért sosem megy 356×200 alá, minden vászon alatta van. (`layoutSplit`)
- **Színpadi hátterek újraírva (BGFX):** nyolc díszlet – naplemente-rács, aréna (LED-fal + fejgépek), lézeralagút, diszkógömb, éjszakai város, sarki fény, stadion, hiperalagút. Ütemre lüktet, refrénnél vált és felpörög. 640×360-as vászon, kevés rajzművelet (gyenge TV-n is megy).
- **Táncosok:** élő lábfej (a talajon lapos, a felemelt láb lábujja lefelé nyúlik, a lábfej követi a comb kifordulását) és csukló; a ruha-átszínezés már nem hagy „festékfoltot” a nadrágon (a csípő alatti felső-színű folt csak akkor felső, ha összefügg a felsővel).
- **Gyors indítás a TV-n:** a váró képernyőn a korábbi + a legnépszerűbb dalok csempéi – egy kattintás / OK gomb = hang engedélyezve, dal betöltve, 3 mp múlva tánc (telefon nélkül is). (`renderQuickTV`, `loadPopTV`)
- **Tanítás videóból – újraírt felhős eljárás (`tools/learn_worker.py`, `tools/mocap_to_moves.py`):**
  - **több pont:** a 17 testpont mellett sarok, lábujj, kézfej (23 pont); a lábfej és a kézfej iránya negyedütemenként a lépés „k” sorainak végén utazik (12 egész szám) – régi kliens nem zavarodik meg tőle, Firebase-szabályt nem kellett módosítani;
  - **pontonkénti láthatóság-szűrés:** a takart / képből kilógó végtagot nem „találja ki” (ettől lettek az esetlen, nem-tánc mozdulatok – a régi eljárás beszélő fejekből is „tanult” lépést; mérve 8 nem-tánc videón: régi 8 hamis lépés, új 0);
  - a csípő magassága a **talajfogásból** (a kamera mozgása nem számít), ugrás a kép gyors emelkedéséből, oldalirány a lassú kameramozgás nélkül; túl kicsi alak (távoli totál) kimarad;
  - **automatikus osztályzat** (`movemeta/<id>.q`): ★4 = kiváló → a játék magától beteszi a táncokba (az „Eredeti profi” motorban is, kb. minden negyedik helyre); ★3 = jó (admin-aránynál jön); gyenge → nem mentjük. Újrafeldolgozásnál a videó régi lépései ★1-et kapnak. A régi eljárással tanult, nem értékelt felhős lépések a játékban nem jönnek, amíg az admin fel nem értékeli őket.
  - `tools/learn_synth_test.py`: gyors önellenőrzés videó nélkül (profi nyolcasból „felismerő-szerű” bemenet → vissza kell kapni lépésként); a felhős futás elején mindig lefut.
- **Lista tanítása (Tanulás Manager, `?studio`):** több YouTube-link (soronként) vagy egy lejátszási lista linkje → EGY „Megosztás” engedély → sorban lejátssza, felveszi, a háttérben feltölti (`cloudCaptureList`); a sorban váró videókra külön gomb. A Manager mutatja, hogy a felhő éppen figyel-e (`mocap_idx/h_cloud`).
- **Felhő:** az időzítő 5 percenként próbálkozik (a GitHub erősen ritkítja), a futás 5 óráig figyel az utolsó videó után, és ha az időkerete lejár, miközben még van munka, újraindítja önmagát.
- **Fejlesztői labor** (`tools/learn_lab.py`, `learn-diag.yml`, csak kézzel / fejlesztői ágon): nyers követési adatok mentése a `diag-out` ágra a helyi finomításhoz.

### 2026-12-05 – egyszerűbb kártyák, ritmuspont, állandó koreográfia, gyakorlás, kihívólink
- **Kártyasáv (jobb oldal):** a lépés neve már nem látszik a kártya fölött (`CARDNAME=false` – visszakapcsolható), egy nagyobb aktuális kártya és csak EGY következő; kevesebb zaj, nagyobb póz.
- **Ritmuspont (HitReg-minta):** a pózpontozás időeltolás-keresése (−0,16…+0,56 mp) most a legjobb eltolást is visszaadja; ebből a gördülő medián alapján „Késel ⏪ / Sietsz ⏩ / Ütemre! ✔” felirat a játékos doboza felett, az eredménynél „ritmus %” és egy tipp. A kamera/hálózat állandó késését a kalibráció már levonja.
- **Állandó koreográfia (`lockPlan`):** a dal terve az első összeállításkor elmentődik (`lib.plans` + Firebase `songs/<id>/plans/<kulcs>`), és onnantól minden lejátszásnál ugyanaz (korábban a tervező magja a mozdulatkészlet méretétől függött). A kulcs: szint, stílus, tempó, első ütem, hossz. **A Firebase-szabályokat újra kell publikálni** (`firebase-rules.json`: `songs/$id/plans`), különben a terv csak az eszközön marad.
- **Háttér-előkészítés (`bgPrep`):** a listára tett dalt a TV – ha épp nem játszik/elemez – felismeri (iTunes/Deezer), és elemzi a 30 mp-es előzenét (tempó, energia, stílus). Az első ütem és a hossz a lejátszáskor derül ki (a YouTube hangját jogi okból nem töltjük le).
- **Gyakorlás:** az eredménynél a 2 leggyengébb mozdulat neve + „Hibás részek gyakorlása” gomb (a meglévő lassított gyakorló móddal, csak ezekkel a mozdulatokkal).
- **Kihívólink:** `?ch=<videó>&cs=<pont>&cn=<név>` – a TV magától betölti a dalt, az eredménynél összeméri a pontot; az eredmény-kártyán „🔗 Kihívás küldése”. Ellenőrzött ranglista még nincs (ehhez szerveroldali ellenőrzés kell).
- **Hangtérkép (2026-12-05, `mapBuild` / `mapSave` / `mapSections` / `applyMap`):** a YouTube hangját nem töltjük le (a felhős letöltés blokkolt, és a YouTube feltételei is tiltják). Helyette a telefon mikrofonja (`run.aud`: energia, ütős rész, 12 hangmagasság-sáv) minden lejátszás végén másodpercenkénti térképet épít: `e` energia, `p` ütemsűrűség, `cs` ismétlődés (kroma-önhasonlóság). A térkép összeolvad az eddigivel (`lib.map`, Firebase `songs/<id>/map`), ezért lejátszásonként pontosabb és közös. Belőle: refrén-szakaszok (a nyolcas-rácsra igazítva → `analysis.chz` → `planFromChorus`), kiállások (előre betöltve a futás `brks` listájába → nincs pontozás), gyors/lassú részek (`analysis.mapSec`). A terv-kulcs tartalmazza a térkép pontosságát (az első 3 lejátszásig újratervez, utána rögzül). Szintetikus tesztdalon (intro, verze, 3 refrén, kiállás) a refrének és a kiállás ±1 mp-en belül megtalálva.

### 2026-12-05 – Tanulás Manager: lépéskönyvtár, admin-belépés, videó törlése a lépéseivel
- **Miért nem ment a mentés/törlés:** a Manager PIN-je csak a felületet oldja fel; a Firebase-írásokhoz (törlés, kizárás, osztályzat, átnevezés) admin e-mail-belépés kell – az eddig csak az `?admin` oldalon volt. Most a Manager tetején van egy belépő sor (`studioAuth`), állapotjelzéssel; írás előtt `needAdmin()` ellenőrzi, és érthető üzenetet ad.
- **📚 Lépéskönyvtár (`studioLib`):** minden lépés forrás szerint (🎥 videóból tanult · 📦 AIST++ · 🕺 Mixamo · ☁️ egyéb mentett) és stílus szerint, szűrhetően. A Mixamo (47) és az AIST++ lépések be vannak töltve a `PRO2` készletbe (`loadPro2`, a kulcsok egyeznek), a számlálók ezt mutatják.
- **Videó törlése a lépéseivel (`studioDelVideo`):** a videóból tanult lépések videónként csoportosítva; „🗑 Videó törlése a lépéseivel” egy kérésben törli a `moves/v<videó>*` bejegyzéseket + `movemeta` + `moveban` + a tanítási sort + a helyi gyorsítótárat. A beépített (AIST++, Mixamo) lépések nem törölhetők, csak kizárhatók: egészben, vagy stílusonként (a stílus-címkére kattintva `moveban/<id>/codes`).
- **Átsorolás stílusba:** `movemeta/<id>.st` (a `applyMeta` ráteszi a lépésre; a beépítetteknél `kód:5`, a tanultaknál `kód`). **A Firebase-szabályokat újra kell publikálni** (`movemeta/$id/st`).
- Mérés a beépített lépéseken: a stílus a táncműfaj szerint van súlyozva (pl. Krump → trap/rock/metal, House → house/deep house/edm/techno, Waacking/Locking → disco/funk/retro); a „pop”-ra túl sok, nem odaillő hozzárendelés a felhőből tanult lépéseknél lehet – ezek a könyvtárban átsorolhatók.
- **Manager telefonon (2026-12-05):** füles felépítés (➕ Új · ⏳ Folyamat · 📚 Könyvtár · 🎬 Átnézés · ⚙️ Egyéb), egyszerre egy szakasz; telefonon alsó „lap” (64 vh, átnézésnél 46 vh, hogy a 3D figura látszódjon fölötte), 44 px-es érintési célok, 16 px-es mezők (nincs iOS-nagyítás).
- **Mixamo – ami hiányzik:** a `mixamo/README.md` szerint csak az AIST++-műfajokra leképezhető táncok (hip hop, breakdance/uprock, locking, house, twerk) kerültek be (47 nyolcas); a latin, swing és szórakoztató animációk (Chicken Dance, Macarena, Gangnam…) és a belépő/kilépő mozdulatok (fejpörgés) nincsenek betöltve, és a játékban nincs „belépő / kilépő” szerep. Újrafeldolgozáshoz az FBX-fájlok kellenek.

## 2026-12-05 – Mixamo import bővítve (vicces, latin, swing/retro, breakdance belépő/kilépő)

- Új építő: `tools/mixamo_build.py` (`node mixamo/fk.mjs <fbx> <fk>` → `python3 tools/mixamo_build.py <fk>`). Engedékeny ablakolás (nincs AIST-szűrő), hurokba zárt nyolcasok; `role: intro|outro` egyszeri belépő/kilépő.
- Új csoportok: **gFN** vicces (Csirketánc, Macarena, Gangnam, Hokey Pokey, Thriller…), **gLT** latin (Salsa, Szamba), **gRT** retro/swing (Twist, Moonwalk, Swing), **gPW** power (belépő: Breakdance Ready; kilépő: fagyasztások, záró pózok, padlókombó).
- Játék: a vicces/latin/retro lépés csak akkor kerül egy dalba, ha a stílus-súlya ≥0,5 (nem szivárog komoly stílusba); `GENRE_BAN` kizárja házból/technóból/hip-hopból. Belépő = a tánc első nyolcasa, kilépő = az utolsó (`buildPro0` → `entryExit`, dalonként állandó, külön véletlen-sorozat, a `lockPlan` tárolja). Kisgyerek és Dance Central módban nincs.
- Lépéskönyvtár: a sorok mutatják a szerepet (▶ belépő / ⏹ kilépő / 😄 vicces / 💃 latin / 🕺 retro); minden lépés kizárható stílusonként is.
- Importjelentés: `data/mixamo_report.json` (fájlonként: bekerült-e, miért nem). Összesen +67 lépés, a régi feldolgozás 6 klipjét (Twerk, House, Locking, Snake, Tut, Uprock 1) nem duplikálja.

## 2026-12-05 – Láncolt nyolcasok + terv-feloldás visszajelzésre
- `tools/mixamo_build.py`: egy animáció MINDEN nyolcasa bekerül, időrendben, `nx` kapcsolattal (nem csak a legjobbak); több ablaknál nincs hurok-simítás, hogy a lánc folyamatos legyen. Játék: `loadPro2` összeköti az `nx`/`pv` láncot, a `fill` a lánc következő darabját játssza (ugyanaz a lejátszási út, mint a vágatlan profi szakaszoknál). Importjelentés: `data/mixamo_report.json`.
- Terv-verzió (`planPv`): 1–2 csillag + „Nem illett a zenéhez” vagy „Nem volt ütemre / refrén” → a dal `pv` értéke nő, a terv kulcsa `_p<n>` végződést kap, új véletlen magból új terv készül (a közben gyűlt hangtérképpel), és az lesz zárolva. A verzió a Firebase-tervek kulcsából is kiolvasható, így minden eszköz a legújabbat látja.

## 2026-12-05 – Biztonsági / terhelési audit: P0–P1 első lépések
- **NaN-javítás** (`scoreBeat`, `scoreFree`, `rangeOf`): a hiányos, null, NaN és végtelen ízületi minta kimarad a számításból (előző + aktuális minta is ellenőrzött); nem lehet NaN pontszám. Teszt: `tests/scoring.test.cjs` (a régi kódon 4 teszt elbukik).
- **Firebase-szabályok**: `users/$uid` és `mocap/$id` olvasása csak belépve (anonim token is elég). A kulcsok továbbra sem listázhatók. Szabályteszt: `tests/rules.test.mjs` (Firebase Emulator Suite; `firebase.json`), a GitHub Action `rules-test.yml` futtatja minden szabály-/index-módosításnál. **A módosított `firebase-rules.json`-t újra közzé kell tenni a Firebase Console → Realtime Database → Rules alatt.**
- Ismert korlát: a `users/$uid` kulcs egy 128 bites, linkkel megosztott titok (nem Firebase-fiókhoz kötött), a `songs/$id` alatti `plans`, a `moves`/`movemeta` új bejegyzés és a `relay` (token nélküli EventSource) a kliens mai működése miatt nyitott marad; tulajdonoshoz kötésük a regisztráció / szerveroldali pontszám (P1–P2) feladata.

## 2026-12-05 – Relay-forgalom csökkentése (audit P1/6)
- Telefon → TV pózküldés Firebase-relén át, DAL KÖZBEN: ~10 Hz (korábban ~16), a testpontok (sziluett) csak minden 3. csomagban, 2 tizedesre kerekítve; a pontozás szögei (`f`) minden csomagban. Becslés (13 pont, 1 játékos): ~5,0 → ~1,9 kB/s (≈ −63 %). A közvetlen WebRTC-csatorna változatlan (~16 Hz, teljes csomag).
- Teljes sűrűség marad: beállás (`tvInfo.lineup`), taps-szinkron (`tvInfo.sync`, új mező a TV állapotüzenetében), tanuló mód, és minden nem-dal állapot.
- TV: `pl.kp` csak akkor frissül, ha a csomag hozott testpontot.
- Nincs még megvalósítva: pontozás áthelyezése a telefonra (a telefonnak ismernie kellene a koreográfia időzítését és a dal óráját; külön, nagyobb feladat), és a valós hálózati mérés (staging).
- Relay-csomag tömörítése: a szögek tömbként (`fa`) mennek, kulcsnevek nélkül; a testpontok és az `a` csak minden 3. csomagban. TV oldalon `onPose` visszaállítja az `f` objektumot. Becslés: ~5,0 → ~1,3 kB/s játékosonként (≈ −74 %) Firebase-relén át, dal közben.
- **Telefonoldali pontozás – döntési megjegyzés:** a pontozás a TV koreográfia-referenciáját igényli (mozdulat-könyvtár + terv). Ha a TV küldi a referenciát, a megtakarítás kicsi (a referencia-idősor kb. akkora forgalom, mint a szögek); érdemi megtakarítás csak akkor van, ha a telefon maga tölti be a mozdulatkönyvtárat és csak a tervet (kb. 4 kB / dal) kapja. Ez nagyobb átalakítás (a telefonon is be kell tölteni a ~2–3 MB mozdulatadatot), valódi eszközön tesztelendő – ezért nincs még beépítve.

## 2026-12-05 – Fiók: regisztráció (e-mail-link / Google), becenév, hozzájárulások
- Kód: `ACCT…` / `acct*` függvények (index.html, a `window.fetch` felülírás előtt) + „Fiók” kártya a telefonon (`#c-acct`, `acctUI`). Külön munkamenet (`zk_acct`), nem keveredik az admin / névtelen tokennel.
- Belépés: e-mail-link (Firebase REST `sendOobCode` / `signInWithEmailLink`) és Google (Firebase Web SDK popup, gstatic CDN). Apple: nincs (Apple Developer-fiók kell) – később.
- Regisztráció: becenév (egyedi: `nicks/<kisbetűs>` = uid), 16+ megerősítés, szolgáltatási feltételek + szolgáltatási üzenetek (kötelező), hírlevél (külön, alapból kikapcsolt, bármikor visszavonható), fiók és adatok törlése. 16 év alatt nincs regisztráció (játék regisztráció nélkül).
- Adat: `accounts/<uid>` (csak a tulajdonos + admin olvassa; az e-mail a hírlevélhez itt van), szabályok és tesztek (`tests/rules.test.mjs`) hozzáadva.
- **Firebase-konzol (egyszeri):** Authentication → Sign-in method: „Email/Password” (és benne az „Email link” opció) + „Google” bekapcsolása; Authentication → Settings → Authorized domains: `zorits1.github.io`; majd a `firebase-rules.json` újraközzététele.
- Következő: ellenőrzött globális ranglista a fiókhoz kötve (szerveroldali pontszám).

## 2026-12-05 – Kezdőképernyő (TV, telefon nélkül) újrarendezve
- A csatlakozó-kártya kompakt (bal), a „Táncolj most” dallista széles, kétoszlopos, a címek teljesek (2 sorig törnek, nem „Majk…”); a panel belül görgethető, a lábléc (Toplista / Demó) nem lóg ki. Nyilas navigáció az oszlopszámhoz igazodik. Kis ablakban (<1100 px) egy oszlopba rendeződik. Fejetlen Chrome képernyőképpel ellenőrizve (1846×901, 1280×720).

## 2026-12-05 – hibajavítások (TV)
- A YouTube-beágyazás cím- és „Megtekintés itt” sávja nem kattintható (érintésre váró állapotban).
- Ismert hosszú mentett dalnál nincs előlejátszás → nem ragad be a „Mentett elemzés betöltése…”.
- A háttérfolyamatok szövegei nem látszanak (csak „Dal előkészítése…”), a mikrofon-sáv rejtve.
- Főoldali „👤 Belépés” gomb + ablak (ugyanaz a fiók-felület, mint a telefonon).
- Mozgás: a vízszintes csípő-elmozdulás tompítva/korlátozva, a törzs oldaldőlése csökkentve (poseRot). Valódi eszközön ellenőrizendő.
- Fiók: a „Regisztráció befejezése” duplikált ID miatt a rejtett jelölőnégyzeteket olvasta – javítva (saját elemek).
- Főoldali Belépés gomb: belépve nem nyit ablakot (csak a nevet mutatja); kezelés a telefon profiljában.

## 2026-12-05 – stílus-felismerés, tánclépés-kategorizálás, nyitóoldal
- **Stílus-felismerés**: „alternative/indie” többé nem jelent automatikusan Rockot (indie pop, alternative dance → Pop/EDM); „rap” csak szóként; Rock&Roll/oldies → Retro; ABBA/Boney M/Bee Gees → Disco; hangelemzésből Rock csak magas biztonsággal. `tests/style.test.cjs` – 36 dalos benchmark (CI-ben is fut).
- **Tánclépések újrakategorizálása**: `node tools/retag_moves.mjs` → `data/move_tags.json` (stílus-címkék + intenzitás-osztály: nyugodt/közepes/heves a mozdulat amplitúdója, ugrása, helyváltoztatása alapján) + `data/style_benchmark.md` (stílusonként: hány mozdulat érhető el, hibásan besorolt = heves mozdulat nyugodt stílusban / nyugodt heves stílusban). Betöltéskor a `loadPro2` felülírja az `st` címkét; `r2StyleW` a nem illő intenzitást ×0,6-ra veszi.
- **Nyitóoldal (TV)**: nincs dallista és nincs belépés; QR + leírás + könnyű 2D bemutató animáció (`#promo`). A belépés a telefonon van (Fiók kártya).
- Kamera: ha a játékos kilóg a keretből, halvány „Nem látlak jól – menj távolabb” (váró + játékos-panel). Eltávolítva: „Élő zene-szinkron”, „fotód alapján öltözött”, „Felismertem…” feliratok. Kamerás külső (fotó, ruhaszín, haj/bőr) alapból kikapcsolva (localStorage zk_lookauto=1 visszakapcsolja); csak a gyerek-felismerés marad: gyerek → kisgyerek táncos.
- A „REFRÉN” jelzés és a „Hangtérkép frissítve” üzenet nem jelenik meg.
- **Nyitóoldal újratervezve**: jobb oldalon cím („Táncolj úgy, mint a profik.”), rövid leírás, 32 mp-es bemutatóvideó (`promo.mp4`, 2,9 MB, valódi Mixamo breakdance-mozgásrögzítés 3D táncosokon – `tools/promo_render/`), jellemző-címkék; bal oldalon QR + 3 lépés.
- Bemutatóvideó újra: élethű figurák (fiú breakdance-szel és zárókombóval, lány hip-hop, gyerek kutyát kerget), a táncos nem lóg ki a képből. Új, természetesebb szöveg. Demó gomb törölve. Emojik eltávolítva a felületről (csak ★ ♥ ✓ ✕ ▶ és hasonló egyszerű jelek maradtak; a beállítások gomb egyszerű menü-ikon).
- Nyitóoldal: teljes képes bemutatóvideó jobbról (élethű táncosok, a fiú kéz/fej nem süllyed a padlóba; 3–4 éves kislány cicával), bal oldalt cím, leírás, címkék és a csatlakozó QR áttetsző kártyán.
- Bemutatóvideó saját zenével (Cut The Rug intro, 31,5 mp, AAC a videóban): némán indul, az első kattintás / OK után szól, csak a váró képernyőn; dal közben szünetel.
- Bemutató: a kislány ütemre táncol (121 BPM): rugózik, karlendít, cicával körbeforog jobbra-balra, két lépés balra, két lépés jobbra, a végén integet.
- Bemutató: a kislány egy helyben, a korongján táncol ütemre (ringás, taps, kezek fel, forgás); a cica körbe sétál körülötte, a végén megsimogatja, a cica elmegy, ő integet.
- Nyitóoldal: visszaállítva a korábbi (QR bal, kártya jobb) elrendezés és szöveg; a dallista helyén a bemutatóvideó (középre komponálva), emoji és Demó nélkül.
- Nyitóoldal: a cím, leírás és címkék vissza a videó köré; a videó keret nélkül, a háttérbe olvadva. Megnyitáskor hanggal próbál indulni; ha a böngésző nem engedi, „Hang bekapcsolása” gomb + bármely érintés/OK bekapcsolja.
- **Letisztítás**: a TV nyitóoldalán nincs Toplista gomb. A telefonon az adminos/fejlesztői funkciók (tanítás videóból, Tanító mód, kamerás/fotós figura, saját 3D avatar, mozgás-motor váltó, csapat típusa, stílus felülírása, demó zene nélkül, fotó lépés a varázslóban) csak admin PIN-nel feloldva látszanak (`.adm` osztály + `body.isadmin`). A PIN-kártya is csak `&dev=1` (vagy `?admin`) linkkel jelenik meg.
- Nyitóoldal: a bemutató zenéje a „Hang kikapcsolása / bekapcsolása” gombbal bármikor leállítható (a választás megmarad); más lapra váltáskor vagy bezáráskor leáll.
- Nyitóoldal: új szöveg (rivaldafény, Cut The Rug királya), nagyobb logó a háttérbe olvadva, nagyobb videó fekete háttérrel „screen” keveréssel (nem látszik az összemosás), grafikus címkék egy sorban, hang ki/be ikon a jobb felső jelzők mellett, az érdekesség-sáv elrejtve. Szöveg kijelölése letiltva (beviteli mezők kivételével).
- Zeneklip-szűrő: új (még nem elemzett) videó csak akkor kerül be, ha zene – cím/csatorna jelei (Official Video, remix, mix, live, lyric, VEVO, „– Topic”…) vagy hasonlóság alapú találat az iTunes / Deezer / MusicBrainz adatbázisban (nem kell pontos egyezés). Hálózati hiba esetén nem tilt; admin mindent betölthet. Nyitóoldali szöveg: „…a telefonod figyel, a TV-n te vagy a sztár.”
- Nyitóoldal: a csatlakozó kártya kisebb és tömörebb, a GitHub-link nélkül (a QR-kód és a 4 betűs kód elég).
- Nyitóoldal: a csatlakozó rész keret nélkül, a háttéren lebeg.
- Nyitóoldal telefonon (ha a TV-oldalt telefonon nyitják meg): logó, cím, leírás, videó, címkék, és a TV-kód beírása (Csatlakozás → telefonos távirányító). Átlátszó hátterű logó (logo-t.png) – iOS-en sem látszik fekete doboz.
- **Jogi oldal** (`legal.html`, magyar + angol, a böngésző nyelve szerint, váltható): Impresszum (az üzemeltető, az e-mail-cím és a licenc-lista KÉPKÉNT van beágyazva – `legal-img/`, `tools/legal_img.py` gyártja –, hogy levélgyűjtő botok ne találják meg szövegként), Felhasználási feltételek, Adatkezelési tájékoztató (GDPR), Hiba jelentése (e-mail, eszközadattal), Készítők és licencek (AIST++ CC BY 4.0, Rocketbox, 100Avatars, Mixamo, three.js…). Linkek: regisztrációs jelölőnégyzet, telefon → Beállítások → Segítség, TV nyitóoldal alja.
- **Videóból tanulás**: a GitHub Action automatikus indítása (időzítő, feltöltés) kikapcsolva – csak kézzel, adminként indítható.
- **Feltételek elfogadása regisztrációkor**: a „felhasználási feltételek / adatkezelési tájékoztató” jelölőnégyzet csak akkor pipálható, ha a felhasználó a játékon belüli ablakban megnyitotta őket és az „Elolvastam és elfogadom” gombot megnyomta. A fiók `v` mezője az elfogadott feltétel-változat (TERMS_V = 20261206), `svc` az elfogadás ideje (szabálymódosítás nem kell).
- **Forráskód-védelem (előkészítve)**: `tools/build_protected.mjs` – az index.html és a legacy.html programkódját összezavarja (javascript-obfuscator: globális és helyi nevek átnevezése, szövegek kódolt tömbbe; vezérlésfolyam-lapítás nincs, hogy a tánc ne lassuljon), a dist/ mappába. Próba: TV, telefon, admin, stúdió, régi TV – hibátlan, ugyanúgy működik. `.github/workflows/protected-build.yml` – kézzel indítható; közzétesz, ha a Pages forrása „GitHub Actions”. LICENSE: minden jog fenntartva; a feltételekben visszafejtési tilalom. Élesítés: tároló privátra + Pages forrás átállítása (vagy Cloudflare Pages).

### 2026-12-06 – Mobil promóvideó
- `promo-m-<md5>.mp4`: 640x360, ~1,5 MB (az asztali 1280x720, ~5 MB). A `#promo` videó `data-src` / `data-msrc` alapján választ (max-width:760px vagy max-height:500px → kicsi). Adattakarékos módban (Save-Data / 2G) nem tölt videót, csak az állókép látszik; a hanggomb ekkor tölti be.

### 2026-12-06 – Angol nyelv
- Nyelv: magyar böngészőnél magyar, minden másnál angol. Felülírás: `?lang=en` / `?lang=hu`, a TV bal alsó sarkában és a telefon Beállítások → Segítség alatt az „English / Magyar” váltó (localStorage `zk_lang`, a legal.html ugyanezt használja).
- Működés: a forráskód magyar marad. Angolnál az `i18n-en.js` szótárral egy fordítóréteg cseréli a megjelenő szövegeket: DOM-szövegek, title/placeholder/aria-label, vászonra rajzolt feliratok (fillText), alert/confirm/prompt. `{x}` = változó rész (szám, név); a „ · ”-tal összefűzött és a csupa nagybetűs szövegeket részenként fordítja. Dátum- és országnevek a nyelvhez igazodnak.
- Új szöveg fordítása: `data/i18n/en.json`-ba (magyar → angol), majd `node tools/i18n_build.mjs`. Hiányzók keresése: `node tools/i18n_extract.mjs index.html /tmp/s.json` (acorn, acorn-walk, parse5).
- Az admin / Tanuló stúdió szövegei egy része magyar maradt (csak az üzemeltető látja).
- Javítva: a legacy.html építése 12-05 óta hibára futott (a fő szkriptnek kell az utolsónak lennie a </body> előtt) – a nyitóoldal-igazító szkript a fő szkript elé került.

### 2026-12-06 – Telefonos pontozás
- **Mikor:** a Firebase-relén át kapcsolódó TV-knél (nincs WebRTC, pl. LG webOS) automatikus; közvetlen (WebRTC) kapcsolatnál a TV pontoz, mint eddig (ott nincs Firebase-forgalom). Próbára kényszeríthető: TV-n `?pscore=1` (vagy localStorage `zk_pscore`=1).
- **Hogyan:** a TV a dal elején (és minden koreográfia-változáskor: refrén, nyugodt rész, szintváltás) átküldi a koreográfia receptjét (`psch`: szakaszok + kulcspózok, ~18 KB/dal, változáskor ~1,5 KB), és 3 mp-enként egy órajelet (`vc`: videóidő + TV-idő + órakülönbség). A telefon a saját, a felvétel pillanatával időbélyegzett mintáiból ugyanazzal a `poseAt` / `scoreBeat` / `scoreFree` kóddal értékel, és ütemenként csak az eredményt küldi (`js`: [játékos, ütemidő, típus, hiba/energia, késés]). A pont, kombó, vonások, ritmus a TV-n számolódik tovább (`judgeApply`), a szint tűrésével.
- **Tartalék:** ha a telefon 8 mp-ig nem küld eredményt (pl. régi, gyorsítótárazott változat), a TV visszavált a saját pontozására (`psoff`). A régi telefonok (`hello` `ps` nélkül) a régi módon mennek.
- **Mérés (tests/browser):** relén a telefon → TV forgalom dal közben 993 → 197 bájt/mp, az üzenetek száma kb. harmadára esett; a telefonon visszaépített edzőmozgás legfeljebb 0,12°-ban tér el; a telefonos és a TV-s hibaérték átlagosan 0,3–0,8 ponttal tér el (határok: 16/26/40). Futtatás: `python3 tests/browser/phone_scoring.py [késés] [hálózati késés] direct [mp] [good|bad] [rebuild|nojs]`, `python3 tests/browser/relay_traffic.py`.

### 2026-12-06 – Koreográfia-szerkesztő külön oldalon
- Cím: `index.html?editor` (dal közvetlenül: `?editor&v=<YouTube-azonosító>`). Csak admin-PIN-nel nyílik; a mentéshez Firebase admin-belépés kell (a fejlécben jelzi, és ott be is lehet lépni). Az admin „Koreográfia-szerkesztő” fülén is van rá gomb (a régi fül megmaradt).
- Asztali elrendezés: klip (YouTube-beágyazás, semmit nem tölt le) + a zenére táncoló előnézet + vezérlés; teljes szélességű idővonal (egy kocka = egy nyolcas); mozdulattár élő előnézetekkel, a dal stílusához illők elöl.
- Billentyűk: Szóköz lejátszás · ←/→ nyolcas (Shift: tartomány) · Enter a kiválasztott mozdulat a kijelöltbe · Delete automatikusra · Ctrl+C/V · Ctrl+Z/Y · L ismétlés · T tappolás · Ctrl+S mentés · / keresés.
- Adat: ugyanaz, mint eddig (`custom/<videó>` = {v:2, seq, bpm, t0}); az előnézet a TV-vel egyezően egy nyolcasba a mozdulat első 8 ütemét teszi (a 4 üteműt kétszer).
- Teszt: `python3 tests/browser/editor.py` (szimulált YouTube-lejátszóval).

### 2026-12-06 – Takarítás (a telefon menüje egyszerűsítve)
- Kivéve a kódból: a teszt-sáv (TV + telefon egy eszközön), a TV toplista-képernyője és a telefon „Toplista a TV-n” kártyája (helyette: Slágerlista a főképernyőn), a Beállítások „Táncosok” és „Stílus” kártyája, a kettős nehézség-választó (a nehézség csak dalválasztás után, a „Most szól” kártyán állítható: Kisgyerek · Junior · Haladó · Senior · Profi · Torna).
- A mozgás alapja az élethű (új) forgásadat; a stílus automatikusan felismert, felülírása a Tanuló stúdióban (admin).

### 2026-12-06 – Használati statisztika
- **Gyűjtés** (`ZS` az index.html-ben): látogatásonként egy névtelen rekord a Firebase-ben: `stats/s/<UTC-nap>/<véletlen 12 kar.>` – TV/telefon, becsült ország (időzónából, különben a böngésző nyelvéből), nyelvek, eszköztípus, helyi óra/nap, aktív (látható) idő, funkciók számlálói (`ZS.ev('név')`), elindított/végigtáncolt dalok, legjobb pont, honnan jött. Nincs IP, név, fiók- vagy készülék-azonosító, nincs süti / localStorage hozzá. Írás 30 mp-enként és az oldal elhagyásakor, hitelesítés nélkül (nem hoz létre névtelen fiókot). Teszt/admin forgalom: `t:1`.
- **Szabály** (firebase-rules.json `stats`): bárki írhatja a saját rekordját (titkos kulccsal, szigorú mezőellenőrzéssel), olvasni és törölni csak admin. Tesztek: tests/rules.test.mjs. **Élesítés:** a Firebase-konzolban a Realtime Database → Rules alá be kell másolni a frissített firebase-rules.json-t (Publish).
- **Megtekintés:** `index.html?stats` (admin PIN + Firebase admin-belépés; az admin oldalon „Statisztika ↗”). Időszak, TV/telefon, teszt-forgalom szűrő; CSV-export; 13 hónapnál régebbi adatok törlése.
- **Új funkció mérése:** a funkció kódjában `ZS.ev('rovid_nev')` (a–z, 0–9, _ – max. 24 karakter), a statisztika-oldal `FN` táblájában magyar felirat.
- Jogi oldal (legal.html) adatkezelési táblázata kiegészítve (HU/EN), megőrzés: 13 hónap.

### 2026-12-06 – Statisztika bővítése: visszatérő látogató, IP-alapú ország, minden gomb
- **Visszatérő látogató – csak hozzájárulással:** első látogatáskor egy kis kérdés (telefonon alul, TV-n bal alul): „Segíts jobbá tenni a játékot” – Rendben / Nem. Igen esetén véletlen azonosító a készüléken (`zk_vid`), látogatásszám (`zk_vn`), első / előző nap → a rekordba: `v, n, fs, dl, ok`. Visszavonás: telefon Beállítások → Segítség → „Névtelen statisztika”, TV: lent „Statisztika” (törli az azonosítót).
- **Ország IP alapján:** country.is, tartalék GeoJS (ingyenes, kulcs nélkül); csak a kétbetűs kód kerül tárolásra (`cs:'ip'`), hiba esetén időzónából (`cs:'tz'`).
- **Minden gomb és beállítás mérése:** automatikus (`ui_<gombnév>`): saját id › parancs › tároló + érték; a dinamikus listák elemei `__elem`. A statisztika-oldal a felületből építi a teljes gomblistát, és megmutatja a soha nem használtakat is (telefon és TV külön; a beállításoknál a beállításokat megnyitók arányában is).
- Statisztika-oldal új részei: egyedi / visszatérő látogató, hozzájárulási arány, hányadik látogatás, mennyi idő után jöttek vissza, heti megtartás.
- **Élesítés:** a frissített firebase-rules.json-t újra be kell másolni a Firebase-konzolba (Rules → Publish).

### 2026-12-06 – Pontozás: mozdulatlan játékos nem kap pontot
- Hiba: freestyle-ütemekben a teljesen mozdulatlan (ülő) játékos a kamera 2–3°-os remegéséből is PERFECT-et kapott; a telefonos pontozás (30 minta/mp) még többet adott, mert a mozgás a minták számával nőtt.
- Javítás (`binF`, `rangeOf`, `stillGuard`, `scoreFree`, `freeRate` a fájl elején): a mozgást 0,1 mp-es átlagokból mérjük (mintasűrűségtől független), a 0,1 mp alatti 10°-nál kisebb változás holtsáv (kamerazaj), a mozgás-kiterjedés a 10–90. percentilis közötti tartomány (egy kiugró kamerahiba nem mozgás), a mozdulatlanság-szűrő a játékos oldalán ízületenként 6° zajt levon, és már 45°-os edzői mozgásnál is figyel (lépés lógó karral).
- Freestyle-határok: PERFECT ≥420, JÓ ≥250, OK ≥140 (a szint tűrésével osztva) – a TV és a telefon ugyanazt a `freeRate`-et használja.
- Szimuláció (6 szint, 30 minta/mp): ülő és álló játékos minden szinten 0%; jó táncos 96–100%; csak karral (ülve) helyes 77–100%; rossz mozdulat 20–52%; félgőzzel 0–4%; hadonászás 1–13%. Regressziós tesztek: `tests/scoring.test.cjs` (mozdulatlan 3/6/9° zajjal 16 és 30 minta/mp-nél HOPPÁ; lendületes tánc PERFECT).

### 2026-12-06 – Kamerás doboz: csak ritmus-tipp
- A játékos kamerás dobozában már nem jelenik meg a PERFECT / JÓ / HOPPÁ (az a nagy képernyő közepén van), csak a ritmus-tipp: „Késel”, „Sietsz”, „Ütemre!” – nagyobb, dőlt betűvel a doboz közepén. A régi felirat a `BOXPOP=true` kapcsolóval visszahozható.

### 2026-12-06 – Indítás: 5 mp beállás, aztán mozdulat; feliratok a figurák alatt
- Dal indításakor (ha él a telefonkamera): a figurák alatt megjelenik a dal címe, és 5 mp jut a beállásra (a TV számolja, hányan vagytok; kettőnél azonnal két vezető táncos, háttértáncosok nélkül).
- Utána mozdulat indít: egyedül **mindkét kéz a fej fölé** (~0,3 mp), ketten **pacsi a fejetek fölött vagy mellett**. Ezután 3-2-1, majd START! és indul a zene. Biztonsági út: a telefonon „Indulás most”, vagy 40 mp után magától.
- A régi automatikus indítás (1,5 mp látás után / taps) megmaradt, `LINEUP_AUTO=true` visszakapcsolja.
- Javítva: tömörített (Firebase-relé) csomagoknál a pacsi-felismerés a régebbi kulcspontot nézte – most a legfrissebbet (`kpB`).
- A beállás, a visszaszámlálás, a START! és a FREESTYLE! felirat graffiti-stílusú (mint a nagy PERFECT-felirat), és a figurák **talpa alá** kerül – a 3D-s kamerából számolt talpmagasság alapján (`V3D.footY`, `figBase()`), így nem takarja a táncosokat. Freestyle alatt az értékelés a FREESTYLE! mellett, kisebben jelenik meg. A régi feliratok: `CD_OLD`, `FREE_OLD`, `drawLineupBox`.
- Tesztekhez: a `__zk.fakeReady` YouTube nélkül ál-lejátszót ad, így a teljes indítási folyamat böngészőben szimulálható.

### 2026-12-06 – Telefonhívás / megszakítás után
- Kettős (teszt) módban a hívás megállítja a TV-keret zenéjét, és a böngésző csak koppintásra indítja újra (vagy némán megy tovább) – eddig ezt a telefon-nézetből nem lehetett látni, ezért állt a figura is. Most a TV-keret jelez a keretnek: a TV-kép magától előre jön egy sárga „A zene megállt – koppints a TV-képre” felirattal, és egy koppintás után visszaáll a telefon-nézet.
- A lap újra láthatóvá válásakor (hívás vége) a TV azonnal megpróbálja folytatni a dalt.
- Javítva: a dal közben kért SZÜNET-et az önjavító újraindítás 3 mp után felülírta (a zene magától továbbment) – most a kért szünet megmarad, amíg nem folytatod (`run.userPause`).

### 2026-12-06 – Haladó szint: kicsavart kar, kitolt mellkas
- Mérés (`V3D.anat()`, renderelt 3D figurán, 3 stílus × 150 mp, haladó szint): a könyök hajlása és a felkar csavarása ütközött (a 17 pontos felvételből a felkar saját tengely körüli csavarása nem mérhető) – hiphopnál a képkockák 4,5%-ában „hátrafelé tört” a könyök; a felkar 70°-ig a test síkja mögé ment (kitárt kar → előretolt mellkas hatás); a felső mellkas 17°-ig hátrahajlott.
- Javítás (`anatFix`, a pont- és a forgás-alapú úton is): a felső mellkas legfeljebb 10°-ot hajolhat hátra; a felkar legfeljebb 30°-kal (lelógó karnál 55°-kal) mehet a test síkja mögé; a felkart a saját tengelye körül úgy fordítjuk, hogy a könyök a valódi hajlás irányába törjön – a kéz és a könyök helye nem változik, a javítás simítva (~0,25 mp, legfeljebb 240°/mp) követi a célt, így nem rándul.
- Eredmény: hátrafelé törő könyök hiphopnál 67 → 9 képkocka, popnál 12 → 4; 55°-nál jobban hátra álló kar 25 → 0; 11°-nál jobban hátrahajló mellkas 12 → 0. Kikapcsolás teszthez: `V3D.noFix=true`.

### 2026-12-06 – Heti slágerlisták (országonként top 20 + Global)
- `tools/charts_build.mjs` + `.github/workflows/charts.yml` (hétfő hajnal, kézzel is indítható): ~54 országra lekéri a YouTube hivatalos „legnépszerűbb zene” listáját (`videos.list`, `chart=mostPopular`, `videoCategoryId=10`; országonként 1 kvótaegység, összesen ~55/futás), szűri (beágyazható, nyilvános, nem korhatáros, a régióban játszható, 1,5–10 perc), és a `data/charts/<CC>.json`, `GLOBAL.json`, `index.json` fájlokba írja. A Global az országlisták helyezéseiből számolt összesítés. Sikertelen országnál a régi fájl marad.
- Kell hozzá egy GitHub-titok: **`YT_API_KEY`** (Google Cloud → YouTube Data API v3 → API-kulcs; korlátozd a YouTube Data API-ra). Nélküle a futás csak figyelmeztet, a kártya a telefonon rejtve marad.
- Telefon, Dalok fül: „Slágerlista” kártya – alapból a saját ország (IP alapján, a felhasználó saját választása `zk_cc` előbb számít, tartalék: időzóna/nyelv), mellette „Világ”, a többi ország a legördülőből. Ha a saját ország nincs a listában, a Világ jön. A játék a JSON-t olvassa, élő YouTube-kvótát nem használ.
- Teszt: `node tests/charts.test.mjs` (szűrés, időtartam, régiókorlát, Global-összesítés). Későbbi lehetőség: a listák tükrözése YouTube-lejátszási listába (írás: ~50 egység/elem, csak a változásokat érdemes írni; OAuth kell).

### 2026-12-06 – Zene feltérképezése (admin) és koreó-állapotjelzők
- **Admin: Tanulás Manager (`?studio`) → „Zenetérkép” fül.** A gép végighallgatja a sorba állított dalokat (YouTube-linkek / lejátszási lista, egy toplista vagy „Mind az 50+ toplista”): a YouTube lejátszó szól, a böngésző a **lap hangját** veszi (egyszeri „Megosztás” engedély a lista végéig; „Ez a lap” + „Lap hangja”), és dalonként elkészíti a teljes hangtérképet – ugyanazzal a `mapBuild`-del, mint a telefon mikrofonja játék közben (energia, ütősség, ismétlődés → refrén, kiállás, gyors / lassú rész), a tempót (24 mp-es részletből), az energiát és a stílust. Mentés: `lib` + Firebase `songs/<id>` (`map.n = 5`); új dalnál a szabály `plays=1, dancers=1` mezőt kér (a „népszerű” lista ezért csak a ≥2 táncosú dalokat mutatja). **Firebase-szabály nem változott.**
- A YouTube hangját nem töltjük le és nem tároljuk, csak a kiszámolt térkép marad meg. Hirdetés: ha a lejátszó hossza eltér a dalétól (±1,5 mp), az a rész nem számít, a rendszer kivárja (a hirdetést kihagyni nem lehet – YouTube-szabály; Premium-bejelentkezéssel nincs). A lapnak elöl kell maradnia, a gép ne aludjon el; valós időben megy (egy dal = a hossza; 20 dal kb. 1–1,5 óra).
- A koreográfia a térképből a **refrén** (`analysis.chz` → dalforma) és a **kiállás** (`brks`: nincs pontozás, a táncosok megállnak) szerint áll össze – ez már korábban is bekötött volt; a gyors / lassú rész szerinti finomítás még nincs bekötve.
- **Állapotjelzők** dalsoronként (telefon: Slágerlista, keresés, korábbi dalok, kedvenc kártyák): „Optimalizált koreó” (`songs/<id>/map/n` ≥ 5: a gép végighallgatta, vagy sokszor játszották), „Finomhangolás alatt” (n = 1–4: a térkép a lejátszásokból épül), „Profi táncostól” (van admin / saját felvételű koreográfia: `custom/<id>`).
- **Telefon:** a „Gyors dalok” kártya új neve „Kedvenc és korábban játszott dalok” (kedvencek (♥) elöl, utána a korábban játszottak; a népszerű dalok nem keverednek bele).
- Tesztek: `tests/browser/station.py` (szintetikus dal a valódi térképépítőn át: refrén / kiállás / 120 BPM), `tests/browser/station_run.py` (teljes futás hamis lejátszóval és hamis lap-hanggal, hirdetéssel az elején; ~50 mp).

### Hirdetés-kihagyó (Zenetérkép, admin)
`tools/zk-skip-ad.user.js` – Tampermonkey-szkript a saját böngészőben: a YouTube beágyazott lejátszójában megnyomja a "Hirdetés kihagyása" gombot, amint megjelenik. A játék kódja nem tud az idegen eredetű iframe-be belenyúlni, ezért kell böngészőoldali szkript. Nem kihagyható hirdetésnél a Zenetérkép vár (3 percnél hosszabbnál a dal a sor végére kerül).

### 2026-12-06 – Lassú TV (webOS, Mali-G52), 2. játékos csatlakozása, Profi pontozás
- **Teljesítmény-lépcső** (`PERF`, `zk_perf`): ha tánc közben a kép tartósan 26 kép/mp alatt marad (8 mp-es mérés), a játék lépcsőnként könnyít – már az aktuális táncban: 1) háttértáncosok nélkül, 2) álló háttér és színpad (a 2D háttér dalonként egyszer rajzolódik, a 3D fénycsóvák kikapcsolnak), 3) legkisebb felbontás. Az első lépésnél a TV kiírja: „A TV teljesítményéhez igazítjuk a játékot – a következő tánc már optimalizálva indul.” A szint megmarad a következő táncra; ha a kép tartósan gyors (≥55 kép/mp), egyet visszalép. Minden lépés bekerül a telefon TV-naplójába.
- **Foltos ruha TV-n:** a 3D kamera közelvágása 0,1 → 1 m (a kamera ≥4 m-re áll). A TV-GPU-k 16 bites mélységpufferén a ruha és alatta a test „összeverekedett” (z-fighting), ettől volt foltos a nadrág.
- **2. játékos tánc közben:** ha a dal egy játékosra rögzült, a telefon egy hasonló méretű, oldalt álló második alakot ~1,5 mp folyamatos látás után 2. játékosként küld; a TV 2,5 mp után kettőre vált („Csatlakozott a 2. játékos…”). A kicsi (háttérben látszó) alakok nem számítanak. Dal előtt a 2. játékos méretküszöbe 60% → 50%.
- **Profi pontozás:** tűrés 0,95 → 1,2; ugrós / helyváltoztató mozdulatnál további +15%.
- **Hiba:** `topCC is not defined` (értékelés küldésekor) – az ország most a mentett / IP-alapú országkód.

### 2026-12-06 (2) – Bemutató keretben, visszajelzések, kettős képernyő
- **Nyitóoldali bemutató keretben:** nincs lágy szél és negatív margó, így semmit nem takar alul-felül; a videó állóképe már a betöltés előtt háttérként ott van (a TV-n az 5 MB-os videó ~10 mp-ig tölt, addig nem lehet üres hely).
- **Ritmus-tipp:** a „Késel / Sietsz” csak ≥4 mp folyamatos késés után jelenik meg, két jelzés között legalább 25 mp telik el, és a sziluett-doboz ALATT áll (nem a sziluetten).
- **Értékelő feliratok:** JÓ → „ÜGYES VAGY!”; a HOPPÁ nem jelenik meg, csak 4 egymás utáni tévesztés után egyszer (6 mp-es szünettel): „MAJDNEM!”.
- **Ketten játszva:** kisebb instrukciós kártya (a cím alatt, a színpadon kívül), a 3D kamera távolabbról néz (47°), így a táncosok nem lógnak ki a színpadból.

### 2026-12-06 (3) – Játékosnevek, rang, 2. játékos kinézete
- **Nevek:** a telefon profiljában új „A neved” mező; a TV és a telefon a valódi nevet mutatja („1. játékos” helyett).
- **2. játékos:** beálláskor a játék megáll, amíg a telefonon nevet nem választanak/írnak be; ha menet közben csatlakozik, az eredménynél kéri a nevet. A név ékezettel és szóközzel is jó.
- **Rang:** a pálya- és a karrier-rang a nevekhez kötött (kisbetűs kulcs), így a második dal után sem nullázódik; az eredmény a karrierrangot mutatja, ranglépéskor „RANGUGRÁS” és értesítés a telefonra.
- **Session:** minden játékos külön pontozva, „SESSION ÁLLÁS” sor; a pontok a globális (karrier) pontokhoz adódnak. Fontos: ez a TV böngészőjének helyi tárolója (`zk_career`), nincs felhős mentés.
- **2. játékos kinézete:** a második táncos a 2. játékos adataiból (nem, kor, ruha) áll össze, nem az elsőt tükrözi.

### 2026-12-06 (4) – Nyitóoldal jobb oszlopa
- Cím két sorban: „Táncolj a kedvenc dalodra” / „Profi koreográfiával.” (kötőjel nélkül), közvetlenül a felső jelzők alatt.
- Cím, bemutató és címkesor azonos szélességű egység: a videó jobb széle pontosan a Világranglista címke jobb széléig ér; alacsony képernyőn az egész oszlop keskenyedik (16:9 marad).
- **Párosított képernyő:** nincs bemutató videó; középen a logó, az üzenet és mindig az 1-2-3-4 lépéssor (az első dal után sem tűnik el).

### 2026-12-06 (5) – Eredmény ketten, ki kicsoda
- Az eredményen nincs „Gyakorold: …” lépésnév-sor (pontatlan volt); a „Hibás részek gyakorlása” gomb marad.
- Ketten: a két eredménykártya egymás mellett, a „SESSION ÁLLÁS” alattuk.
- Ki kicsoda: a hely (bal/jobb) nem azonosít – tükrözött kamerával meg is fordult. Most a telefon a profil „Ki táncol” (nem/kor) és a 2. játékos megadott neme/kora alapján, arcbecsléssel dönti el, melyik alak a telefon gazdája (beálláskor / dal előtt, tánc közben soha). Ha azonos nemű a két játékos, marad a hely szerinti; ilyenkor a telefonon „⇄ Felcserélődtünk – csere”.
- A TV ketten a pontszám mellé és a beállás ikonjaihoz is kiírja a neveket.

### 2026-12-06 (6) – Két játékos tánc közben
- Egy sorban, azonos méretű két doboz: 1. játékos bal oldalt a klip alatt, 2. játékos jobb oldalt a kártyák alatt.
- A név a doboz fölött graffitis betűvel (Sedgwick Ave Display), a pontszám a dobozban arany színátmenettel; a kamera-sziluett a dobozba vágva (nem lóg ki).
- Nagyobb táncosok (közelebbi 3D kamera), kisebb instrukciós kártyák és kicsit kisebb klip (a YouTube minimuma megmarad).

### 2026-12-06 (7) – Kész-képernyő: Játékosok
- A „Táncosok” helyén „Játékosok”: csak a két játékos, keret nélkül – név (graffitis betű, a játékos színében) és annak a 3D táncosnak az arca, aki a parketten képviseli. A 2. játékos akkor jelenik meg, ha a telefonon kiválasztották. Háttértáncos és profilfotós figura itt nem látszik.

### 2026-12-06 (8) – Két játékos doboza, finomítva
- Kisebb doboz; a dal pontszáma jobb oldalt arany színnel, pontszerzéskor felpörög az új összegig.
- Pontszerzéskor bal felül zöld „+N” (1,5 mp alatt eltűnik, új pontnál azonnal cserélődik), és a doboz csak ekkor villan (nem az ütemre).
- A név középre igazítva a doboz fölött, erősebb körvonallal; a kamera-sziluett halvány.

### 2026-12-06 (9) – Két játékos: teljes színpad, értékelés játékosonként, cím
- Ketten a 3D vászon a teljes képernyő (eddig a klip és a kártyák közötti sáv volt – ez vágta le a korongokat); nagyobb, lejjebb álló táncosok.
- A pontdobozok lejjebb; az értékelés („ÜGYES VAGY!”, „MAJDNEM!”…) játékosonként a saját doboza alatt, graffiti-grafikával, kisebben; középen nincs közös felirat.
- Szünet / Kilépés ketten jobbra fent.
- Dal indulásakor a cím graffitiként fent (~4 mp), utána a sima cím + a nehézségi szint sárgával (tempó nélkül).

### 2026-12-06 (10) – Két játékos, finomítás
- Álló, hosszúkás pontdoboz; a dal pontszáma kisebben jobb felül, a „+N” bal felül; a sziluett a játékos saját alakjára nagyítva, kicsit erősebben.
- Ritkább feliratok: dicséret (PERFECT, ÜGYES VAGY…) csak 2 egymás utáni találat után, játékosonként legalább 2,6 mp szünettel; a szélső feliratok nem lógnak ki a képből.
- Ketten a táncosok a klip és a kártyák közötti sáv közepére igazodnak (képernyőmérettől függően, nem ütköznek a klippel).
- A beálláskor nincs középen graffitis cím.

### 2026-12-06 (11) – Eredménykártyák, főcím
- Az eredménykártyák gombjai a kártya alján, egy sorban – két játékosnál egy vonalban; a ritmus-tipp a közös sorok után, így a sorok is egy vonalban vannak.
- „Kihívás küldése” egyelőre szürke, nem aktív – egy játékosnál is látszik.
- Főcím: „TÁNCOLJ A KEDVENC DALODRA / PROFI KOREOGRÁFIÁVAL” – nagybetűs, dőlt display-betű, pont nélkül.

### 2026-12-06 (12) – Egyedül is az egységes elrendezés
- Egy játékosnál is ugyanaz, mint ketten: bal oldalt álló doboz (név fölötte graffitivel, pont jobb felül, „+N” bal felül, sziluett), az értékelés a doboz alatt, Szünet / Kilépés jobbra fent, ugyanakkora kártyák és klip, a 3D színpad a teljes képernyő. A jobb felső „pts” kapszula megszűnt.

### 2026-12-07 (1) – Gyorsabban induló nyitóoldali videó
- A TV-s bemutatóvideó 5 MB-ról 2,7 MB-ra csökkent (960×540, kb. 600 kb/s, a minőség alig változik), így lassabb hálón is hamarabb elindul.
- A böngésző már az oldal betöltésekor elkezdi letölteni (`preload`), nem csak akkor, amikor a lejátszó elem sorra kerül. Telefonon a korábbi kis változat marad.

### 2026-12-07 (2) – Teljesítmény: előbb a háttér és a parkett áll meg; karok és mellkas javítása
- **Új könnyítési sorrend** (a játék a lassú képet mérve lépked, és a következő táncot már a megtalált szinttel indítja): 1. álló háttér és álló parkett (a háttér egyszer rajzolódik, a padlókör és a fény nem lüktet, nincs fénycsóva), 2. kisebb felbontás, 3. csak a háttértáncosok elhagyása – az a játékélményből a legtöbbet elvenné, ezért utolsó. TV-böngészőkön (webOS, Tizen, Android TV) az 1. szinttel indul.
- Az álló háttér mindig ugyanazt a szép állóképet kapja (nem a lüktetés véletlen pillanatát), és refrénváltásnál újrarajzolódik.
- **Mellkas:** 20° fölött lágyan visszavesszük az előre-görnyedést (Senior szinten korábban ütemenként 40–58°-ig hajolt; mérés: legrosszabb −58° → −26°).
- **Könyök:** mozdulatváltáskor a könyök már nem törik hátra (a legrosszabb mért −73° → −14°), mert nagy eltérésnél gyorsabban zár a csavarás-korrekció.
- Mérőeszköz: `scripts`-szerű teszt a `__zk.gstep` + `V3D.anat()` hívásokkal (Senior/Junior/Haladó, lassú dal).

### 2026-12-07 – kötelező regisztráció a telefonon
- A telefonon nincs vendég mód: a játék (és a TV-hez csatlakozás, `hello`) csak teljes, megerősített fiókkal indul. Teljes képernyős belépő: e-mail-link (a link megnyitása igazolja az e-mail-címet) vagy Google, majd becenév, teljes név (számlázáshoz), ország, születési év (16+), feltételek.
- A belépés a telefonon megmarad (a frissítő token a `zk_acct`-ban), kilépésig nem kell újra belépni. A már belépett, de hiányos profilú fiókok a hiányzó adatokat kérik be.
- Gyerekek (Kisgyerek mód) a szülő fiókjával táncolnak; 16 év alatt nincs saját fiók.
- `firebase-rules.json`: `accounts/<uid>` kötelező mezői: `name`, `cc`, `by` is. **A szabályokat újra be kell másolni a Firebase-konzolba** (Realtime Database → Rules).
### 2026-12-07 – záró koreó freestyle nélkül
- A dal végén (és a belépő/kilépő cserénél) már nincs freestyle: a záró nyolcasok a refrén mozdulataiból épülnek (összetettebb, a korábbi koreóhoz illő, pontozott), Kisgyereknél a „Záró póz” zár. A kilépő fagyasztás/freestyle csere kikapcsolva. Mérés: mind az 5 szinten az utolsó 4 szakasz `free=0`.
### 2026-12-07 – élő kezek, törzs-korlát
- **Kezek:** az ujjak állása már nem egyetlen fix, behajlított („pohárfogó”) póz: a kéz sebességétől függően nyílt (gyors mozdulat) ↔ laza (lassú), apró hullámzással (`V3D.fingerAnim`, minden VRM-figurán, 30 ujjcsont).
- **Törzs:** a mellkas oldaldőlése (max ~22°) és a csípőhöz képesti csavarása (max ~45°) fölött a fölös rész 70%-át visszavesszük (`V3D.torsoK`). Mérés (Senior, a `V3D.anat()` új `cl`/`cy` mezőivel): oldaldőlés max 31° → 24°, csavarás max 58° → 48°.
### 2026-12-07 – vendég oldala, pontdoboz, visszakapcsolás
- **Vendég (2. játékos) oldala:** a telefon elküldi, melyik játékos áll a kamera képén jobbra/balra; a TV ezt 0,8 mp-es állandóság után veszi át (dal közben nem vált), így a táncos oda kerül a színpadon és a pontdobozban is, ahová először állt.
- **Pontdoboz:** a sárga összpontszám kisebb és a doboz szélességéhez igazodik (6 jegyű pontnál sem érnek össze a számok), a zöld „+N” felvillanás mérete nem változott.
- **Teljesítmény – visszakapcsolás:** ha 3×8 mp-ig 50 kép/mp fölött megy, a játék visszakapcsol (előbb a parkett, aztán az animált háttér); ha újra lassul, 3 percig nem próbálja újra.
- **Háttér-optimalizálás:** a nagy radiális fény és az alapszínátmenet egyszer rajzolódik offscreen vászonra, utána csak másolódik; az animált háttér ~24 kép/mp. Ha az álló háttérre váltás után a kép 35%-nál jobban gyorsul, az addigi háttér „lassú” listára kerül (`zk_bgbad`), és többet nem választja a játék.
- Mérés: a szoftveres (swiftshader) tesztben mind a 8 háttér ~ugyanannyit (7,5–8,5 kép/mp) ad, a 3D színpad a fő költség; a háttérnél a CPU-idő alapján a 0., 1. és 6. téma a legdrágább.

### 2026-12-08 – mozgás visszaállítva, koreó-szerkesztő, angol nézet, regisztráció
- **Mozgás:** a 12-07-i törzs-korlátozó (oldaldőlés/csavarás) és az „élő ujjak” kikapcsolva – ugráló kezet okoztak (a mellkas forgatása a karokat is vitte). A `V3D.torsoK` alapból 0; a #19-es (görnyedés-, könyökjavítás) marad.
- **Teljesítmény:** tánc közben nincs többé visszakapcsolás (az akadást okozott). Ha a kép tartósan gyors, a **következő** tánc indul jobb minőségben (előbb a parkett, aztán a háttér); a munkamenetben lassúnak bizonyult szintre nem lép vissza. TV-n csak az első indításkor álló a háttér, utána a mért érték számít.
- **Koreó-szerkesztő (`?editor`, csak admin PIN-nel):** 3D élethű előnézet a játék saját színpadán (`?edprev` ablak, a mentetlen változtatásokat is mutatja); szintválasztó; az üres nyolcasokban látszik a játék automatikus koreója („auto: …”), és „⇩ Automatikus átvétele” gombbal átvehető/átírható; 🚫 mozdulat kizárása az egész játékból (és „🚫 Kizártak” szűrő a visszaengedéshez); ♥ „illik ehhez a stílushoz” (movemeta st = 5); mentéskor a használt mozdulatok az adott stílusnál nagyobb súlyt kapnak (tanulás az admin koreográfiáiból).
- **Angol nézet:** ~80 hiányzó, játékosnak látható fordítás pótolva (rangok, pályarangok, „nem látlak”, tanuló mód, regisztráció, hirdetés-üzenetek stb.) – a forrás a `data/i18n/en.json`. A „Beillesztés” gomb nem tördel (PASTE).
- **Regisztráció:** a játék stílusában – logó, nagy címkék a mezők fölött, 56 px magas mezők, nagy jelölőnégyzetek.
- Angol (a felhasználó képei alapján): „Fut ✓” → „Running ✓”, „Profilod elmentve ✓” → „Profile saved ✓”, a kamera-sáv CSS-felirata („fut ✓ – álljatok be…”) angolul is, „Kisgyerek” → „Kids” (nem „Toddler”); a „Most szól” dalcímben nagyobb szóköz (az Outfit betű szűk szóközei miatt összefolytak a szavak).

### 2026-12-08 (este) – Koreográfia-stúdió (`?editor`), szintenkénti koreó, változatok
- **Új elrendezés (videóvágó):** balra a feldolgozott dalok, középen az élethű 3D előnézet (csak a fő táncos), jobbra blokk / ütem / értékelések / változatok, alul az idővonal (egy kocka = egy nyolcas, pálcikaemberrel), legalul a mozdulattár. Egy oldal, a rács a képernyőhöz igazodik (1366×768-tól ultraszéles monitorig). A videó nem látszik, csak a zene megy (kis lejátszó a sarokban).
- **Csak számítógépről:** a `?editor` telefonon, tableten, TV-n és az alkalmazásban nem nyílik meg (kényelmi korlát; a valódi védelem az admin PIN + a Firebase-admin belépés – írni csak az admin uid tud).
- **Szintenkénti koreó + lock:** `choreo/<videó>/<szint>` = `{v:2, seq, bpm, t0, lock, vars}`. A régi `custom/<videó>` minden szinten tartalék marad. A lockolt koreót a tanuló mód nem írja át (csak az értékelések gyűlnek mellé).
- **Javaslat:** ha a szinthez nincs mentett koreó, a szerkesztés a rendszer automatikus javaslatával indul.
- **Változatok:** egy szinthez több változat; a játék tánconként véletlenül egyet oszt ki, az értékelésbe a változat azonosítója kerül (`ratings/<id>/cvar`). Ha minden aktív változat összegyűjtötte a küszöbnyi (alap: 50) értékelést, a legjobb átlagú lesz az alapértelmezett (a régi alap archívumba kerül, a többi kikapcsol) – ezt a stúdió megnyitásakor végzi el, admin belépéssel.
- **Mozdulattár:** húzd az idővonalra, vagy kijelölés + Enter / ＋. Saját, általad elnevezett kedvenc-listák (`adminlib/<uid>/lists/…`), keresés a teljes tárban és a listákban. A 👍 (illik a stílushoz) a régi „illik ide” funkció.
- **Mozgáshiba javítása (1. fázis):** mozdulat cseréje a tárból, tükrözés (`azonosító~m`, M billentyű), kizárás a játékból. A csontszintű pózjavítás a 2. fázis.
- **Javítás:** a rendszer javaslatából átvett mozdulatok azonosítójáról lekerül a szintalkalmazkodási `_a59g` végződés (különben a játék nem találta meg, és csendben az automatikusat használta).
- **Firebase-szabályok:** új ágak `choreo`, `adminlib`, és a `ratings` megkapta a `cvar` mezőt – a `firebase-rules.json`-t be kell másolni a konzolba (Rules → Publish). Tesztek: `tests/rules.test.mjs`.
- **Belépés (2026-12-08):** a stúdióba (`?editor`) csak a `zorits1@gmail.com` Google-fiókkal lehet belépni (az e-mail igazolt voltát is nézi); a PIN-kód nem kell hozzá. A valódi védelem a Firebase-szabályokban van: írni (`choreo`, `moveban`, `movemeta`, `learnmix`, `custom`, `adminlib`) csak az `auth.token.email === 'zorits1@gmail.com'` és igazolt e-mail tud – átírt kliens sem. A régi admin-uid és az `admins/<uid>` szabály megmaradt tartaléknak (admin oldal, e-mail + jelszó). Szabály-tesztek: `tests/rules.test.mjs`.
- **Intro-zene:** a stúdióban, az adminban, a tanuló stúdióban és az előnézeti ablakban nincs nyitóoldali videó / zene.

### 2026-12-08 (este, 2.) – Stúdió: szerkesztés, piszkozat, verziók, listák
- **Intro-villanás:** a 3D előnézet ablaka a betöltés alatt rejtve marad (eddig egy pillanatra a TV nyitóképernyője látszott benne).
- **Idővonal-szerkesztés:** Duplikálás (Ctrl+D), Másolás (Ctrl+C), Kivágás (Ctrl+X), Beillesztés a kijelölt elé (Ctrl+V), Törlés – összezár (Delete), Automatikusra (Shift+Delete). Egy vagy több nyolcas áthúzható (Ctrl/Alt-tal másolva); a sárga csík mutatja, a kocka elé vagy mögé kerül.
- **Beszúrás mód (alap, I billentyű):** a tárból vagy a vágólapról érkező mozdulat a többi közé kerül, a mögötte lévők hátrébb csúsznak, a végén semmi nem törlődik. A zene vége utáni nyolcasok szaggatott kerettel, „zene után” felirattal látszanak; a „Zene utáni rész törlése” gombbal takaríthatók. Felülírás mód is választható.
- **Piszkozat és publikálás:** a Ctrl+S csak piszkozatot ment (`adminlib/<uid>/drafts`), a játékban nem jelenik meg. A „Publikálás” teszi élessé; az előző publikált változat a „Verziók” közé kerül (`adminlib/<uid>/hist`, az utolsó 20). A Verziók menüből a piszkozat, a publikált, a korábbi publikáltak és a rendszer javaslata visszatölthető, a piszkozat eldobható. Megnyitáskor a frissebb piszkozat töltődik be; a dallistában ✎ jelzi.
- **Listák:** a tárban Ctrl/Shift + kattintással több kártya jelölhető ki: „♥ Kijelöltek listába”, „＋ Kijelöltek az idővonalra”, vagy együtt húzhatók. Az idővonalon kijelölt nyolcasok mozdulatai a „♥ Listába” gombbal kerülnek listába. Új lista neve szabadon adható (pl. Kedvencek, Horvát, Szerb); a kiválasztott lista törölhető.
- **Firebase-szabályok:** az `adminlib` ág új `drafts` és `hist` alága – a `firebase-rules.json`-t újra be kell másolni a konzolba.

### 2026-12-08 (este) – Mozdulattár: csoportosítás valódi táncstílus szerint
- Eddig a lépések zenei stílusokba (Techno, EDM, Trap…) voltak kényszerítve, ezért került pl. a Popping a Technóba. Most a csoport a **valódi táncstílus** (az AIST++ műfajcímke): Breaking, Popping, Locking, Waacking, Krump, Hip-hop, LA hip-hop / R&B, House, Street jazz, Balett-jazz, Latin, Slágertáncok, Retro.
- A kézzel írt alaplépések 4 „Alap ·” gyűjtőbe kerülnek (Gyerek, Hip-hop / R&B, EDM / House, Pop / Disco / Latin). Minden csoportban legalább 5 lépés van.
- A dal zenei stílusához illő táncstílusok kerülnek előre (Techno → House, EDM alap, majd Popping).
- Techno/EDM műfajsúlyok: Popping 3,5→1,2 (Techno), 3→2 (EDM) – ez a játék automatikus koreójában is érvényes.

### 2026-12-08 (este) – Stúdió: új dalok toplistából és keresésből
- A „Feldolgozott dalok” panelen új: **toplista-választó** (Világ + az ország-listák, alapból a saját országod) és **YouTube-keresés**. Az eredménylistából bármelyik dal megnyitható és koreó építhető rá, akkor is, ha még nincs feldolgozva (az ütemet a stúdióban kell bemérni: zene + tappolás, T). A már feldolgozottak ✓ jelzést kapnak.
- Keresés: kulcs nélkül a nyilvános Piped/Invidious tükrökön (változóan elérhetők); YouTube Data API v3 kulccsal (a lista alatt megadható) megbízható (~100 keresés/nap az ingyenes kerettel).

### 2026-12-08 (este) – Kedvenc listák: egyesítés a felhővel, üres találat üzenet
- Betöltéskor a felhőből jövő kedvencek már nem írják felül a gépen mentetteket: egyesítjük őket, a csak helyben lévő elemek felkerülnek a felhőbe (korábban ami csak helyben mentődött – pl. be nem másolt Firebase-szabályok mellett –, az eltűnt).
- Ha a stílus + lista + forrás + kereső együtt üres metszetet ad, magyarázó üzenet jelenik meg az üres mozdulattár helyett.

### 2026-12-08 (este) – Saját listák a stílus-chipek között, egyesített kijelölés
- A mozdulattár chip-sávjában a stílusok mellett megjelennek a **♥ saját listák** (rózsaszín chipek). Stílusok és listák tetszőleges számban kapcsolhatók, a mozdulattár és az **Automata koreó** az **egyesítésükből** dolgozik (stílus VAGY lista); a lista kártyái rózsaszín keretet kapnak.
- Duplikátum nélkül: ugyanaz a lépés (azonos azonosító, vagy azonos név + azonos mozgásadat) csak egyszer szerepel. Az Automata az azonos nevű lépést sem ismétli 4 cellán belül.
- A régi lista-legördülő megszűnt (a chipek váltják); a „Lista törlése” gomb akkor jelenik meg, ha pontosan egy lista van kijelölve.

### 2026-12-08 (este) – Adatvesztés ellen: felhasználónkénti, egyesülő, visszaállítható listák; ABC-sorrend
- **Felhasználónként külön:** a kedvenc listák és a piszkozatok helyi tárolója a belépett felhasználó azonosítójához kötött (`zk_ed_fav_<uid>`, `zk_ed_drafts_<uid>`) – a tánctanárok ugyanazon a gépen is csak a saját listáikat látják, és a felhőben is csak a sajátjuk (`adminlib/<uid>`) van. A korábbi, közös helyi adat csak a tulajdonoshoz (zorits1) kerül át.
- **Soha nem írja felül egyik a másikat:** betöltéskor a felhő és a helyi lista/piszkozat egyesül (a piszkozatnál az újabb nyer), a csak helyben lévők feltöltődnek.
- **Törlés visszavonható:** a törölt lista a „↺ Törölt listák” gombbal visszahozható (helyben és a felhőben: `adminlib/<uid>/listTrash`). **A `firebase-rules.json` új `listTrash` szabályát be kell másolni a Firebase konzolba** (Rules → Publish), különben a visszaállítás csak az adott gépen működik.
- **Biztonsági másolat:** helyben a legutóbbi 10 állapot (`zk_bak_fav_<uid>`), és „⬇ Listák mentése” / „⬆ Listák betöltése” (JSON; betöltéskor egyesül, semmit nem ír felül).
- A stílus-chipek és a szakaszok ABC-sorrendben vannak.

### 2026-12-08 (este) – Energia-illesztés: halk részre és kiállásra lassú mozdulat
- A dal hangtérképe (másodpercenként hangerő és ütősség) alapján minden nyolcas besorolódik: **⏸ kiállás** (szinte csend) → csak NAGYON lassú, ugrás nélküli mozdulat; **🌙 halk, dob nélküli rész** (csak zene) → lassú, de élő mozdulat; **🔥 heves rész** → nem lehet túl lassú; egyébként bármi.
- A mozdulat sebességét a tényleges mozgásadatból mérjük (a végtagok átlagos sebessége ütemenként), a küszöbök a tár percentiliseihez igazodnak – a mozdulatok `e` címkéje szinte mind 1, arra nem lehet építeni.
- Mindenre vonatkozik, ami a rendszertől jön: a játék saját koreográfiája (`buildChoreo` utólagos „energia-illesztés”), a stúdió automatikus javaslata, és az **Automata koreó** (nyolcasonként szűri a jelölteket). A te kézzel választott mozdulataidat és az admin-koreográfiát nem írja át.
- A stúdió idővonalán a nyolcasokon ⏸ / 🌙 / 🔥 jelzés van; ha a te választásod túl gyors/heves az adott részhez, a jelzés piros és ⚠ látszik.
- Csak olyan dalnál működik, aminek van hangtérképe (lejátszásonként/„Zenetérkép” fülön épül); nélküle minden marad a régi.

### 2026-12-08 (késő este) – Simább átvezetés a lépések között
- **Kezdőütem-illesztés:** minden váltásnál a következő mozdulat azzal az ütemével indul, amelyiknek a 3D-s kezdőpózza és mozgásiránya a legjobban illik az előző végéhez (korábban egy mozdulatnak egyetlen, az első szomszédjához igazított kezdőütem volt). A váltások pózkülönbsége átlagosan ~12%-kal csökkent. Mentett/admin koreón és saját (`own`) mozdulaton nem változtat.
- **Váltás hossza:** a keresztúszás 1–2 ütem, a pózkülönbséggel nő (korábban mindig 1) – a nagy ugrást lágyabban vezeti át. A szöggyorsulás-csúcsok a váltásoknál ~15%-kal alacsonyabbak (p90: 2,02 → 1,70 az átlagos mozgáshoz képest).
- **Elem-választás (A–F építő motor):** a következő elemet a tényleges 3D-s illesztés is súlyozza.
- **Mentett tervek:** a terv kulcsa `t2` jelet kapott, így a már mentett dalok koreográfiája egyszer újraépül (az új illesztéssel és az energia-illesztéssel), utána megint állandó marad.
- Kipróbálva és elvetve: inerciális váltás (az új mozdulat saját sebességével, lecsengő eltéréssel) – a mért szöggyorsulás rosszabb volt a keresztúszásnál (nagy pózkülönbségnél túl gyorsan kell „behúzni”), ezért nem került be.
- Mérőfogantyú: `window.__zkP3 / __zkR3` (a 3D pózok / forgások az idő függvényében) – a tesztekhez.

### 2026-12-09 – Az elején és a végén nem táncolunk (beszéd / dob nélküli szakasz)
- A hangtérképből (`quietEnds`): a dal elején és végén az a szakasz, ahol nincs dob (ütősség a dal mediánjának <40%-a, vagy szinte csend), legalább 4 mp-ig – ott a táncos nem táncol, csak áll és finoman ringatózik; a tánc a következő nyolcas elejétől indul, és az utolsó teljes nyolcasnál ér véget. Pontozás sem lesz ott.
- A dal közepén a dobmentes részre továbbra is lassú mozdulat kerül (energia-illesztés), a kiállásra nagyon lassú.
- Megjegyzés: a térkép csak energiát/ütősséget/ismétlődést ismer, beszédet közvetlenül nem; a „nincs dob az elején/végén” a jele. Hangtérkép nélküli dalnál nem változik semmi.
- A mentett tervek kulcsa `t3`: egyszer újraépülnek.

### 2026-12-09 (éjjel) – Fokozatos energia + a rendszer-koreó tanul
- **Nincs hirtelen gyorsulás:** szomszédos nyolcasok közt a mozdulat sebessége legfeljebb ~1,7×-esére nőhet (a dal „heves” részén – ha a hangtérkép is magas energiát mutat – ~3×-osra); a lassú lépések után a következő a megengedett leggyorsabb, így a tempó lépcsőzetesen emelkedik. Az „alap → teljes” egyszerűsítési lépcsőbe nem nyúl bele. Mérés (3 dal × 5 szint/stílus): a szomszédos mozdulatok sebesség-aránya max. 1,7 (korábban akár 3–4×).
- **Tanul, alkalmazkodik:** a tervkulcs mostantól tartalmazza a dal tanult szerkezetének ujjlenyomatát (`mapFp`: a nyolcasok energia-szintjei + a kimaradó eleje/vége). Ha egy újabb lejátszás után a hangtérkép alapján a szerkezet változik, a mentett terv újraépül; ha nem, a koreó változatlan marad. Játék közben továbbra is él a mikrofonos alkalmazkodás (refrén-felismerés, lassulás, kiállás). Tervkulcs: `t4`.

### 2026-12-09 (éjjel) – Stúdió: gyerek (és junior/senior) szinten csak a szintnek megfelelő mozdulat
- Az **Automata koreó** és a **rendszer javaslata** a gyerek, junior és senior szinten csak az adott szintre címkézett mozdulatból dolgozik (korábban a „tanult” statisztika és a szűrő-tartalék – ha kevés mozdulat volt a kijelölt stílusban – nehezebb, felnőtt mozdulatokat is behozott). Ha a kijelölt szűrőben kevés a szintnek megfelelő mozdulat, az összes ilyen szintűből dolgozik, és ezt kiírja.
- **Gyerek szint:** a játék saját gyerek-koreója a „Tervezett” (k címkés) mozdulatokból + a válogatott gyerek-mozdulatokból (Csirketánc, Bolondos tánc…) dolgozik – a stúdió is csak ezekből ajánl.
- **Jelzés az idővonalon:** a kézzel betett, a szintnek nem megfelelő mozdulaton „⚠ Kisgyerek?” címke jelenik meg.

## Gyerek-koreó: több mozdulat (2026-12-09)
- 9 új, saját tervezésű gyerekmozdulat: Nyuszi, Elefánt, Majom, Autóvezetés, Evezés, Dobolás, Mászás a kötélen, Vonat, Szellő (`MOVES2`, `kid*` azonosítók).
- A versszakok mozgalmas mozdulatai 8 → 17 saját + 15 Mixamo mozdulatból állnak, dalonként más sorrendben.
- A refrénben a kutyus-kergetés és a pörgés marad (megtanulható horgony), a két közbülső mozdulat minden refrénben más.
- Mérés (180 mp-es dal): dalonként 11–18 különböző mozdulat (korábban 8–14).

## Mozdulatváltás ugrás nélkül (2026-12-10, PR #53)
- **Ok:** két mozdulat átúszásakor a szomszéd mozdulat a saját ciklusának körbefordított pózát adta (pl. a kezdés előtt a végpózát), ami nem egyezett – a csípő egy képkocka alatt odébb ugrott (gyerekdalban a váltásnál a normál sebesség ~10-szerese).
- **Javítás (`pos3dRaw`, `rot3dRaw`):** átúszás alatt a bejövő mozdulat a saját kezdőpózán, a kimenő a saját végpózán áll; az átúszás 1,4–2,6 ütem; ha két mozdulat között rés van, a figura a következő kezdőpózába úszik (nem az alappózba).
- **Mérés:** a vizsgált gyerekdalban a váltási sebességcsúcs 7,6 → 1,4. Nyitott: egy haladó dalban 3,1-szeres váltási csúcs maradt; a „merev” érzet többi lehetséges oka (ritka kulcspózok, simítás, Mixamo-fázis) még nincs vizsgálva.

## Élő szabály-ellenőrzés bővítve (2026-12-10)
- `rules-live-check.yml` most a 12-09-i ágakat is próbálja (csak olvasás): `cfg` és `lb` névtelenül olvasható, `subs` nem; admin olvassa a `subs` és `plans` ágat. Ha piros: a `firebase-rules.json`-t be kell másolni a Firebase-konzolba (Realtime Database → Rules → Publish).

## Párosított TV-kezdőképernyő újratervezve (2026-12-10, `feat/tv-home`)
- **Mire:** ha a telefon csatlakozva van (és dal után is), a TV-n egy egységes, profi képernyő látszik – Zori mintája alapján.
  - **Fejléc:** vízszintes logó (`logo-h.png`, a meglévő logóból összerakva) balra, a Telefon / Kamera jelzők jobbra.
  - **Bal panel – Top lista:** fül a Világ és a saját ország listája között (zászlóval), sorszám + klip-bélyegkép + cím + előadó.
  - **Jobb panel – Lejátszási lista:** üresen „Még nincs dal” + a vezető üzenet; dalokkal a lista (ami nem fér ki: „+ még N dal”); alatta az 1–4 lépés, az állapot (telefon / kamera, „Várunk a játékosra…”) és az „Indítsd el a bulit” gomb (van dal a listán → indítja a következőt).
  - **Alul:** távirányító-súgó (Navigáció · OK Kiválasztás · Vissza).
- **Sosincs görgetés:** a top lista látható sorainak száma a panel magasságához igazodik (2–8 sor), a távirányítóval lapoz; a lejátszási lista is csak annyit mutat, amennyi kifér.
- **Távirányító:** ↑↓ a sorok között (a lista végén lapoz), a legfelső sorról ↑ a fülekre, ott ←→ vált Világ / ország között, a sorokról → az indító gombra, Vissza (Esc / Backspace / webOS Back) a top listára.
- **Kijelzők:** 16:9 TV (720p–4K), 16:10 monitor, laptop, fekvő és álló tablet (állóban a két panel egymás alatt) – mindegyiken mérve: nincs görgetés.
- **Kivezetve (holt kód):** a régi párosított elrendezés (nagy középső logó, régi lejátszási lista doboz, „Korábbi dalok”, régi top lista kártyák) és a hozzájuk tartozó CSS.
## Nyitóvideó előbb (2026-12-10, `fix/promo-first`)
- **Panasz:** LG TV-n az oldal 4 mp-nél kint volt, de a táncosok csak ~23 mp-nél indultak (előtte állókép).
- **Ok:** a nyitáskor egyszerre indult a 2,7 MB-os videó, ~13 MB mozdulat-/koreó-adat (`pro_moves`, `moves_aist`, `mixamo_moves`, `pro_rot.bin`, `pro_phrases`), a Firebase-ból a tanult mozdulatok és a 3D-motor. Lassú TV-hálón a sávszélesség megoszlik, a videó utolsónak ér be.
- **Javítás:** `dataGate()` – a nehéz letöltések (tanult mozdulatok, koreók, profi adat, 3D-motor) megvárják, hogy a videó elinduljon és teljesen letöltődjön (vagy a böngésző abbahagyja a töltést); legkésőbb 9 mp után, vagy ha a TV elhagyja a nyitóoldalt, mindenképp indulnak. A pároztatás (QR / kód) nem vár. A videó előtöltése `fetchpriority="high"`.
- **Mérés** (közös 0,7 MB/s sávszél-korlátú helyi szerveren): a videó teljesen letöltve 10,5 mp → 6,5 mp (a maradék idő az oldal 1,2 MB-ja + logók).
- Nyitott: valódi TV-n kell kipróbálni; ha így is lassú, a következő lépés az `index.html` (1,2 MB) tömörítése/szétvágása.

## Nyitóoldal újratervezve TV-re, monitorra, tabletre (2026-12-10, `feat/tv-start`)
- **Elrendezés (Zori mintája):** fejléc (vízszintes logó, hang, jelzők), balra a cím két sorban + „A telefonod figyel, a TV-n te vagy a sztár.” + csatlakozó kártya (QR, „Csatlakoztasd a telefonod”, kód kiemelve, 3 számozott lépés), jobbra keret nélküli táncos-jelenet, alul 4 címke (YouTube-dalok · Profi koreográfia · Valós idejű pontozás · Világranglista) és középre zárt jogi linkek. Állva (álló tablet) egy oszlopban. Mindenhol mérve: nincs görgetés.
- **Kép előbb, videó utána:** `promo-art.jpg` (143 KB, a mintából kivágott táncos-illusztráció) azonnal megjelenik (előtöltve, magas prioritással). Amint a videó ténylegesen ad képkockát, 1,4 mp alatt a kép lágy, sötétített fény-háttérré halványul, és a videó táncosai „screen” keveréssel elé úsznak; a jelenet és a videó szélei a háttérbe olvadnak (vásznon, így TV-n is működik). Ha a videó nem jön be, a kép marad; ha a böngésző nem adja ki a képkockákat, a sima videó jelenik meg.
- **Sebesség:** a kép a 2,7 MB-os videó ~5%-a, előbb ér be; a nehéz adatletöltések a videó után indulnak (#55) – az oldal nem lassul, a látható tartalom korábban kész.
- **Telefonon megnyitva** a régi (telefonos) nyitóoldal marad, csak a szövegek és címkék frissültek. A régi asztali szabályok csak a telefonos nézetben élnek tovább; a `promo-28b07d39.jpg` régi állókép törölve.

## Nyitóoldali jelenet javítva (2026-12-10, `fix/promo-scene`)
- **Panasz (LG TV felvétel):** a videóra váltáskor éles szélű sötét téglalap jelent meg, és a középső táncos kilógott (fejénél levágva).
- **Ok:** a TV böngészője hardveresen játssza le a videót, így vászonra nem adja ki a képkockákat → a kód a sima videóra váltott, aminek széleit a TV nem tudja a háttérbe olvasztani; a vásznas útvonalon pedig a videó szélességre volt nagyítva, ami a tetejét levágta.
- **Javítás:**
  - Új bemutatóvideó (`promo-tv-4ffad0e0.mp4`, ugyanaz a tartalom): a szélei már a fájlban feketébe úsznak.
  - Vásznon (asztali böngészők): a videó mindig egészben látszik (befoglalva, nem vágva), a szélei a háttérbe olvadnak.
  - Ha a böngésző nem adja ki a képkockákat (TV): a videó a csatlakozó kártyával azonos keretben (színátmenetes szegély, lekerekítés, ragyogás), a kártyával egyforma magasságban, mellette jelenik meg; a döntés ~1 mp alatt megszületik (eddig ~3 mp).

## Nyitóoldal: nincs elmozdulás, élénk táncosok (2026-12-10, `fix/promo-stable`)
- **TV:** a videó indulásakor a kártyák lejjebb csúsztak (a vászonról a keretes videóra váltás más rácsméretet adott). Most a rács sorai mindig a tartalomhoz igazodnak, így semmi nem mozdul; TV-böngészőn (webOS, Tizen, Android TV stb.) eleve a keretes videó jelenik meg, benne előbb a táncos-kép, majd ugyanott a videó.
- **Laptop:** a táncosok halványak voltak (a „screen” keverés kifakította őket a világos háttéren). Most normál rajzolás lágy szélekkel, a háttér-fény halványabb – a táncosok teljes színben látszanak.

## Előbb a kamera, utána a dal (2026-12-10, `feat/cam-first`)
- **TV, párosítva:** amíg a telefon kamerája nem fut (a telefon jelzi, ha a kép és a pózfelismerő kész), a jobb panel „Engedélyezd a kamerát” (kamera ikon, rózsaszín), alatta: „Koppints a telefonon a Kamera gombra, és engedélyezd”. A toplista halványítva, OK-ra nem indul dal, az indító gomb: „Előbb engedélyezd a kamerát a telefonon”. A lépéssor: Profil · Kamera · Dal · Tánc!
- Kamera után: „Még nincs dal” – „Válassz egy dalt a TV-n vagy a telefonon!”.
- **Telefon:** dal indítása / sorba tétele / lista indítása kamera nélkül nem megy – üzenet, és a Kamera gomb felvillan.
- **A TV dönt:** a telefonról érkező dalkérés (most / sorba / következő) kamera nélkül nem indul.

## TV-teljesítmény és kicsavart ízületek (2026-12-10, `fix/tv-perf-joints`)
- **Háttér azonnal megáll / nincsenek háttértáncosok:** a teljesítmény-lépcső „ragadós” volt – egy lassú 8 mp-es ablak után a könnyített szintet elmentette, és csak 3 × 8 mp tartósan ≥50 kép/mp után lépett vissza (TV-n ez szinte sosem teljesül), TV-n ráadásul eleve álló háttérrel indult. Most: minden dal egy lépéssel jobb minőségben indul, mint az előző mentett szint (ha ebben a munkamenetben az a szint nem bizonyult lassúnak), TV-n sem eleve álló háttérrel; a dal első 10 mp-e nem számít; csak két egymás utáni lassú ablak után könnyít; ≥44 kép/mp 2 ablakon át már visszalép.
- **Konfetti-akadás:** a pontfal (kézírásos vonások, „x2”) 1024×420-as vásznát erős ragyogással animációnként minden képkockán újrarajzolta és feltöltötte; most fél felbontás, fele ragyogás, legfeljebb ~30-szor/mp. A konfetti árnyalója és csillag-textúrája előre elkészül (az első robbanás eddig fordította le – ez okozta a pillanatnyi megakadást).
- **Kicsavart karok, derék, mellkas:** a 12-10-i (#53) hosszabb átúszás (1,4–2,6 ütem a határ mindkét oldalán) miatt a táncos az idő nagy részében két eltérő mozdulat keverékében volt – ez hozta vissza a csavarodást. Az átúszás visszaállt a bevált 1–2 ütemre; az ugrás elleni javítás (a szomszéd a saját kezdő/záró pózán) megmaradt – mérve: a váltási csúcs ugyanúgy alacsony (gyerek 1,4).

## Ízület-határok és TV-teljesítmény, 2. kör (2026-12-10 este, `fix/joint-limits`)
- **Mérés (3 dal × 3 szint, mindkét lejátszási út):** a forgás-alapú úton a Kisgyereknél a könyök akár 68°-ot hátrafelé tört, oldalra ~50°-ot hajlott, a felkar ~120°-ot csavarodott; Haladón/Profin a felső mellkas a megengedett ~1,7-szeresére, a fej ~1,6-szorosára dőlt. A pont-alapú út szinte tiszta.
- **Javítás – anatómiai ízület-határok (`jointLim`, minden mozgásút után):** minden csont helyi forgását csavarásra és kilengésre bontjuk (swing-twist), és a határ 70%-a fölött lágyan, folytonosan visszavesszük (nincs rántás). A könyök valódi zsanér (csak előre, −5°…150°, oldalra max 12°), az alkar ±85°, a csukló 70°/50°, a gerinc/mellkas/felső mellkas 30/22/15° dőlés és 22/18/12° csavarás, nyak/fej 32°, kulcscsont 22°. A lábakhoz nem nyúl (a talpzár ott adja a végső helyzetet). Teszthez kikapcsolható: `V3D.noLim=true`; mérőfogantyú: `V3D.jlStat={}`.
- **TV-teljesítmény:** TV-n élsimítás nélküli 3D (a TV grafikus egységének a pixelkitöltés a szűk keresztmetszete), a háttértáncosok csontjai minden második képkockán frissülnek (a vezető táncos mindig).
- **Valódi TV-adat:** a játék 8 mp-enként névtelen számlálót ír a statisztikába (kép/mp-sáv, könnyítési szint, táncosok száma, grafikus egység). Összesítés: Actions → „TV-teljesítmény jelentés” → Run workflow (csak olvas).

## Táncos a kamerából, gombok, meghívó-regisztráció (2026-12-10 éjjel, `fix/cam-avatar-invite`)
- **„Táncos a kamerámból” – miért nem működött:** (1) a profilban a „Fiú” gyereket jelent, a TV ezért gyerek-figurát adott egy felnőtt férfinak; (2) az 1. játékosnál a kamera nembecslése egyáltalán nem számított; (3) a 12-05-ös „automatikus külső KI” kapcsoló a ruhaszín szerinti újraöltöztetést és a kézzel megadott bőrtónust is kikapcsolta; (4) a gomb csak egy szöveget írt ki, mérés nem indult.
- **Most:** a gomb friss mérést indít (arc: nem és kor 4+ mintából; ruha, bőr, haj színe), és a telefon kiírja, mit látott („Ezt látom: férfi, kb. 41 éves · felső: kék · alsó: sötétszürke”), majd a TV ehhez választ figurát és ruhaszínt. Ütközésnél (a profilban gyerek, a kamera felnőttet lát – vagy fordítva) a kamera dönt, és a telefon szól, hogy a profil javítható. A magabiztos arc-nembecslés profil nélkül is számít. Kopasz / nagyon rövid haj: a haj nem lesz bőrszínű. A kézzel (profil / fotó) megadott bőrtónus mindig számít, és ilyenkor a régió szerinti figura-szűrő sem korlátoz; az arcfotós külső (arc-textúra) továbbra is ki van kapcsolva.
- **Profil:** a választék „Férfi · Nő · Fiú (gyerek) · Lány (gyerek)”.
- **Gombok (telefon):** az iOS „beragadt” :hover miatt a legutóbb megérintett gomb 5%-kal nagyobb és keretes maradt – a nagyítás / keret mostantól csak egérrel vagy távirányítós fókusszal jelenik meg. Eredmény után egy fő gomb (Indulás újra), alatta a szintek 3 × 2 egyforma rácsban, majd két egyforma mellékgomb (Kihívás küldése, Másik dal). A megosztó lapon a „Link másolása” és a „Bezár” teljes szélességű, minden gomb egyforma magas. A figuraválasztó „Auto” csempéjének szövege nem lóg ki. A ragadós fejléc a képernyő tetejéig ér (eddig fölötte kilátszott a görgetett tartalom).
- **Meghívó → regisztráció:** a belépő link eddig csak abban a böngészőben működött, ahol kérték – a Gmail beépített böngészőjében megnyitva angol nyelvű ablakban újra kérte az e-mail-címet, és a kihívás / csoport is elveszett. Most a link maga azonosít (a cím a linkben, régi linkeknél a kódból), bármelyik böngészőben belép, és visszavisz a kihíváshoz / csoporthoz; a regisztrációs kapu jelzi, hogy kihívást / meghívást kapott. A belépő levél a felhasználó nyelvén megy, a meghívó link a küldő nyelvén nyílik meg (meghívó szöveg, oldal és levél egy nyelven).
- **Tesztek:** `tests/browser/invite_login.py` (más böngészőben nyitott link, nyelv, kihívás megmarad), `tests/browser/cam_match.py` (nem, kor, ruha, kopasz fej, kézi bőrtónus).

## Choreography Engine 2.0 – 1. kör: gráf, lágy átvezetés, minőségkapu (2026-12-11, `feat/choreo-graph`)
- **Mozdulat-kompatibilitási gráf:** minden nyolcas kezdő és záró pózát, sebességét és a talpak helyét összevetjük (`joinCostM`).
  - *Választás:* a refrén, a versszak és a híd következő mozdulata az előzőhöz illőt részesíti előnyben (a stílus, a tempó és az energia továbbra is dönt).
  - *Lánc-optimalizálás:* a kész táncot egészben optimalizálja egy Viterbi-keresés (dinamikus programozás), hogy melyik nyolcas hányadik ütemével induljon; eddig váltásonként, mohón dőlt el.
  - Tükrözést is kipróbáltunk, de mérhetően nem javított, ezért kimaradt.
  - A gyerek-készlet választása változatlan.
- **Lágy átvezetés (inertialization) a forgás-úton:**
  - *Eddig:* a váltásnál 2–4 ütemig két mozdulat keveréke látszott, ettől jöttek a kicsavart, „egyik sem” pózok.
  - *Most:* a váltás pillanatától az új mozdulat megy, és csak az előzőtől való eltérése (forgás és szögsebesség) cseng le ötödfokú görbén.
  - A pont-alapú út (a talpzár célpontja) a bevált átúszást tartja; ott az új módszer mérhetően csúsztatta a támaszlábat.
- **Minden dal új koreográfiát kap:** a terv kulcsa `t4` → `t5`.
- **Mérés:** `tests/browser/choreo_qa.py`, 12 dalprofil × 4 szint, a régi motorhoz képest:
  - *Váltási pózugrás:* Junior −12%, Haladó −18%, Profi −17%, Kisgyerek −4%.
  - *Szögsebesség-csúcs a váltásnál (a „csavarodás”):* átlag −20…−43%, a legrosszabb 10% −35…−68% (Profi: 5,1 → 1,65).
  - *Rántás a váltásnál:* −10…−19%.
  - *Változatlan:* a mozdulaton belüli sebesség-csúcs és a talpcsúszás (±3%).
- **Minőségkapu (CI):** a `.github/workflows/choreo-qa.yml` minden koreográfia-változásnál lefut. Ha bármelyik mutató 10%-nál többet romlik az alapértékhez (`tests/choreo_qa_baseline.json`) képest, a változás piros lesz. Szándékos változás után az alapérték frissítése: `python3 tests/browser/choreo_qa.py --save`.

## Mozgásmotor visszaállítva a 12-08-i állapotra (2026-12-11 reggel, `fix/motion-restore-1208`)
- **Miért:** Zori a TV-n azt látta, hogy a 12-08 óta a mozgásra rakott rétegek együtt darabos mozgást és kicsavart törzseket adnak – rosszabbat, mint a 12-08 reggeli (#24 utáni) motor. A gépi mérőszámaink (choreo_qa) ezt nem mutatták, tehát nem azt mérték, amit a szem lát.
- **Visszaállítva pontosan (betűre egyezik a 12-08-i kóddal):**
  - a pont- és a forgás-út átvezetése (1 ütemes, szimmetrikus átúszás);
  - a forgás-simítás (a karokon nincs „élesített”, alig simított követés);
  - a csontozat-előkészítés és a kéz.
- **Kivéve:** inertialization; kompatibilitási gráf és Viterbi-kezdőütem-eltolás (eddig a profi szinten a nyolcasok ~75%-a eltolt ütemmel indult); a 12-09-i váltásonkénti kezdőütem-illesztés és 3D-s elemválasztás; a 12-08 esti mellkas/nyak/fej-utánmozgás, csuklóütés, VRM-ujjak és lábujjak; a 12-10-i ízülethatár-réteg; a TV-n a háttértáncosok minden második képkockás frissítése.
- **Javítva:** az „oct23” koreó-módban a Profi szint hibával leállt (`bestPhase` hiányzott).
- **Megmaradt (tartalom, nem mozgás):** energia-illesztés, fokozatos energia, gyerek-mozdulatok, több stílus.
- **Minden dal új tervet kap** (terv-kulcs `t6`).
- **A minőségkapu alapértéke** most a visszaállított motor: bármilyen jövőbeli mozgásváltozás csak akkor kerül be, ha a TV-n is jobb.

## TV-teljesítmény: gyenge grafikus egységre szabva, az élmény megtartásával (2026-12-11, `perf/tv-gpu`)
A mérés szerint Zori TV-jében Mali-G52 grafikus egység van, ami a TV-k tipikus, belépő szintű chipje. A cél: a mozgó háttér, a parkett és a háttértáncosok maradjanak meg.

- **Kártyák gyorsítótárban:** a mozdulatkártya állandó része (név, panel, a két póz, nyíl) egyszer rajzolódik, utána csak bemásoljuk. Élőben csak a ritmusra izzó keret, az ütem-pöttyök, a „×N” és a találat-villanás rajzolódik. Mérve: a kártyák képkockánkénti költsége −84%.
- **Nincs megakadás tánc közben a kártya-sziluettek miatt:** egy sziluett = külön 3D-s rajzolás + visszaolvasás a grafikus egységből. Ez eddig tánc közben ~3/mp megakasztotta a TV-t.
  - Most a dal összes kártyaképe a kész-képernyőn és a visszaszámlálás alatt elkészül.
  - Az azonos pózok (pl. a visszatérő refrén) ugyanazt a képet kapják.
  - Tánc közben a TV-n gyakorlatilag nincs új sziluett-rajzolás (mérve: 0).
- **Játékos-doboz:** a név és a pontszám izzása (shadowBlur) gyorsítótárból jön; a számformázó egyszer készül el. Mérve: −33%.
- **Két teljes képernyős réteggel kevesebb a TV-n:** a mozgó háttér (640×360) és a sötétítés (#dim) a 3D-s jelenet hátterébe került. A 3D-s vászon átlátszatlan (saját WebGL2-környezet `alpha:false`-szal, mert a three.js mindig átlátszót kér). Így a TV böngészőjének nem kell négy réteget egymásra keverni. A kép képpontra ugyanaz (mérve).
- **3D-felbontás a TV-n legfeljebb ~1690×950** (eddig ~1920×1080). A felskálázás alig látszik, a grafikus egység munkája ~24%-kal kevesebb.
- **Új könnyítési sorrend** (`zk_perf4`, mindenki tiszta lappal indul):
  1. kisebb felbontás;
  2. álló háttér;
  3. álló parkett;
  4. háttértáncosok nélkül.

  Eddig a mozgó háttér és a parkett állt meg elsőnek – pont az, ami az élményt adja.
- **Mérés a valódi TV-ről:** a névtelen statisztika 8 mp-enként a képkocka JS-idejét is írja (`perf_tv_js…`, ebből a 3D: `perf_tv_v3…`). A „TV-teljesítmény jelentés” munkafolyamat kiírja. Ebből derül ki, hogy a TV processzora vagy grafikus egysége a szűk keresztmetszet.
- **Telefonra átadható munka – megvizsgálva:**
  - A TV munkájának nagy része a kép kirajzolása (3D, kártyák, háttér), ezt nem lehet a telefonra tenni. A telefon kép-közvetítése (videó a TV-re) késést és még egy videó-dekódolást jelentene a TV-nek.
  - A számításigényes részt (kamera-alapú mozgásfelismerés, pontozás, mikrofonos ütemkövetés) már most a telefon végzi.
  - A táncos-pózok számítása a TV-n kicsi (mérve <0,1 ms/képkocka).
  - Ha a telemetria processzor-korlátot mutat, a következő lépés a pózszámítás memóriafoglalásainak csökkentése a TV-n – a mozgás eredményének változtatása nélkül.
