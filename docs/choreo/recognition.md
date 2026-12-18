# Videós mozdulatfelismerés · bekötési jegyzet

A kapcsoló a Python tanító folyamat környezeti változója. Claude a meglévő tanító munkafolyamatban adhatja át a `CUTRUG_RECOGNITION_V2=1` értéket külön választható feldolgozáshoz. Alapból ki van kapcsolva. A változó eltávolítása után az új feladatok a korábbi útvonalat használják. A korábbi videókat nem dolgozza fel újra automatikusan. A #143 stúdióhívása változatlan.

## Mi változik?

- A MediaPipe jelöltek közül a várható elmozdulás, a testméret és a váll–csípő–térd alakja alapján választunk. Közeli versenytársaknál megszakítjuk a követést. A SAM szolgáltatás már egyetlen táncost küld vissza. Ott csak a látható hely- és méretugrásokat lehet utólag jelezni, személyazonosságot nem lehet biztosan helyreállítani.
- Mindkét úton a képen kívüli és nem véges pontok, a hirtelen végtaghossz-változások és a szomszédok által nem igazolt tüskék kiesnek. Bal–jobb cseréhez a képen és a térben is legalább kilenc pontnak javulnia kell. A meglévő interpoláció időhatára kb. 120 ms, minimum két kép. A SAM belső látható pontjain a 0,95 továbbra is kiinduló becslés. Az új szűrők nem adnak kalibrált bizonyosságot.
- A tanító minden ütésről keres nyolcast, és a videóhoz közös fázist választ a használható jelöltek, minőség és becsült támasz alapján. A boka relatív magassága és sebessége adja a támasz becslését. Ez nem igazolt zenei egyes. Egy videón belüli ütemváltás és tetszőleges hosszúságú lépések felismerése továbbra is korlát.
- A normalizált testhelyzet és támasz alapján közeli nyolcasok közös azonosítót kaphatnak. Legfeljebb 12 különböző képviselő menthető. A felismert ismétlések időpontjai a SAM privát idővonalában ugyanahhoz az azonosítóhoz kötődnek, saját előfordulással és jóváhagyással. A nyers követésben hiányzó adat vagy vágás miatt nem illeszthető nyolcas kimarad. A MediaPipe-hoz továbbra sincs SAM-idővonal.
- A változó hozzárendelések miatt külön revízió készül. A korábbi jóváhagyást nem vesszük át. A tiltások, a név szerinti és az előfordulásonkénti jóváhagyás változatlanok. A becsült fázist a stúdióban ember ellenőrizze.

## Név szerinti minták

A `CUTRUG_STEP_REFERENCES` opcionális, kizárólag a tanító számára olvasható privát JSON-fájl helyi útvonala. Claude a jogszerűen használható, ellenőrzött lépéstárból adhat át listát. Minden elem mezői `name`, `j3` (a játék 96 × 17 × 3 formátuma), `approved: true`, `rights: "allowed"`. Csak nyilvánosan megjeleníthető lépésnevet adj át, mert a tanító a neveket naplózza. A mintákat ne töltsd fel a repóba. Azonos névhez több különböző bemutató megadható. Túl nagy eltérés, közeli második név vagy üres mintatár esetén marad az eredeti leíró név. Címkézett mintatár nincs mellékelve.

## Átadás

A tanító azonos forrású előnézetében érdemes ellenőrizni a táncosváltást, gyors kézmozgást és ismétlődő lábmunkát. A módosítás nem kapcsolja be az éles feldolgozást, nem ír Firebase-szabályt vagy új workflow-t. A videós pontosság változását még nem mértük.
