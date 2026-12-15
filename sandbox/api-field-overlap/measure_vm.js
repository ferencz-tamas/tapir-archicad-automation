// Joins the field audit runs the VM test session made (read only; _local/ is git-ignored and never committed) with the static result.
const fs = require('fs'), path = require('path');
const root = path.join(__dirname, '..', '..', '_local', 'vm-test');
const runs = [['AC30 (VM, 13 Dec)', 'results-AC30/c4-fields-30-full.json'], ['AC29 (VM, 14 Dec)', 'results-AC29/v3-fields-29.json'], ['AC29 more types (VM, 14 Dec)', 'results-AC29/w2-fields-extra1-29.json'], ['AC30 refresh (VM, 15 Dec)', 'V:/results/c5-fields-30-refresh.json'], ['AC29 refresh (VM, 15 Dec)', 'V:/results/c6-fields-29-refresh.json'], ['AC30 more types refresh (VM, 15 Dec)', 'V:/results/c7b-fields-30-extra.json']];
const au = require('../../archicad-addon/Test/FieldAudit/results/field-round-trip.json');
const t2s = { Window: 'API_WindowType', Door: 'API_WindowType', Lamp: 'API_ObjectType', Object: 'API_ObjectType', Circle: 'API_ArcType' };
for (const p of au.probes) if (p.elementType && p.struct) t2s[p.elementType] = t2s[p.elementType] || p.struct;
const ALIAS = { API_DoorType: 'API_WindowType', API_LampType: 'API_ObjectType', API_CircleType: 'API_ArcType' };
const cl = JSON.parse(fs.readFileSync('./overlap_clang.json', 'utf8')); const byName = Object.fromEntries(cl.map(c => [c.name, c]));
const out = [];
for (const [label, f] of runs) {
  const fp = path.isAbsolute(f) || /^[A-Za-z]:/.test(f) ? f : path.join(root, f); if (!fs.existsSync(fp)) continue;
  const rows = JSON.parse(fs.readFileSync(fp, 'utf8')).rows.filter(x => x.pass && x.type);
  const struct = x => ALIAS[t2s[x.type]] || t2s[x.type] || ('API_' + x.type + 'Type');
  const gen = rows.filter(x => x.pass === 'generic'), typ = rows.filter(x => x.pass === 'typed');
  const genApplied = new Set(gen.filter(x => x.result === 'applied').map(x => struct(x) + '.' + x.key));
  let found = 0, tot = 0; const missed = []; let both = 0; const silent = [];
  for (const x of typ) {
    const c = byName[x.command]; if (!c) continue; const k = struct(x) + '.' + x.key;
    if (x.result === 'applied') { tot++; const w = c.writes.some(y => y === k || y.startsWith(k + '.') || y.endsWith('.' + x.key)); if (w) found++; else missed.push(x.command + ' ' + k); if (genApplied.has(k)) both++; }
    else if (x.result === 'no effect') silent.push({ command: x.command, field: k, writtenInCode: c.writes.some(y => y === k || y.endsWith('.' + x.key)) });
  }
  out.push({ label, probes: rows.length, generic: gen.length, genericApplied: genApplied.size, typed: typ.length, typedApplied: tot, found, both, missed, silent });
}
// what changed between runs (same type, command, key, pass)
const load = f => { const m = new Map(); for (const x of JSON.parse(fs.readFileSync(/^[A-Za-z]:/.test(f) ? f : path.join(root, f), 'utf8')).rows) if (x.result && x.pass) m.set([x.type, x.command, x.key, x.pass].join('|'), x.result); return m; };
const cmp = (fa, fb, label) => { const a = load(fa), b = load(fb), ch = []; for (const k of new Set([...a.keys(), ...b.keys()])) if (a.get(k) !== b.get(k)) { const [t, c, key, pass] = k.split('|'); ch.push({ type: t, command: c, key, pass, from: a.get(k) || '-', to: b.get(k) || '-' }); } return { label, changes: ch }; };
const diffs = [cmp('results-AC30/c4-fields-30-full.json', 'V:/results/c5-fields-30-refresh.json', 'AC30: 13 Dec to 15 Dec'), cmp('V:/results/c5-fields-30-refresh.json', 'V:/results/c6-fields-29-refresh.json', 'AC30 to AC29 (both 15 Dec)')];
fs.writeFileSync('measured_vm.json', JSON.stringify(out, null, 1)); fs.writeFileSync('measured_vm_diffs.json', JSON.stringify(diffs, null, 1));
for (const d of diffs) console.log(d.label + ': ' + d.changes.length + ' changed');
console.log(out.map(o => `${o.label}: probes ${o.probes}, generic applied ${o.genericApplied}, typed applied ${o.typedApplied}, found in code ${o.found}/${o.typedApplied}, both ${o.both}, silent ${o.silent.length}, missed ${o.missed.join('; ')}`).join('\n'));
