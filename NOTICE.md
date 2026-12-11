# Harmadik féltől származó tartalmak és könyvtárak

A Cut The Rug saját kódja zárt licencű (lásd `LICENSE`). A játék az alábbi külső tartalmakat és könyvtárakat használja.
A teljes, fájlonkénti jegyzék és az állapotuk: `assets-manifest.json` (ellenőrzés: `node tools/asset_gate.mjs`).

## Mozgásadatok

- **AIST++ Dance Motion Dataset** – Google LLC, CC BY 4.0 – https://google.github.io/aistplusplus_dataset
  Módosítva: a 3D ízületi pontokat és ízületi forgásokat 8 ütemes egységekre vágtuk, simítottuk és saját csontvázra vetítettük
  (`data/pro_moves.json`, `data/pro_rot.*`, `data/pro_phrases.*`, `data/moves_aist.json`).
  Az ízületi forgások az SMPL testmodell paraméterei; az SMPL modell licence külön (Max Planck Gesellschaft) – jogi ellenőrzés alatt.
- **Adobe Mixamo** animációk (`data/mixamo_moves.json`) – a Mixamo feltételei szerint; a terjesztés módja jogi ellenőrzés alatt.

## 3D figurák

- **100Avatars** – Polygonal Mind (opensourceavatars.com), CC0 1.0.
- **Seed-san** © VirtualCast, Inc.; **VRM1 Constraint Twist Sample** © pixiv Inc. – VRM Public License 1.0.
- **Microsoft Rocketbox Avatar Library** © 2020 Microsoft – MIT (`avatars/rb/LICENSE`).
- **VALID Avatar Library** – Google LLC és University of Central Florida – MIT (`avatars/valid/LICENSE`).
- **Avaturn** SDK (saját avatar szelfikből) – az Avaturn felhasználási feltételei szerint.

## Könyvtárak (böngésző)

| Könyvtár | Licenc |
| --- | --- |
| three.js | MIT |
| @pixiv/three-vrm | MIT |
| PeerJS | MIT |
| MediaPipe Tasks Vision (kód) | Apache 2.0 |
| @vladmandic/face-api | MIT |
| qrcode.js | MIT |
| Google Fonts (Outfit, Sedgwick Ave Display és mások) | SIL Open Font License 1.1 |

## Szolgáltatások

YouTube (IFrame Player, Data API v3), Firebase (Auth, Realtime Database), iTunes Search API, Deezer API – a szolgáltatók feltételei szerint.
A YouTube-videókat a játék nem tölti le és nem rögzíti.
