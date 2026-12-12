"""Cut The Rug – videóból 3D tánc-mozgás (Hugging Face Space, ZeroGPU).

Modell: Meta SAM 3D Body (DINOv3, SAM License – kereskedelmi használat engedett, a licenc szövegét tovább kell adni).
Képkockánként: ember-keresés (torchvision Faster R-CNN) → a kiválasztott táncos követése (IoU) → SAM 3D Body (test).
Kimenet (.npz): kp3d (L,70,3) testközpontú kamera-koordináták, kp2d (L,70,2) képpont, camt (L,3), ok (L,), cut (L,), fps, W, H.
A simítás, a nyolcasokra bontás és a minőségszűrés a felhős tanítóban (tools/learn_worker.py) történik.
"""
import os, sys, subprocess, tempfile, time

os.environ["MOMENTUM_ENABLED"] = "0"        # a pymomentum helyett a modellhez adott TorchScript MHR-t használjuk
SAM3DB_COMMIT = "b5c765a0d89d789985e186d396315e7590887b94"
SRC = os.path.join(os.path.dirname(os.path.abspath(__file__)), "sam3db_src")
if not os.path.exists(os.path.join(SRC, "sam_3d_body")):
    subprocess.run(["git", "clone", "-q", "https://github.com/facebookresearch/sam-3d-body.git", SRC], check=True)
    subprocess.run(["git", "-C", SRC, "checkout", "-q", SAM3DB_COMMIT], check=True)
sys.path.insert(0, SRC)

import spaces  # noqa: E402  (a ZeroGPU-nak a torch előtt kell)
import numpy as np  # noqa: E402
import cv2  # noqa: E402
import torch  # noqa: E402
import torchvision  # noqa: E402
import gradio as gr  # noqa: E402
from huggingface_hub import snapshot_download  # noqa: E402

REPO = os.environ.get("SAM3DB_REPO", "facebook/sam-3d-body-dinov3")
CK = snapshot_download(REPO, token=os.environ.get("HF_TOKEN"))

from sam_3d_body import load_sam_3d_body, SAM3DBodyEstimator  # noqa: E402

# a TorchScript MHR-t CPU-ra töltjük (a ZeroGPU induláskor még nem ad valódi GPU-t), utána a modellel együtt kerül a GPU-ra
_jit_load = torch.jit.load
torch.jit.load = lambda f, map_location=None, **k: _jit_load(f, map_location="cpu", **k)
MODEL, CFG = load_sam_3d_body(os.path.join(CK, "model.ckpt"), device="cpu", mhr_path=os.path.join(CK, "assets", "mhr_model.pt"))
torch.jit.load = _jit_load
MODEL.to("cuda")
DET = torchvision.models.detection.fasterrcnn_resnet50_fpn_v2(weights="DEFAULT").eval().to("cuda")
EST = None
CHUNK = 90           # képkocka GPU-hívásonként
MAX_SIDE = 960       # a feldolgozott kép hosszabbik oldala (px)


def _iou(a, b):
    x1, y1, x2, y2 = max(a[0], b[0]), max(a[1], b[1]), min(a[2], b[2]), min(a[3], b[3])
    i = max(0.0, x2 - x1) * max(0.0, y2 - y1)
    return i / max(1e-6, (a[2] - a[0]) * (a[3] - a[1]) + (b[2] - b[0]) * (b[3] - b[1]) - i)


@spaces.GPU(duration=120)
def _run_chunk(path, start, count, prev_box, scale):
    global EST
    if EST is None:
        EST = SAM3DBodyEstimator(MODEL, CFG)
    cap = cv2.VideoCapture(path)
    cap.set(cv2.CAP_PROP_POS_FRAMES, start)
    out = []
    box = None if prev_box is None else np.array(prev_box, dtype=np.float32)
    for _ in range(count):
        ok, fr = cap.read()
        if not ok:
            break
        if scale != 1.0:
            fr = cv2.resize(fr, None, fx=scale, fy=scale, interpolation=cv2.INTER_AREA)
        H, W = fr.shape[:2]
        rgb = cv2.cvtColor(fr, cv2.COLOR_BGR2RGB)
        with torch.no_grad():
            d = DET([torch.from_numpy(rgb).permute(2, 0, 1).float().div(255).to("cuda")])[0]
        cand = [b.cpu().numpy() for b, l, s in zip(d["boxes"], d["labels"], d["scores"]) if int(l) == 1 and float(s) > 0.6]
        pick = None
        if box is not None and cand:
            j = max(range(len(cand)), key=lambda i: _iou(cand[i], box))
            if _iou(cand[j], box) > 0.2:
                pick = cand[j]
        if pick is None and cand and box is None:
            # első képkocka / elveszett táncos: a legnagyobb, középhez közeli ember
            pick = max(cand, key=lambda b: (b[2] - b[0]) * (b[3] - b[1]) * (1.0 - 0.6 * abs((b[0] + b[2]) / 2 / W - 0.5)))
        if pick is None:
            out.append(None)
            box = None if len(out) > 3 and all(o is None for o in out[-4:]) else box
            continue
        box = pick
        cx, cy, bw, bh = (pick[0] + pick[2]) / 2, (pick[1] + pick[3]) / 2, (pick[2] - pick[0]) * 1.15, (pick[3] - pick[1]) * 1.15
        bb = np.array([[max(0, cx - bw / 2), max(0, cy - bh / 2), min(W, cx + bw / 2), min(H, cy + bh / 2)]], dtype=np.float32)
        res = EST.process_one_image(rgb, bboxes=bb, inference_type="body")
        if not res:
            out.append(None)
            continue
        r = res[0]
        out.append((r["pred_keypoints_3d"][:70].astype(np.float32), r["pred_keypoints_2d"][:70].astype(np.float32) / scale,
                    np.asarray(r["pred_cam_t"], dtype=np.float32)))
    cap.release()
    return out, (None if box is None else [float(x) for x in box])


def analyze(video, progress=gr.Progress()):
    """Teljes videó → .npz. A GPU-t darabonként kérjük (CHUNK képkocka / hívás)."""
    if video is None:
        raise gr.Error("nincs videó")
    path = video if isinstance(video, str) else video.name
    cap = cv2.VideoCapture(path)
    fps = cap.get(cv2.CAP_PROP_FPS) or 30.0
    W, H = int(cap.get(cv2.CAP_PROP_FRAME_WIDTH)), int(cap.get(cv2.CAP_PROP_FRAME_HEIGHT))
    n = int(cap.get(cv2.CAP_PROP_FRAME_COUNT))
    # vágás-jelzés (jelenetváltás) – CPU-n, kis képen
    cut, prev = [], None
    while True:
        ok, fr = cap.read()
        if not ok:
            break
        hsv = cv2.cvtColor(cv2.resize(fr, (64, 36)), cv2.COLOR_BGR2HSV)
        h = cv2.calcHist([hsv], [0, 1], None, [16, 8], [0, 180, 0, 256]); cv2.normalize(h, h)
        cut.append(prev is not None and cv2.compareHist(prev, h, cv2.HISTCMP_CORREL) < .55); prev = h
    cap.release()
    n = len(cut)
    if n < 30:
        raise gr.Error("túl rövid vagy olvashatatlan videó")
    if n > 30 * 60 * 6:
        raise gr.Error("túl hosszú videó (max. 6 perc)")
    scale = min(1.0, MAX_SIDE / max(W, H))
    kp3 = np.full((n, 70, 3), np.nan, np.float32); kp2 = np.full((n, 70, 2), np.nan, np.float32)
    camt = np.full((n, 3), np.nan, np.float32); okf = np.zeros(n, bool)
    box, t0 = None, time.time()
    for s in range(0, n, CHUNK):
        if cut[s]:
            box = None
        res, box = _run_chunk(path, s, min(CHUNK, n - s), box, scale)
        for i, r in enumerate(res):
            if r is not None:
                kp3[s + i], kp2[s + i], camt[s + i] = r; okf[s + i] = True
        progress((s + len(res)) / n, desc=f"{s + len(res)}/{n} képkocka")
    fn = os.path.join(tempfile.mkdtemp(), "mozgas.npz")
    np.savez_compressed(fn, kp3d=kp3, kp2d=kp2, camt=camt, ok=okf, cut=np.array(cut, bool), fps=np.float32(fps),
                        W=np.int32(W), H=np.int32(H), model=np.array(REPO), secs=np.float32(time.time() - t0))
    return fn


with gr.Blocks(title="Cut The Rug – mozgáskövetés") as demo:
    gr.Markdown("**Cut The Rug** – táncvideóból 3D mozgás (SAM 3D Body). Csak saját vagy engedélyezett videó.")
    vi = gr.File(label="Videó (mp4 / mov)", file_types=["video"])
    fo = gr.File(label="Eredmény (.npz)")
    gr.Button("Feldolgozás").click(analyze, inputs=vi, outputs=fo, api_name="analyze")

demo.queue(max_size=8).launch()
