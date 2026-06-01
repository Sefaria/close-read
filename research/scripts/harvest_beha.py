import json, re, os
from pathlib import Path

CHOSEN = {
    'murmurers': [('1942','תש"ב',161917),('1951','תשי"א',161631),('1963','תשכ"ג',160791)],
    'miriam':    [('1943','תש"ג',162014),('1962','תשכ"ב',161081),('1966','תשכ"ו',161624)],
    'ark':       [('1945','תש"ה',161750),('1956','תשט"ז',161337),('1971','תשל"א',162062)],
    'elders':    [('1946','תש"ו',161572),('1957','תשי"ז',161144)],
    'cloud':     [('1967','תשכ"ז',160556),('1969','תשכ"ט',160759)],
}

HEB_LETTERS = "אבגדהוזחטיכלמנסעפצקרשת"
SEC_RE  = re.compile(r'^([' + HEB_LETTERS + r'])[.׳״\'”]\s+(.+)')
QNUM_RE = re.compile(r'^\s*(\d+)\s*[.)]')

def strip_html(s):
    s = re.sub(r'<br\s*/?>', '\n', s or '')
    s = re.sub(r'<[^>]+>', '', s)
    return s.strip()

def harvest_sheet(sheet_id, year, year_he):
    sheet = json.load(open(f'/tmp/nechama/sheets/{sheet_id}.json'))
    sources = sheet.get('sources', [])
    sections = []; cur = None
    def push():
        nonlocal cur
        if cur is not None: sections.append(cur)
        cur = None
    for src in sources:
        if 'outsideText' in src:
            txt = strip_html(src['outsideText'])
            if not txt: continue
            mo = SEC_RE.match(txt)
            if mo and len(txt) < 100 and '\n' not in txt:
                push()
                cur = {'letter':mo.group(1),'label':txt,'prose':[],'sources':[],'questions':[]}
                continue
            if cur is None:
                cur = {'letter':'_intro','label':'(opening)','prose':[],'sources':[],'questions':[]}
            looks_q = (QNUM_RE.match(txt) or txt.startswith(('הסבר','מה','למה','היכן','האם','מי','מדוע','כיצד','הוכח','נסה'))
                       or '?' in txt or txt.endswith(':'))
            if looks_q and len(txt) < 700: cur['questions'].append(txt)
            else: cur['prose'].append(txt)
        elif 'ref' in src:
            text = src.get('text') or {}
            entry = {'ref':src.get('ref'),
                     'he':strip_html(text.get('he') or '').strip(),
                     'en':strip_html(text.get('en') or '').strip()}
            if cur is None:
                cur = {'letter':'_intro','label':'(opening)','prose':[],'sources':[],'questions':[]}
            cur['sources'].append(entry)
    push()
    return {'sheet_id':sheet_id,'year_g':year,'year_he':year_he,'title':sheet.get('title'),
            'sefaria_url':f'https://www.sefaria.org/sheets/{sheet_id}','sections':sections}

ROOT = Path('/Users/levisrael/sefaria/close_read/research/parshiyot/behaalotcha-harvest')
ROOT.mkdir(parents=True, exist_ok=True)
for theme, picks in CHOSEN.items():
    (ROOT/theme).mkdir(exist_ok=True)
    for year, year_he, sid in picks:
        r = harvest_sheet(sid, year, year_he)
        json.dump(r, open(ROOT/theme/f'{year}.json','w'), ensure_ascii=False, indent=2)
        print(f'{theme}/{year}: {len(r["sections"])} sec, '
              f'{sum(len(s["sources"]) for s in r["sections"])} src, '
              f'{sum(len(s["questions"]) for s in r["sections"])} q')
print('done')
