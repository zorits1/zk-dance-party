# Nyitóoldali bemutatóvideó (promo.mp4)
Mixamo FBX (Breakdance Ready → Uprock Var 2 → Bboy Hip Hop Move → Northern Soul Floor Combo → Freeze Var 4 → Uprock Var 1 → Ending 1) a 208_Cyberpal VRM-en, mellette Hip Hop Dancing (2/3/5/6) a 069_Kyle és 038_Kate avatarokon.
1. `npm i three@0.160.0 @pixiv/three-vrm@3.4.0` egy mappában, mellé `av` → avatars/, `fbx` → a Mixamo FBX-ek, és `render.html` → index.html
2. `python3 -m http.server 8765` + `python3 run.py` (Playwright + Chrome, swiftshader) → frames/
3. `ffmpeg -framerate 30 -i frames/f%05d.jpg -vf "scale=960:540,fade=t=in:st=0:d=0.4,fade=t=out:st=31.2:d=0.5" -c:v libx264 -crf 27 -pix_fmt yuv420p -movflags +faststart promo.mp4`
