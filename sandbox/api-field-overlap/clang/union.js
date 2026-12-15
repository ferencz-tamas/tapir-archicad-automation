// Union of the per-version results (Archicad 28, 29, 30): a field counts when any version's code reaches it.
const fs = require('fs'); const files = process.argv.slice(3); const out = process.argv[2];
const runs = files.map(f => { const [v, p] = f.split('='); return { v, d: JSON.parse(fs.readFileSync(p, 'utf8')) }; });
const base = runs[0].d.map(c => ({ ...c }));
const by = n => runs.map(r => ({ v: r.v, c: r.d.find(x => x.name === n) }));
const res = base.map(c0 => {
  const all = by(c0.name).filter(x => x.c);
  const wf = {}, rf = {}, fv = {}, calls = new Set(); let fns = 0;
  for (const { v, c } of all) {
    for (const [k, f] of Object.entries(c.wf)) { (wf[k] ??= new Set()); f.forEach(x => wf[k].add(x)); (fv[k] ??= new Set()).add(v); }
    for (const [k, f] of Object.entries(c.rf)) { (rf[k] ??= new Set()); f.forEach(x => rf[k].add(x)); }
    c.calls.forEach(x => calls.add(x)); fns = Math.max(fns, c.functions);
  }
  for (const k of Object.keys(wf)) delete rf[k];
  const W = Object.fromEntries(Object.entries(wf).map(([k, v]) => [k, [...v].sort()]));
  const R = Object.fromEntries(Object.entries(rf).map(([k, v]) => [k, [...v].sort()]));
  const vers = runs.map(r => r.v);
  return { name: c0.name, cls: c0.cls, file: c0.file, generic: c0.generic, reads: Object.keys(R).sort(), writes: Object.keys(W).sort(), calls: [...calls].sort(), functions: fns, wf: W, rf: R,
    onlyIn: Object.fromEntries(Object.entries(fv).filter(([k, s]) => s.size < vers.length).map(([k, s]) => [k, [...s]])) };
});
fs.writeFileSync(out, JSON.stringify(res));
const partial = res.reduce((n, c) => n + Object.keys(c.onlyIn).length, 0);
console.log('commands', res.length, 'written fields only in some versions', partial, 'versions', runs.map(r => r.v).join(','));
