# PRÓBA – forgás-alapú lejátszás (2026-12-04, eldobható)

Kérdés: jól néz-e ki egy teljes, egy táncostól származó AIST++ koreográfia forgásadatból lejátszva a mai karakteren?

- Adat: AIST++ SMPL-mozgások (ízületi forgások, `motions.zip`) → `aist-smpl` ág (`.github/workflows/aist-smpl.yml`, `tools/proto/export_aist_smpl.py`).
- Laboradat: `tools/proto/build_lab_data.py` → `proto/data/<név>.json` (ugyanaz a felvétel A: 17 pont, B: 24 ízületi forgás + csípőpálya; a nyugalmi végtagirányok az adatból kalibrálva).
- Lejátszó: `index.html?lab=house|hiphop&mode=A|B&av=valid/White_F_1.glb` – a játék saját renderelője, karaktere, fénye, kamerája; `V3D.poseRot` a forgásos út.
- Mérés: `tools/proto/measure.js` + `tools/proto/metrics.py` → `proto/results/*.json`; videó: `tools/proto/capture.js` + ffmpeg.

A játék normál működését nem érinti (csak `?lab` paraméterrel indul). Nem élesítendő.
