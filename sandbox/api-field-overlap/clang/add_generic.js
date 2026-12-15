// Adds the fields behind GetElementFields / SetElementFields / GetElementFieldDefinitions to the result.
// They reach a field by its offset in archicad-addon/Sources/ElementFieldTable.cpp, not as a struct member,
// so the compiler analysis cannot see them: every row of the table (newest Archicad it has) counts as touched.
const fs = require('fs'), path = require('path');
const inFile = process.argv[2];
const t = fs.readFileSync(path.join(__dirname, '..', '..', '..', 'archicad-addon', 'Sources', 'ElementFieldTable.cpp'), 'utf8').split('\n');
// the last version block of the file
let start = 0; t.forEach((l, i) => { if (/^#(if|elif) defined \(ServerMainVers_/.test(l)) start = i; });
const ALIAS = { API_DoorType: 'API_WindowType', API_LampType: 'API_ObjectType', API_CircleType: 'API_ArcType' }; // using X = Y in the DevKit
const all = new Set(), writable = new Set(); let version = (t[start + 1] || '').replace('// ', '');
const re = /^\s*\{ "([^"]+)", TF_OFF \((\w+), ([\w.\[\]]+)\), TF_SIZE \([^)]*\), FieldKind::(\w+), (true|false),/;
for (let i = start; i < t.length; i++) { const m = t[i].match(re); if (!m) continue; const key = (ALIAS[m[2]] || m[2]) + '.' + m[3]; all.add(key); if (m[5] === 'false') writable.add(key); }
const res = JSON.parse(fs.readFileSync(inFile, 'utf8'));
const mk = (keys, fn) => Object.fromEntries([...keys].map(k => [k, [fn]]));
for (const c of res) {
  if (c.name === 'GetElementFields' || c.name === 'GetElementFieldDefinitions') { const rf = mk(all, 'ElementFieldTable'); Object.assign(c.rf, rf); c.reads = [...new Set([...c.reads, ...all])].sort(); c.viaTable = 'reads all ' + all.size; }
  if (c.name === 'SetElementFields') {
    const wf = mk(writable, 'ElementFieldTable'); for (const [k, v] of Object.entries(wf)) { c.wf[k] = [...(c.wf[k] || []), ...v]; delete c.rf[k]; }
    const rf = mk([...all].filter(k => !writable.has(k)), 'ElementFieldTable'); for (const [k, v] of Object.entries(rf)) if (!c.wf[k]) c.rf[k] = [...(c.rf[k] || []), ...v];
    c.writes = Object.keys(c.wf).sort(); c.reads = Object.keys(c.rf).filter(k => !c.wf[k]).sort(); c.viaTable = `writes ${writable.size} of ${all.size}`;
  }
}
fs.writeFileSync(inFile, JSON.stringify(res));
fs.writeFileSync(path.join(path.dirname(inFile), 'field_table.json'), JSON.stringify({ version, fields: all.size, writable: writable.size }));
console.log('table', version, 'fields', all.size, 'writable', writable.size);
