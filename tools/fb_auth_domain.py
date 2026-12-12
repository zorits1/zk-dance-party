#!/usr/bin/env python3
"""A Firebase Authentication engedélyezett domainjei közé felveszi az élő oldal címét (pl. cutrug.pages.dev) – idempotens.
Használat (GitHub Actions): SA=<szolgáltatásfiók JSON> python3 tools/fb_auth_domain.py <domain>"""
import json, os, sys
import requests
from google.oauth2 import service_account
from google.auth.transport.requests import Request

dom = sys.argv[1].strip().lower()
info = json.loads(os.environ['SA'])
cr = service_account.Credentials.from_service_account_info(info, scopes=['https://www.googleapis.com/auth/cloud-platform', 'https://www.googleapis.com/auth/firebase'])
cr.refresh(Request())
pid = info.get('project_id', 'zk-dance-party')
u = f'https://identitytoolkit.googleapis.com/admin/v2/projects/{pid}/config'
h = {'Authorization': f'Bearer {cr.token}', 'X-Goog-User-Project': pid}
r = requests.get(u, headers=h, timeout=30)
if not r.ok:
    print(f'::warning::A Firebase Auth beállítás nem olvasható ({r.status_code}): {r.text[:200]} – a domaint kézzel kell felvenni (Authentication → Settings → Authorized domains).'); sys.exit(0)
doms = r.json().get('authorizedDomains', [])
if dom in doms:
    print(f'::notice::Firebase-belépés: {dom} már engedélyezett.'); sys.exit(0)
r = requests.patch(u + '?updateMask=authorizedDomains', headers=h, json={'authorizedDomains': doms + [dom]}, timeout=30)
if r.ok: print(f'::notice::Firebase-belépés: {dom} felvéve az engedélyezett domainek közé.')
else: print(f'::warning::A domain felvétele nem sikerült ({r.status_code}): {r.text[:200]} – kézzel: Authentication → Settings → Authorized domains.')
