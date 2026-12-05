# Nyitóoldali bemutatóvideó (promo.mp4)
Élethű Microsoft Rocketbox figurák (MIT): Sports_Male_04 (breakdance: Ready → Uprock Var 2 → Brooklyn Uprock → Bboy Hip Hop Move → Uprock Var 1 → Freeze Var 2 → Ending 3 zárás),
Female_Adult_12 (Hip Hop Dancing 5/2/6), Female_Child_01 kislány (0,62× méret, nagyobb fej): procedurálisan megsimogatja, felveszi, körbeforog vele, majd leteszi a (procedurális, cirmos) cicát; alatta saját sárga korong. Mixamo → Biped átültetés világ-forgásokkal, a végtag-irányok a T-pózhoz igazítva; a csípő vízszintes elmozdulása korlátozva (nem megy ki a képből).
1. `npm i three@0.160.0` egy mappában, mellé `rb` → avatars/rb, `fbx` → a Mixamo FBX-ek, és `render.html` → index.html
2. `python3 -m http.server 8765` + `python3 run.py` (Playwright + Chrome, swiftshader) → frames/
3. `ffmpeg -framerate 30 -i frames/f%05d.jpg -vf "scale=960:540,fade=t=in:st=0:d=0.4,fade=t=out:st=25:d=0.5" -c:v libx264 -crf 26 -pix_fmt yuv420p -movflags +faststart promo.mp4`
