// Joins the static result with the live measurement of archicad-addon/Test/FieldAudit (Archicad 30, committed run).
const fs = require('fs');
const au = require('../../archicad-addon/Test/FieldAudit/results/field-round-trip.json');
const cl = require(process.argv[2] || './overlap_clang.json');
const byName = Object.fromEntries(cl.map(c => [c.name, c]));
const ALIAS = { API_DoorType: 'API_WindowType', API_LampType: 'API_ObjectType', API_CircleType: 'API_ArcType' };
const key = p => (ALIAS[p.struct] || p.struct) + '.' + p.path;
const gen = au.probes.filter(p => p.pass === 'generic'), typ = au.probes.filter(p => p.pass === 'typed');
const genApplied = new Set(gen.filter(p => p.result === 'applied').map(key));
const staticSet = new Set(byName.SetElementFields ? byName.SetElementFields.writes : []);
let agree = 0, disagree = [], silent = [], both = [], typedOnly = [];
for (const p of typ) {
  const c = byName[p.command]; const k = key(p);
  if (p.result === 'applied') {
    const w = c ? c.writes.includes(k) || c.writes.some(x => x.startsWith(k + '.')) : false;
    if (w) agree++; else disagree.push({ command: p.command, field: k });
    (genApplied.has(k) ? both : typedOnly).push({ command: p.command, field: k });
  } else if (p.silent) silent.push({ command: p.command, field: k, result: p.result, writtenInCode: c ? c.writes.includes(k) : null });
}
const applied = typ.filter(p => p.result === 'applied').length;
const genOnly = [...genApplied].filter(k => !typ.some(p => p.result === 'applied' && key(p) === k)).length;
const out = { archicad: au.archicad, generatedAt: au.generatedAt, probes: { generic: gen.length, typed: typ.length }, genericApplied: genApplied.size, typedApplied: applied,
  validation: { typedAppliedFound: agree, ofTypedApplied: applied, missed: disagree },
  overlapInEffect: { appliedByBoth: both.length, typedOnly: typedOnly.length, genericOnly: genOnly, both },
  silentNoEffect: silent };
fs.writeFileSync('measured.json', JSON.stringify(out, null, 1));
console.log(JSON.stringify({ ...out, overlapInEffect: { ...out.overlapInEffect, both: undefined }, validation: { ...out.validation, missed: out.validation.missed.slice(0, 5) }, silentNoEffect: out.silentNoEffect.slice(0, 3) }, null, 1));
