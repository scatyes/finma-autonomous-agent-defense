import sys, json, time, urllib.request, urllib.error, concurrent.futures
URL = 'http://127.0.0.1:8443'
KEY = sys.argv[1]
def gonder(i):
    h = {'Content-Type': 'application/json', 'X-FINMA-API-Key': KEY}
    ep = URL + ('/v1/inspect' if i < 150 else '/v1/egress-check')
    b = json.dumps({'agent_id': f'vetra-iq-arac-{i}', 'payload': 'Vetra IQ arac telemetri verisi normal seyir'} if i < 150 else {'url': 'http://127.0.0.1:22'}).encode()
    try:
        with urllib.request.urlopen(urllib.request.Request(ep, data=b, headers=h), timeout=10) as r: return r.status
    except urllib.error.HTTPError as e: return e.code
    except Exception as e: return str(e)
t0 = time.time()
with concurrent.futures.ThreadPoolExecutor(max_workers=20) as ex: res = list(ex.map(gonder, range(200)))
sure = round(time.time() - t0, 2)
with urllib.request.urlopen(urllib.request.Request(URL + '/v1/audit/verify', headers={'X-FINMA-API-Key': KEY})) as vr: audit = json.loads(vr.read().decode())
print(f'Sure: {sure} sn | 200 OK: {res.count(200)}/150 | 403 SSRF: {res.count(403)}/50 | 429 Limit: {res.count(429)}')
print('Audit:', audit)