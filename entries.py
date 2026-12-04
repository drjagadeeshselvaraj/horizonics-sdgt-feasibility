import re, glob, collections, json, difflib
exec(open('parse.py').read().split('adds = collections.defaultdict')[0])
recs = []  # (kind, date, surname, dob, text)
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
        flat = re.sub(r'\s+', ' ', body); pos = 0
        for m in TAG.finditer(flat):
            seg = flat[pos:m.start()]; pos = m.end()
            if len(seg) < 5: continue
            s, dob, prim = key(seg)
            if s is None: continue
            recs.append((kind, date, s, dob, prim, seg.strip()[:600]))
json.dump(recs, open('recs.json', 'w'))
print('records', len(recs))
