import re, glob, collections, json
files = sorted(glob.glob('n_sdn*.txt')) + ['n_sd08.txt']
TAG = re.compile(r'\(individual\)\s*\[[^\]\n]{0,40}?SDGT[^\]\n]{0,40}?\]\.?')
def key(seg):
    seg = seg.strip()
    base = re.split(r'(?i)SDN list:', seg)[-1]
    prim = base.split('(')[0].strip()
    if not re.match(r"^[A-Z][A-Z'\-\. ]+,", prim):
        return None, None, prim[:80]
    surname = prim.split(',')[0].strip().upper()
    dob = re.search(r'DOB\s+([0-9A-Za-z ]{4,14}?)(?=;|\)|,)', seg)
    d = ''
    if dob:
        raw = re.sub(r'\s+', ' ', dob.group(1)).strip().upper()
        mm = re.match(r'(\d{1,2}) ([A-Z]{3}) (\d{4})$', raw)
        d = f"{int(mm.group(1)):02d}{mm.group(2)}{mm.group(3)}" if mm else re.sub(r'\s+', '', raw)
    return surname, d, prim[:80]
adds = collections.defaultdict(list); rems = []
for f in files:
    t = open(f, encoding='utf-8', errors='replace').read()
    parts = re.split(r'(?m)^(\d{2}/\d{2}/\d{2}):\s+', t)
    for i in range(1, len(parts), 2):
        date, body = parts[i], parts[i+1]
        head = re.sub(r'\s+', ' ', body[:300])
        if not re.search(r'SDGT', body[:1500]): continue
        if re.search(r'\bremoved\b|\bdeleted\b|deletions', head): kind = 'rem'
        elif re.search(r'\badded\b', head): kind = 'add'
        else: continue
        flat = re.sub(r'\s+', ' ', body)
        pos = 0
        for m in TAG.finditer(flat):
            seg = flat[pos:m.start()]
            pos = m.end()
            if len(seg) < 5: continue
            s, d, prim = key(seg)
            if s is None: continue
            if kind == 'add': adds[(s, d)].append((date, prim))
            else: rems.append((date, s, d, prim))
print('add keys', len(adds), 'with DOB', sum(1 for k in adds if k[1]))
print('removal entries', len(rems), 'with DOB', sum(1 for r in rems if r[2]))
json.dump({'adds': [[k[0], k[1], v[0][0], v[0][1]] for k, v in adds.items()], 'rems': rems}, open('parsed.json', 'w'))
