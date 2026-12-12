---
title: cutrug mocap
emoji: 🕺
sdk: gradio
app_file: app.py
python_version: "3.11"
hardware: zero-a10g
---
# Cut The Rug – táncvideóból 3D mozgás

ZeroGPU Space: a felhős tanító (`tools/learn_worker.py`) küldi ide a saját / engedélyezett táncvideókat, és a kapott mozgásból készülnek a
jóváhagyásra váró lépések. A Space-t a GitHub `hf-space.yml` munkafolyamata telepíti (kézi lépés nem kell).

**Modell:** Meta SAM 3D Body (`facebook/sam-3d-body-dinov3`), SAM License (lásd `SAM_LICENSE.txt`) – kereskedelmi használat engedett,
továbbadásnál a licenc szövegét mellékelni kell. A korábbi GVHMR-változat (nem kereskedelmi licenc) megszűnt.
