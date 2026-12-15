"""Merge the per-file results and compute, for every command, the fields it reaches (virtual calls resolved for the command's own class)."""
import sys, os, json, glob
tudir, out = sys.argv[1], sys.argv[2]
old = json.load(open(os.path.join(os.path.dirname(__file__), '..', 'overlap.json')))
funcs, classes, methods, lamowner = {}, {}, {}, {}
errors = {}
for p in sorted(glob.glob(os.path.join(tudir, '*.json'))):
    r = json.load(open(p))
    errors[r['file']] = r['errors']
    for u, f in r['funcs'].items():
        if u not in funcs: funcs[u] = f
    classes.update(r['classes'])
    for lu, ss in r.get('lamowner', {}).items():
        for s_ in ss: lamowner.setdefault(s_, set()).add(lu)
    for (cu, sig, mu, isdef) in r['methods']:
        m = methods.setdefault(cu, {})
        if sig not in m or isdef: m[sig] = (mu, isdef)
owner = {}
for cu, m in methods.items():
    for sig, (mu, _) in m.items(): owner[mu] = (cu, sig)
byname = {}
for cu, c in classes.items(): byname.setdefault(c['name'], []).append(cu)

def chain(cu):
    out, seen, q = [], set(), [cu]
    while q:
        c = q.pop(0)
        if c in seen: continue
        seen.add(c); out.append(c)
        q += classes.get(c, {}).get('bases', [])
    return out

res = []
for o in old:
    cls = o['cls']
    cu = byname.get(cls, [None])[0]
    if cu is None:
        res.append({**{k: o[k] for k in ('name', 'cls', 'file', 'generic')}, 'reads': [], 'writes': [], 'calls': [], 'functions': 0, 'wf': {}, 'rf': {}, 'missing': True}); continue
    ch = chain(cu)
    def resolve(u):
        if u in owner:
            c, sig = owner[u]
            if c in ch:
                for k in ch:
                    e = methods.get(k, {}).get(sig)
                    if e and e[1]: return e[0]
        return u
    roots = []
    for k in ch:
        for sig, (mu, isdef) in methods.get(k, {}).items():
            if sig.startswith('Execute(') and isdef:
                roots.append(mu); break
        if roots: break
    # the command's own constructor and own methods are reached through calls only
    seen, stack = set(), list(roots)
    W, R, OUT, C, WF, RF = set(), set(), set(), set(), {}, {}
    while stack:
        u = resolve(stack.pop())
        if u in seen or u not in funcs: continue
        seen.add(u); f = funcs[u]
        for key, role, line in f['acc']:
            if role in ('r', 'o'):
                RF.setdefault(key, []).append(f['q'])
                if role == 'o': OUT.add(key)
            else:
                WF.setdefault(key, []).append(f['q'])
        # a mask bit marks a field the function also assigns; count it only when no assignment to a member of that name is seen in the function
        assigned = {k.split('.')[-1] for k, r_, _ in f['acc'] if r_ == 'w'}
        for key in f['masks']:
            if key.split('.')[-1] not in assigned: WF.setdefault(key, []).append(f['q'])
        C.update(x for x in f['api'] if not x.startswith('ACAPI::Result') and 'operator' not in x)
        stack.extend(f['calls'])
        for s_ in f.get('cb', []): stack.extend(lamowner.get(s_, ()))
    for k in WF: WF[k] = sorted(set(WF[k]))
    for k in RF: RF[k] = sorted(set(RF[k]))
    writes = sorted(WF); reads = sorted(k for k in RF if k not in WF)
    res.append({'name': o['name'], 'cls': cls, 'file': o['file'], 'generic': o['generic'], 'reads': reads, 'writes': writes, 'calls': sorted(C),
                'functions': len(seen), 'wf': WF, 'rf': {k: v for k, v in RF.items() if k not in WF}, 'passedByAddressOrRef': sorted(OUT), 'roots': len(roots)})
json.dump(res, open(out, 'w'), indent=0)
print('commands', len(res), 'no root', sum(1 for r in res if not r.get('roots') and not r.get('missing')), 'missing class', sum(1 for r in res if r.get('missing')),
      'with fields', sum(1 for r in res if r['reads'] or r['writes']), 'files with errors', {k: v for k, v in errors.items() if v})
