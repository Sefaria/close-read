import json, re, os, urllib.request, time

INV_DIR = '/tmp/nechama/sheets'
os.makedirs(INV_DIR, exist_ok=True)

d = json.load(open('/tmp/nechama/all-sheets.json'))
beha = [s for s in d['sheets'] if any(
    isinstance(t, dict) and t.get('slug') == 'parashat-behaalotcha' for t in (s.get('topics') or [])
)]

def fetch(sid):
    fp = f'{INV_DIR}/{sid}.json'
    if os.path.exists(fp):
        return json.load(open(fp))
    req = urllib.request.Request(
        f'https://www.sefaria.org/api/sheets/{sid}',
        headers={'User-Agent': 'Mozilla/5.0'})
    with urllib.request.urlopen(req, timeout=30) as r:
        data = r.read().decode()
    open(fp, 'w').write(data)
    time.sleep(0.25)
    return json.loads(data)

def strip_html(s):
    return re.sub(r'<[^>]+>', ' ', s or '').strip()

HEB_LETTERS = "אבגדהוזחטיכלמנסעפצקרשת"
SEC_RE = re.compile(r'^([' + HEB_LETTERS + r'])[.׳״\'”]\s+(.+)')

results = []
for s in beha:
    sid = s['id']
    try:
        sheet = fetch(sid)
    except Exception as e:
        print(f'FAIL {sid}: {e}'); continue
    headers = []
    for src in sheet.get('sources', []):
        if 'outsideText' in src:
            txt = strip_html(src['outsideText'])
            txt = re.sub(r'^[\s‎‏]+', '', txt)
            m = SEC_RE.match(txt)
            if m and len(txt) < 110 and '\n' not in src['outsideText']:
                headers.append(txt[:120])
    g_year = None
    m = re.search(r'(\d{4})', s.get('summary', '') or '')
    if m: g_year = int(m.group(1))
    # extract sub-topic from title (after the dash)
    title = s['title']
    subtopic = title.split(' - ',1)[1] if ' - ' in title else ''
    results.append({'id': sid, 'title': title, 'subtopic': subtopic,
                    'g_year': g_year, 'headers': headers,
                    'num_sources': len(sheet.get('sources', []))})

results.sort(key=lambda r: (r['g_year'] or 9999, r['id']))
json.dump(results, open('/tmp/nechama/beha-inventory.json','w'), ensure_ascii=False, indent=2)
print(f'wrote {len(results)} entries\n')
for r in results:
    print(f"{r['g_year']} | id {r['id']} | {r['subtopic']}")
    print(f"  sources:{r['num_sources']} sections:{len(r['headers'])}")
    for h in r['headers']:
        print(f"    - {h}")
