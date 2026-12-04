#!/usr/bin/env python3
"""Többnyelvűség – szótárak előállítása a játéknak.

Forrás (tools/i18n/):
  src.json        – a játékos-oldali magyar szövegek: {"s": {szöveg: környezet}, "p": {sablon {0}-val: környezet}}
  ids.json        – azonosító → magyar szöveg (s0001…, p001…)
  batches/bNN.json– fordítási csomagok ({id, hu, hint})
  out/<nyelv>/bNN.json – a fordítások ({id: fordítás}); ellenőrzés: python3 tools/i18n/check.py <nyelv>
  glossary.md     – szójegyzék és stílus a fordításhoz

Kimenet: data/i18n/<nyelv>.json = {"s": {magyar: fordítás}, "p": {magyar sablon: fordított sablon}}.
Ha egy szöveg egy nyelvből hiányzik, az angol fordítás kerül a helyére (különben magyar maradna).

Használat: python3 tools/i18n_build.py
"""
import glob, json, os, re

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
D = os.path.join(ROOT, 'tools', 'i18n')
ids = json.load(open(os.path.join(D, 'ids.json'), encoding='utf-8'))


def load(lang):
    o = {}
    for f in sorted(glob.glob(os.path.join(D, 'out', lang, 'b*.json'))):
        try:
            o.update(json.load(open(f, encoding='utf-8')))
        except Exception as e:
            print('HIBÁS:', f, e)
    return o


def ok(hu, t):
    return isinstance(t, str) and t.strip() and sorted(re.findall(r'\{\d+\}', hu)) == sorted(re.findall(r'\{\d+\}', t))


en = load('en')
os.makedirs(os.path.join(ROOT, 'data', 'i18n'), exist_ok=True)
for lang in sorted(os.listdir(os.path.join(D, 'out'))):
    tr = load(lang)
    S, P, own, fb = {}, {}, 0, 0
    for i, hu in ids.items():
        t = tr.get(i)
        if ok(hu, t):
            own += 1
        else:
            t = en.get(i)
            if not ok(hu, t):
                continue
            fb += 1
        (P if i.startswith('p') else S)[hu] = t
    out = os.path.join(ROOT, 'data', 'i18n', lang + '.json')
    json.dump({'lang': lang, 's': S, 'p': P}, open(out, 'w', encoding='utf-8'), ensure_ascii=False, separators=(',', ':'))
    print(f'{lang}: {own} saját + {fb} angol tartalék / {len(ids)} · {os.path.getsize(out) // 1024} kB')
