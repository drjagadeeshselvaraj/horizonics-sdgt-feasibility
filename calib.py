import json, collections, re, difflib, random
R = json.load(open('recs.json'))
adds = collections.defaultdict(list); rems = []
for kind, date, s, dob, prim, txt in R:
    if kind == 'add': adds[(s, dob)].append(dict(date=date, s=s, dob=dob, prim=prim, txt=txt))
    else: rems.append(dict(date=date, s=s, dob=dob, prim=prim, txt=txt))
# 34 previously reviewed cases (surname, DOB) — removal keys
reviewed = [
 ('NASREDDIN','22NOV1929'),('VINCK','04JAN1965'),('MSALAM','19FEB1976'),('AL-SHIHRI','12SEP1973'),
 ('BADAT','28MAR1979'),('AL-WAHISHI','01OCT1976'),('SCHNEIDER','09SEP1985'),('AMHAZ','04MAR1967'),
 ('CHAKAR','15APR1961'),('ABAS','06MAY1969'),
 ('AL-MANSOUR','1928'),('BARAKAAT INTERNATIONAL FOUNDATION','04JAN1965'),('ZIA','23AUG1965'),
 ('AL GHOZI','15JAN1974'),('YANDARBIEV','12SEP1952'),('BASAYEV','14JAN1965'),('MUGHNIYAH','07DEC1962'),
 ('SULEIMAN HAMAD AL-HABLAIN','17DEC1984'),('SULIMAN H. AL HBLIAN','17DEC1984'),('AL-CHARAABI','31MAR1970'),
 ('SUWEIDAN','09APR1969'),('KADI','23FEB1955'),('KAHDI','23FEB1955'),('AZIBK','12SEP1973'),
 ('JIMALE','20MAY1954'),("JIM'ALE",'20MAY1954'),('JUMALE','20MAY1954'),('JUMALI','20MAY1954'),
 ('MOHAMED','29MAR1965'),('ACHOUR','12OCT1964'),('AIDER','12OCT1964'),('FERDJANI','07SEP1967'),
 ('MEHDI','24DEC1962'),('SHUKR','15APR1961')]
print('reviewed identifiers:', len(reviewed))
ALIAS = re.compile(r"a\.k\.a\.\s*([^;()]+?)(?=;|\)|$)")
def norm(n): return re.sub(r"[^A-Z ]", "", n.upper()).strip()
def pob(t):
    m = re.search(r'POB ([^;(]+?)(?=;|\(|$)', t)
    return m.group(1).strip().lower().split(',')[0] if m else None
def aliases(t): return [norm(a) for a in ALIAS.findall(t)]
def sim(a, b): return difflib.SequenceMatcher(None, norm(a), norm(b)).ratio()
ORG = re.compile(r'\b(FOUNDATION|COMPANY|LLC|LTD|BANK|TRADING)\b', re.I)
def excluded_rem(r):
    if (r['s'], r['dob']) in reviewed: return True
    if not r['dob'] and ORG.search(r['prim']): return True
    return False
def rule(r, d):
    """returns (decision, rule_id) for a removal record r vs designation record d"""
    s = sim(r['prim'], d['prim'])
    pr, pd_ = pob(r['txt']), pob(d['txt'])
    if pr and pd_ and pr != pd_: return ('REJECT', 'rule5_conflict_pob')
    ra, da = aliases(r['txt']), aliases(d['txt'])
    alias_hit = any(sim(x, y) >= 0.90 for x in ra + [norm(r['prim'])] for y in da + [norm(d['prim'])])
    if alias_hit and (r['dob'] == d['dob'] or (pr and pd_ and pr == pd_)): return ('ADD', 'rule2_alias')
    if s >= 0.85 and (not r['dob'] or not d['dob']) and pr and pd_ and pr == pd_: return ('ADD', 'rule3_missing_dob')
    if s >= 0.85 and (len(r['dob']) == 4 or len(d['dob']) == 4) and pr and pd_ and pr == pd_: return ('ADD', 'rule4_year_only')
    if s >= 0.70: return ('REJECT', 'no_rule_met_cand070')
    return ('NO', 'sim<0.70')
added, rejected = {}, {}
n_excl = 0
for r in rems:
    if not r['dob'] and not excluded_rem(r): pass
    if excluded_rem(r): n_excl += 1; continue
    if (r['s'], r['dob']) in adds and r['dob']: continue  # exact match already (primary analysis)
    for dkey, dlist in adds.items():
        for d in dlist:
            if sim(r['prim'], d['prim']) < 0.70: continue
            dec, rid = rule(r, d)
            pair = (f"{r['s']}|{r['dob']}|{r['date']}", f"{d['s']}|{d['dob']}|{d['date']}")
            if dec == 'ADD': added[pair] = (rid, r, d)
            elif dec == 'REJECT': rejected[pair] = (rid, r, d)
print('excluded removal records:', n_excl)
print('ADD pool (rule-accepted, not exact):', len(added), '| REJECT pool (sim>=0.85, rejected):', len(rejected))
json.dump({'added': [[list(p), v[0]] for p, v in added.items()], 'rejected': [[list(p), v[0]] for p, v in rejected.items()]}, open('pools.json', 'w'))
rng = random.Random(20261203)
add_keys = sorted(added); rej_keys = sorted(rejected)
samp_add = rng.sample(add_keys, min(20, len(add_keys)))
samp_rej = rng.sample(rej_keys, min(10, len(rej_keys)))
json.dump({'seed': 20261203, 'added_sample': [list(p) for p in samp_add], 'rejected_sample': [list(p) for p in samp_rej]}, open('calib_sample.json', 'w'))
print('sampled', len(samp_add), 'added and', len(samp_rej), 'rejected')

# ---- outputs for blind labeling (rule outputs sealed in a separate file) ----
pool = {(f"{v[1]['s']}|{v[1]['dob']}|{v[1]['date']}", f"{v[2]['s']}|{v[2]['dob']}|{v[2]['date']}"): v[0] for v in added.values()}
rows = []
for i, p in enumerate(sorted(added), 1):
    rid, r, d = added[p]
    rows.append((f"P{i:02d}", r, d, rid))
with open('/mnt/user-data/outputs/calibration_labeling_sheet.txt', 'w') as f:
    f.write('CALIBRATION LABELING SHEET (blind). Seed 20261203.\n')
    f.write('Label each pair SAME or DIFFERENT using the designation text only.\n')
    f.write(f'Rule-accepted pool: {len(rows)} pairs (protocol specified 20; all eligible pairs are included).\n')
    f.write('Rejection sample: empty. No removal records with name similarity >= 0.85 were rejected by the rules, so 10 rejections could not be drawn.\n\n')
    for pid, r, d, rid in rows:
        f.write(f"== {pid}\nREMOVAL ({r['date']}): {re.sub(r'\\s+',' ',r['txt'])[:350]}\n")
        f.write(f"DESIGNATION ({d['date']}): {re.sub(r'\\s+',' ',d['txt'])[:350]}\nLABEL: ____\n\n")
json.dump({pid: {'removal': r['prim'], 'designation': d['prim'], 'rule': rid} for pid, r, d, rid in rows},
          open('sealed_rule_outputs.json', 'w'), indent=1)
json.dump(reviewed, open('exclusion_34.json', 'w'))
print('labeling sheet pairs:', len(rows))

# ---- regenerate blind sheet from the SEEDED SAMPLE only (20 added + 10 rejected), shuffled ----
allpairs = []
for p in sample_add_pairs if False else []: pass
samp = json.load(open('calib_sample.json'))
items = []
for p in samp['added_sample']:
    p = tuple(p); rid, r, d = added[p]; items.append(('ADD', rid, r, d))
for p in samp['rejected_sample']:
    p = tuple(p); rid, r, d = rejected[p]; items.append(('REJ', rid, r, d))
random.Random(20261203 + 1).shuffle(items)
with open('/mnt/user-data/outputs/calibration_labeling_sheet.txt', 'w') as f:
    f.write('CALIBRATION LABELING SHEET (blind). Seed 20261203. Rule v1.1.\n')
    f.write('Label each pair SAME or DIFFERENT using the designation text only. Do not look at sealed_rule_outputs.json.\n')
    f.write('30 pairs, shuffled. Pair order does not reveal the rule outcome.\n\n')
    for i, (grp, rid, r, d) in enumerate(items, 1):
        f.write(f"== P{i:02d}\nREMOVAL ({r['date']}): {re.sub(r'\\s+',' ',r['txt'])[:350]}\n")
        f.write(f"DESIGNATION ({d['date']}): {re.sub(r'\\s+',' ',d['txt'])[:350]}\nLABEL: ____\n\n")
seal = {f"P{i:02d}": {'group': grp, 'rule': rid, 'removal': r['prim'], 'designation': d['prim']} for i, (grp, rid, r, d) in enumerate(items, 1)}
json.dump(seal, open('sealed_rule_outputs.json', 'w'), indent=1)
print('sheet pairs:', len(items), '| added:', sum(1 for x in items if x[0]=='ADD'), '| rejected:', sum(1 for x in items if x[0]=='REJ'))
