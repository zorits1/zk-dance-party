# Mixamo → cutrug lépések

1. `mixamo/letoltes.js` – böngésző-konzolos tömeges letöltő (Mixamo, FBX, skin nélkül).
2. `npm i three@0.160.0` majd `node mixamo/fk.mjs <fbx-mappa> <ki-mappa>` – ízületi pályák (24 SMPL-sorrendű pont / kép, 30 fps).
3. A pályákat a `tools/mocap_to_moves.py` (`smpl_to_coco` → `extract`) dolgozza fel nyolcasokká, ugyanabban a formátumban, mint az AIST++ (`data/pro_moves.json`);
   a rövid (<16 mp) hurok-animációkat 20 mp-re ismételjük. Eredmény: `data/mixamo_moves.json` (a játék `loadPro2` tölti be, az AIST++ mellé).
   Műfaj-leképezés fájlnév alapján: hip hop/snake/step/tut/robot → gMH, breakdance/bboy/uprock → gBR, locking → gLO, house → gHO, twerk → gLH.
   A latin, swing és szórakoztató (Gangnam, Macarena…) animációk egyelőre nincsenek betöltve (nincs nekik AIST-műfaj).
