#!/usr/bin/env python3
# ellenőrzés 2026-12-16T18:21Z
"""A mozgáskövető Hugging Face Space telepítése és próbája (GitHub Actions-ből fut, HF_TOKEN titokkal).

1. ellenőrzi a fiókot és a SAM 3D Body licenc-hozzáférést;
2. létrehozza / frissíti a privát ZeroGPU Space-t (<felhasználó>/cutrug-mocap), beállítja a titkát, feltölti a kódot;
3. megvárja, amíg elindul (hibánál kiírja a build / futási naplót);
4. --test: egy rövid, szabad licencű táncvideóval meghívja, és kiírja a mérést (látott képkockák, remegés, idő).
"""
import argparse, json, os, subprocess, sys, time, urllib.parse, urllib.request

REPO = 'facebook/sam-3d-body-dinov3'
NAME = 'cutrug-mocap'
UA = {'User-Agent': 'cutrug-hfspace/1.0 (github.com/zorits1/zk-dance-party)'}


def note(m): print('::notice::' + str(m).replace('\n', ' ')[:900], flush=True)
def fail(m): print('::error::' + str(m).replace('\n', ' ')[:900], flush=True); sys.exit(1)


def logs(sid, tok, kind, secs=25):
    import requests
    try:
        r = requests.get(f'https://huggingface.co/api/spaces/{sid}/logs/{kind}', headers={'Authorization': f'Bearer {tok}'}, stream=True, timeout=(10, secs))
        lines, t0 = [], time.time()
        for ln in r.iter_lines():
            if ln: lines.append(ln.decode('utf-8', 'replace'))
            if time.time() - t0 > secs: break
    except Exception as e:
        lines = lines if 'lines' in dir() else []; lines.append(f'(napló vége: {e})')
    print(f'::group::{kind} napló (utolsó 120 sor)'); print('\n'.join(lines[-120:])); print('::endgroup::')


def test_video():
    """Rövid, szabad licencű táncvideó a Wikimedia Commonsról (10 mp, 720p-re vágva)."""
    for q in ['hip hop dance', 'zumba', 'line dance', 'dance workout']:
        u = 'https://commons.wikimedia.org/w/api.php?' + urllib.parse.urlencode(dict(action='query', format='json', generator='search', gsrnamespace=6, gsrlimit=20,
            gsrsearch=q + ' filetype:video', prop='imageinfo', iiprop='url|size|mediatype'))
        try:
            with urllib.request.urlopen(urllib.request.Request(u, headers=UA), timeout=30) as r: d = json.load(r)
        except Exception as e: print('keresés hiba', e); continue
        for p in (d.get('query') or {}).get('pages', {}).values():
            ii = (p.get('imageinfo') or [{}])[0]
            if not (20 <= (ii.get('duration') or 0) <= 400) or ii.get('size', 0) > 120e6: continue
            subprocess.run(['curl', '-sSL', '--retry', '2', '-A', UA['User-Agent'], '-o', '/tmp/t.bin', ii['url']])
            if not os.path.exists('/tmp/t.bin') or os.path.getsize('/tmp/t.bin') < 200_000: continue
            r = subprocess.run(['ffmpeg', '-y', '-loglevel', 'error', '-ss', '5', '-t', '10', '-i', '/tmp/t.bin', '-vf', "scale=-2:'min(720,ih)'", '-r', '30', '-an',
                                '-c:v', 'libx264', '-preset', 'veryfast', '-crf', '23', '/tmp/t.mp4'])
            if r.returncode == 0 and os.path.getsize('/tmp/t.mp4') > 50_000:
                note(f'próbavideó: {p.get("title")}'); return '/tmp/t.mp4'
    return None


def main():
    ap = argparse.ArgumentParser(); ap.add_argument('--test', action='store_true'); a = ap.parse_args()
    tok = os.environ.get('HF_TOKEN', '').strip()
    if not tok: fail('Nincs HF_TOKEN a GitHub-titkok között.')
    from huggingface_hub import HfApi, hf_hub_download
    api = HfApi(token=tok)
    me = api.whoami(); user = me['name']
    note(f'Hugging Face fiók: {user} · PRO: {me.get("isPro")} · token: {(me.get("auth") or {}).get("accessToken", {}).get("role")}')
    try:
        hf_hub_download(REPO, 'model_config.yaml', token=tok)
        note('SAM 3D Body licenc-hozzáférés: OK')
    except Exception as e:
        # nem hiba: a Meta kézzel hagyja jóvá a kérelmet – addig figyelmeztetés, és az napi futás magától telepít, amint megjön
        print('::warning::A SAM 3D Body licenc-kérelme még elbírálás alatt (a Meta kézzel hagyja jóvá). Naponta egyszer újra megnézem, és magától telepítek. ' + str(e)[:160], flush=True)
        return
    sid = f'{user}/{NAME}'
    sha = os.environ.get('GITHUB_SHA', 'helyi')[:12]
    if os.environ.get('GITHUB_EVENT_NAME') == 'schedule':
        try:
            cm = api.list_repo_commits(sid, repo_type='space')[0]
            if sha in (cm.title or '') and api.get_space_runtime(sid).stage == 'RUNNING':
                note(f'A Space már ezzel a kóddal fut ({sha}) – nincs teendő.'); return
        except Exception: pass
    api.create_repo(sid, repo_type='space', space_sdk='gradio', private=True, exist_ok=True)
    api.add_space_secret(sid, 'HF_TOKEN', tok)
    here = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'hf_space')
    api.upload_folder(folder_path=here, repo_id=sid, repo_type='space', ignore_patterns=['__pycache__/*', 'sam3db_src/*'],
                      commit_message=f'Cut The Rug – frissítés a GitHubról ({sha})')
    try:
        api.request_space_hardware(sid, 'zero-a10g'); note('Hardver: ZeroGPU')
    except Exception as e:
        print('hardver-kérés:', str(e)[:300])
    note(f'Space: https://huggingface.co/spaces/{sid} – indul…')
    t0, last = time.time(), ''
    while time.time() - t0 < 45 * 60:
        rt = api.get_space_runtime(sid); st = rt.stage
        if st != last: print(f'{int(time.time()-t0)} mp: {st} ({rt.hardware})', flush=True); last = st
        if st == 'RUNNING': break
        if st in ('BUILD_ERROR', 'RUNTIME_ERROR', 'CONFIG_ERROR', 'NO_APP_FILE'):
            print('runtime.raw:', str(getattr(rt, 'raw', ''))[:900], flush=True)
            logs(sid, tok, 'build'); logs(sid, tok, 'run'); fail(f'A Space nem indult: {st}')
        time.sleep(20)
    else:
        logs(sid, tok, 'build'); logs(sid, tok, 'run'); fail('A Space 45 perc alatt sem indult el.')
    note(f'A Space fut ({int(time.time()-t0)} mp).')
    logs(sid, tok, 'run', 10)
    if not a.test: return
    v = test_video()
    if not v: note('nem találtam próbavideót – a próba kimarad'); return
    from gradio_client import Client, handle_file
    import numpy as np
    t1 = time.time()
    try:
        c = Client(sid, token=tok)
    except TypeError:
        c = Client(sid, hf_token=tok)
    out = c.predict(handle_file(v), api_name='/analyze')
    path = out if isinstance(out, str) else (out.get('path') if isinstance(out, dict) else out[0])
    z = np.load(path)
    ok = z['ok']; k3 = z['kp3d'][ok]
    torso = np.nanmedian(np.linalg.norm(k3[:, [5, 6]].mean(1) - k3[:, [9, 10]].mean(1), axis=-1)) if len(k3) else float('nan')
    acc = np.nanmedian(np.linalg.norm(np.diff(z['kp3d'][:, :17], 2, axis=0), axis=-1)) / max(torso, 1e-6) if len(k3) > 3 else float('nan')
    note(f'PRÓBA: {len(ok)} képkocka, látott táncos: {ok.mean()*100:.0f}%, törzshossz: {torso:.3f} (egység), remegés (gyorsulás/törzs, medián): {acc:.4f}, '
         f'GPU-futás: {float(z["secs"]):.0f} mp, teljes: {time.time()-t1:.0f} mp')
    logs(sid, tok, 'run', 8)


if __name__ == '__main__':
    main()
