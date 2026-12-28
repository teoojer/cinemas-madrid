"""Rebuild listings.js and foryou.js from exports of the app's database.
Usage: python3 build.py cinemas.txt info.txt foryou.txt   (one JSON object per line: id, data, version)"""
import json, re, sys, unicodedata

def key(t):
    t = re.sub(r'\([^)]*\)', '', t).lower()
    t = ''.join(c for c in unicodedata.normalize('NFD', t) if not unicodedata.combining(c))
    return re.sub(r'[^a-z0-9]+', '-', t).strip('-')

def rows(p):
    return [json.loads(l) for l in open(p, encoding='utf-8') if l.strip()]

cinemas = [r['data'] for r in rows(sys.argv[1])]
info = rows(sys.argv[2])[0]['data']['m']
fy = {r['id']: r['data'] for r in rows(sys.argv[3])}
n = sum(len(c['sessions']) for c in cinemas)
if len(cinemas) < 10 or n < 50:
    sys.exit(f'Stopped: only {len(cinemas)} cinemas and {n} sessions, nothing written')
for c in cinemas:
    for s in c['sessions']:
        if not s['u'].startswith('https://') or s['f'] not in c['films']:
            sys.exit(f'Stopped: bad session in {c["id"]}: {s}')
on = {key(s['f']) for c in cinemas for s in c['sessions']}
cut = lambda m: {k: v for k, v in (m or {}).items() if k in on}
p = fy['picks']
# the full Letterboxd history ("taste") is private and never goes in these files
you = {'match': cut(fy['match']['m']), 'picks': {k: cut(p.get(k)) for k in ('why', 'pick', 'diff')}, 'info': cut(info)}
def out(f, v, d):
    open(f, 'w', encoding='utf-8').write(f'window.{v}=' + json.dumps(d, ensure_ascii=False).replace('<', '\\u003c') + ';\n')
out('listings.js', 'LISTINGS', cinemas)
out('foryou.js', 'FORYOU', you)
print(len(cinemas), 'cinemas,', n, 'sessions,', len(on), 'films,', len(on - set(info)), 'without a description')
