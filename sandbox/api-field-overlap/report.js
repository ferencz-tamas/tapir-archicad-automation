// Complete report: nothing filtered out of the data files; the Markdown lists every row of every table.
const fs = require('fs'), pth = require('path'); const MODE = process.env.MODE || 'text'; const DIR = process.env.OUT || '.'; fs.mkdirSync(DIR, { recursive: true }); const OUTF = n => pth.join(DIR, n); const cmds = require(MODE === 'clang' ? './overlap_clang.json' : './overlap.json');
const typeNames = new Set(); for (const c of cmds) for (const k of [...c.reads, ...c.writes]) { const m = k.match(/^(API_\w+Type)\./); if (m) typeNames.add(m[1]); }
const lower = {}; for (const t of typeNames) lower[t.slice(4, -4).toLowerCase()] = t;
const norm = k => { const m = k.match(/^API_Element\.(\w+)\.(.+)$/); return m && lower[m[1].toLowerCase()] ? lower[m[1].toLowerCase()] + '.' + m[2] : k; };
const remap = o => { const r = {}; for (const [k, v] of Object.entries(o)) (r[norm(k)] ??= []).push(...v); return r; };
for (const c of cmds) { c.wf = remap(c.wf); c.rf = remap(c.rf); c.writes = Object.keys(c.wf); c.reads = Object.keys(c.rf).filter(k => !c.wf[k]); }
const GEN = new Set(['GetElementFields', 'SetElementFields', 'GetElementFieldDefinitions']);
const use = {};
const U = k => (use[k] ??= { r: new Set(), w: new Set(), wfn: new Set(), rfn: new Set() });
for (const c of cmds) { for (const k of c.writes) U(k).w.add(c.name); for (const k of c.reads) U(k).r.add(c.name); for (const [k, f] of Object.entries(c.wf)) f.forEach(x => U(k).wfn.add(x)); for (const [k, f] of Object.entries(c.rf)) if (!c.wf[k]) f.forEach(x => U(k).rfn.add(x)); }
const total = k => new Set([...use[k].r, ...use[k].w]).size;
const PLUMB = 30; // only a label now: fields touched by more than 30 commands are marked, never removed
const plumbing = k => /\.header(\.|$)/.test(k) || total(k) > PLUMB || /^API_(Coord|Coord3D|Guid|Elem_Head|DatabaseInfo|StoryInfo|ProjectInfo|PolyArc|Box|Box3D|Sector|Tranmat|Vector3D|Vector|Attr_Head|RGBColor|EditPars)\b/.test(k);
const verb = n => n.replace(/^(Get|Set|Create|Modify|Delete|Recreate|Update|Convert|Add|Remove|Rename|Move|Place|Apply|Open|Close|Clear|Change|Reorder|Copy)/, '');
const fnsOf = (c, k) => new Set([...(c.wf[k] || []), ...(c.rf[k] || [])]);
const esc = s => '"' + String(s).replace(/"/g, '""') + '"';
const csv = (name, head, rows) => fs.writeFileSync(name, [head.join(','), ...rows.map(r => r.map(esc).join(','))].join('\n'));

// ---- pairs over ALL commands and ALL fields ----
const pairs = [];
for (let i = 0; i < cmds.length; i++) for (let j = i + 1; j < cmds.length; j++) {
  const A = cmds[i], B = cmds[j];
  const wA = new Set(A.writes), wB = new Set(B.writes), rA = new Set([...A.reads, ...A.writes]), rB = new Set([...B.reads, ...B.writes]);
  const shW = A.writes.filter(k => wB.has(k));
  const shAll = [...rA].filter(k => rB.has(k));
  if (!shAll.length) continue;
  const sepW = shW.filter(k => { const fa = fnsOf(A, k), fb = fnsOf(B, k); for (const f of fa) if (fb.has(f)) return false; return true; });
  const shareW = shW.filter(k => !sepW.includes(k));
  const shR = shAll.filter(k => !wA.has(k) && !wB.has(k));
  const mixed = shAll.filter(k => (wA.has(k) !== wB.has(k)));
  pairs.push({ a: A.name, b: B.name, genA: GEN.has(A.name), genB: GEN.has(B.name), same: verb(A.name) === verb(B.name),
    sepW, shareW, shR, mixed, shAll: shAll.length, sepWdom: sepW.filter(k => !plumbing(k)), jac: shAll.length / (rA.size + rB.size - shAll.length) });
}
csv(OUTF('pairs_all.csv'), ['commandA', 'commandB', 'sameThingDifferentVerb', 'sharedFieldsTotal', 'writtenByBoth_separateCode', 'writtenByBoth_sharedCode', 'readByBoth', 'writtenByOneReadByOther', 'jaccard', 'separateCodeFields'],
  pairs.map(p => [p.a, p.b, p.same, p.shAll, p.sepW.length, p.shareW.length, p.shR.length, p.mixed.length, p.jac.toFixed(3), p.sepW.join(' ')]));

// ---- fields ----
const fieldRows = Object.keys(use).sort().map(k => { const u = use[k]; return [k, plumbing(k) ? 'plumbing' : 'setting', u.w.size, u.r.size, u.wfn.size, [...u.w].join(' '), [...u.r].join(' '), [...u.wfn].join(' ')]; });
csv(OUTF('fields.csv'), ['field', 'class', 'commandsWriting', 'commandsReadingOnly', 'functionsWriting', 'writers', 'readersOnly', 'writerFunctions'], fieldRows);
// ---- commands ----
csv(OUTF('commands.csv'), ['command', 'file', 'genericFieldTable', 'functionsReached', 'fieldsWritten', 'fieldsReadOnly', 'acapiCalls'], cmds.map(c => [c.name, c.file, GEN.has(c.name), c.functions, c.writes.join(' '), c.reads.join(' '), c.calls.join(' ')]));
// ---- ACAPI calls ----
const calls = {}; for (const c of cmds) for (const k of c.calls) (calls[k] ??= []).push(c.name);
csv(OUTF('acapi_calls.csv'), ['call', 'commands', 'names'], Object.entries(calls).sort((a, b) => b[1].length - a[1].length).map(([k, v]) => [k, v.length, v.join(' ')]));

// ---- Markdown ----
const L = []; const P = s => L.push(s);
const T = (h, rows) => { P('| ' + h.join(' | ') + ' |'); P('|' + h.map(() => '---').join('|') + '|'); rows.forEach(r => P('| ' + r.join(' | ') + ' |')); P(''); };
const code = xs => xs.map(x => '`' + x + '`').join(', ');
const noField = cmds.filter(c => !c.reads.length && !c.writes.length);
const withW = cmds.filter(c => c.writes.length);
const settingW = Object.keys(use).filter(k => !plumbing(k) && use[k].w.size);
const sep = pairs.filter(p => p.sepW.length);
const sepSetting = sep.filter(p => p.sepWdom.length);
const crossSet = sepSetting.filter(p => !p.same && !p.genA && !p.genB).sort((a, b) => b.sepWdom.length - a.sepWdom.length || b.jac - a.jac);
const sameSet = sepSetting.filter(p => p.same).sort((a, b) => b.sepWdom.length - a.sepWdom.length);
const genSet = sepSetting.filter(p => p.genA || p.genB).sort((a, b) => b.sepWdom.length - a.sepWdom.length);
const twinSet = pairs.filter(p => !p.same && !p.sepW.length && p.shareW.filter(k => !plumbing(k)).length >= 1 && p.jac >= 0.5).sort((a, b) => b.shareW.length - a.shareW.length);
const multiFn = Object.keys(use).filter(k => use[k].wfn.size >= 2).sort((a, b) => use[b].wfn.size - use[a].wfn.size);
const struct = {}; for (const k of Object.keys(use)) { const s = k.match(/^(\w+)/)[1]; const o = (struct[s] ??= { fields: 0, w: new Set(), r: new Set(), multi: 0 }); o.fields++; use[k].w.forEach(x => o.w.add(x)); use[k].r.forEach(x => o.r.add(x)); if (use[k].wfn.size >= 2) o.multi++; }
const structs = Object.entries(struct).sort((a, b) => b[1].w.size - a[1].w.size || b[1].fields - a[1].fields);
const plumbFields = Object.keys(use).filter(plumbing).sort((a, b) => total(b) - total(a));

P('# Tapir commands that reach the same Archicad API fields'); P('');
P((MODE === 'clang' ? 'Compiler-based analysis (libclang, the real C++ AST, Archicad 30 DevKit) of `archicad-addon/Sources/*.cpp`. Made by `sandbox/api-field-overlap/clang/` (`run_all.py`, `merge.py`) and `report.js` (`MODE=clang node report.js`).' : 'Complete static analysis of `archicad-addon/Sources/*.cpp`. Made by `sandbox/api-field-overlap/analyze.js` and `report.js` (no Archicad needed: `node analyze.js && node report.js`).')+' **Nothing is left out of the data**: the CSV files hold every command, every field, every command pair that shares a field and every Archicad API call; this page prints every row of each table.'); P('');
P('Files: `commands.csv` (all ' + cmds.length + ' commands, their fields and API calls), `fields.csv` (all ' + Object.keys(use).length + ' fields with their readers, writers and writer functions), `pairs_all.csv` (all ' + pairs.length + ' command pairs that share at least one field, split by shared / separate code), `acapi_calls.csv` (every `ACAPI_*` call and who makes it), `overlap.json` (raw), `report.json`.'); P('');
P('## Method'); P('');
P(`- Every one of the ${cmds.length} registered commands: its \`Execute\` (creation commands also the hooks of their class and base class), followed through the add-on's own helper functions.`);
P('- In that code every member of an `API_*` struct that is accessed. **Write** = an assignment, or `ACAPI_ELEMENT_MASK_SET (mask, API_WallType, member)`; anything else is a **read**. `element.wall.x` and `const API_WallType& wall … wall.x` are both `API_WallType.x`.');
P('- Two commands **overlap** on a field when both access it. The overlap is **shared code** when a function that touches the field is reached by both (one `ApplyWallDetails` behind `CreateWalls` and `ModifyWalls`: by design), and **separate code** when each has its own function that writes it (the case that can drift apart or be merged).');
P(`- A field touched by more than ${PLUMB} commands, a \`header\` member, or a basic type such as coordinates or colours is labelled **plumbing** (guid, index, typeID …). It is not removed: the tables count it in the "all fields" columns, and the sections for settings list only the fields that are not plumbing, because a guid written by 100 commands says nothing about a duplicated setting. Section 8 lists the plumbing fields themselves.`);
P('- The three generic commands (`GetElementFields`, `SetElementFields`, `GetElementFieldDefinitions`) reach every field through the field table (`ElementFieldTable.cpp`). They are analysed like all others and shown apart in section 4.');
P('- Limits: a text analysis. A field reached through an alias, a macro, a function name that exists twice, or the generic field table can be missed or over-counted. A getter that fills a struct only as the lookup key of an API call (`definition.guid = …`) counts as a write of that field, so identifier fields (`guid`, `index`, `typeID`) show getters among the writers; element settings (wall, slab, openings) are not affected. Commands with no `API_*` access are listed in section 7.'); P('');
P('## Numbers'); P('');
T(['', ''], [['Commands analysed', cmds.length], ['…with at least one field access', cmds.length - noField.length], ['…that write a field', withW.length], ['…with no `API_*` field access found', noField.length], ['Fields seen (all)', Object.keys(use).length], ['…of which plumbing', plumbFields.length], ['…written at all', Object.keys(use).filter(k => use[k].w.size).length], ['Settings (not plumbing) written by 2+ commands', settingW.filter(k => use[k].w.size >= 2).length], ['Fields written by 2+ separate functions (all)', multiFn.length], ['Command pairs sharing at least one field', pairs.length], ['…writing a common field in separate code (all fields)', sep.length], ['…writing a common setting in separate code', sepSetting.length + ` (different things: ${crossSet.length}, one thing in different verbs: ${sameSet.length}, with a generic command: ${genSet.length})`], ['Archicad API calls (`ACAPI_*`) used', Object.keys(calls).length]]);

const row = p => [p.a, p.b, p.sepWdom.length, p.sepW.length, p.shareW.length, code(p.sepWdom.slice(0, 4)) + (p.sepWdom.length > 4 ? ` … +${p.sepWdom.length - 4}` : '')];
const H = ['Command A', 'Command B', 'Settings (separate code)', 'All fields (separate code)', 'Fields (shared code)', 'Fields (first 4; full list in pairs_all.csv)'];
P(`## 1. Different commands that write the same settings in separate code (${crossSet.length} pairs)`); P(''); P('Not Get/Set/Create/Modify of one thing, not a generic command. All pairs, most shared settings first.'); P('');
T(H, crossSet.map(row));
P(`## 2. Create / Modify / Set… of one thing with separate code (${sameSet.length} pairs)`); P(''); P('The same thing written by two functions that have nothing in common: no shared `Apply…` function. All pairs.'); P('');
T(H, sameSet.map(row));
P(`## 3. Twins: same settings through shared code (${twinSet.length} pairs)`); P(''); P('Different commands, at least half of their fields in common, written by a function both use. Not duplicates; candidates for one component.'); P('');
T(['Command A', 'Command B', 'Shared fields', 'Written via shared code', 'Jaccard'], twinSet.map(p => [p.a, p.b, p.shAll, p.shareW.length, p.jac.toFixed(2)]));
P(`## 4. The generic field commands against the typed commands (${genSet.length} pairs)`); P(''); P('`SetElementFields` / `GetElementFields` reach any field of any element. Pairs where one of them and a typed command write the same setting in separate code.'); P('');
if (!genSet.length) P('None in this mode: the analysis sees no direct `API_*` member access in the three generic commands, because they read and write through the offset table of `ElementFieldTable.cpp`. They can write every field of every typed command; that overlap is by design and cannot be listed per field by a text analysis (the table itself is the list: `archicad-addon/Sources/ElementFieldTable.cpp`).\n'); else T(H, genSet.map(row));
const setEF = cmds.find(c => c.name === 'SetElementFields');
let tblRows = [];
if (setEF && setEF.viaTable) {
  const tw = new Set(setEF.writes); const tstructs = new Set([...tw].map(k => k.split('.')[0]));
  for (const c of cmds.filter(x => !GEN.has(x.name))) { if (c.name === 'SetElementFields') continue; const w = c.writes.filter(k => !plumbing(k) && tstructs.has(k.split('.')[0])); if (!w.length) continue; const inT = w.filter(k => tw.has(k)); const out = w.filter(k => !tw.has(k)); tblRows.push([c.name, w.length, inT.length, Math.round(100 * inT.length / w.length) + '%', out.length, code(out.slice(0, 4)) + (out.length > 4 ? ' … +' + (out.length - 4) : '')]); }
  tblRows.sort((a, b) => b[4] - a[4] || b[1] - a[1]);
}
P('## 4b. What SetElementFields can write of each command\'s settings (' + tblRows.length + ' commands)'); P('');
if (tblRows.length) { P('The table behind the generic commands (' + JSON.stringify(setEF.viaTable) + ' fields, newest Archicad) against the settings each typed command writes in the structs the table covers. "Only in the command" are written by the command but not by the table: no generic way to set them.'); P(''); T(['Command', 'Settings written', 'Also in SetElementFields', 'Share', 'Only in the command', 'Those (first 4)'], tblRows); } else P('Not available in this mode.\n');
const multiSet = multiFn.filter(k => !plumbing(k));
P(`## 5. Settings written by two or more separate functions (${multiSet.length})`); P(''); P('Every setting (not plumbing) that has more than one writer function, most functions first. `fields.csv` has the function names.'); P('');
T(['Field', 'Writer functions', 'Writer commands', 'Commands'], multiSet.map(k => ['`' + k + '`', use[k].wfn.size, use[k].w.size, [...use[k].w].join(', ')]));
P(`## 6. Every struct: fields, writers, readers (${structs.length})`); P('');
T(['Struct', 'Fields', 'Written by (commands)', 'Read only by (commands)', 'Fields with 2+ writer functions', 'Writer commands'], structs.map(([s, v]) => ['`' + s + '`', v.fields, v.w.size, [...v.r].filter(x => !v.w.has(x)).length, v.multi, [...v.w].join(', ')]));
P(`## 7. Commands with no \`API_*\` field access found (${noField.length})`); P(''); P('Mostly commands that only call an API function with ids or JSON, work on files, or reach fields through the generic table. Listed so that nothing is silently missing from the analysis.'); P('');
T(['Command', 'File', 'Archicad API calls'], noField.map(c => [c.name, c.file, c.calls.slice(0, 5).join(', ') + (c.calls.length > 5 ? ` … +${c.calls.length - 5}` : '') || '-']));
P(`## 8. Plumbing fields (${plumbFields.length})`); P(''); P('Touched by more than ' + PLUMB + ' commands or part of a `header`/basic type. Overlap on these is expected.'); P('');
T(['Field', 'Commands writing', 'Commands reading only'], plumbFields.map(k => ['`' + k + '`', use[k].w.size, [...use[k].r].filter(x => !use[k].w.has(x)).length]));
P(`## 9. Shared Archicad API calls (${Object.keys(calls).length})`); P(''); P('Every `ACAPI_*` call and how many commands make it (names in `acapi_calls.csv`).'); P('');
T(['Call', 'Commands', 'First 6'], Object.entries(calls).sort((a, b) => b[1].length - a[1].length).map(([k, v]) => ['`' + k + '`', v.length, v.slice(0, 6).join(', ')]));
if (MODE === 'clang') for (let i = 0; i < L.length; i++) {
  if (L[i].startsWith('- Every one of the')) L[i] = '- Every one of the ' + cmds.length + ' registered commands: its `Execute`, resolved for the command\'s own class (a virtual call such as `SetTypeSpecificParameters` goes to that class\'s override, not to every override), followed through every function it calls, also through function references and lambdas.';
  if (L[i].startsWith('- In that code every member')) L[i] = '- The source is parsed by clang (libclang 18) with the compile flags CMake writes for Archicad 30, so every access is a resolved member of a resolved struct: aliases, references, casts, macros and overloads are what the compiler sees. A **write** is an assignment (`=`, `+=`, `++`), the first byte of the field marked by `ACAPI_ELEMENT_MASK_SET (mask, Type, member)`; anything else is a **read**, also passing the field by address or non-const reference to a function (an API call that may fill it; listed as `passedByAddressOrRef` in `overlap_clang.json`, not counted as a write). Fields are named by their declaring struct, so `element.wall.begC` and `wall.begC` are one field `API_WallType.begC`.';
  if (L[i].startsWith('- Limits:')) L[i] = '- Limits: the code is parsed for Archicad 30 on Windows, so code inside `#if` for other versions or for macOS is not seen (the compiler\'s AST holds only the active branch). Calls through a function pointer or `std::function` that is not a lambda written in place are not followed. Fields reached by offset through `ElementFieldTable.cpp` (the generic commands) are not struct member accesses. Three files report one harmless compile error each (a generated header, a platform function, a DevKit static assertion); their functions are still analysed. A getter that fills a struct only as the lookup key of an API call counts as a write of that field. Commands with no `API_*` access are in section 7.';
}
fs.writeFileSync(OUTF('REPORT.md'), L.join('\n'));
fs.writeFileSync(OUTF('report.json'), JSON.stringify({ tblRows, stats: { cmds: cmds.length, noField: noField.length, withFields: cmds.length - noField.length, withW: withW.length, fields: Object.keys(use).length, plumb: plumbFields.length, pairs: pairs.length, sep: sep.length, settingW2: settingW.filter(k => use[k].w.size >= 2).length, multiFn: multiFn.length, calls: Object.keys(calls).length }, multiDetail: multiSet.map(k => ({ k, fns: [...use[k].wfn], cmds: [...use[k].w] })), crossSet: crossSet.map(p => ({ ...p, shareW: undefined })), sameSet, twinSet, genSet, multiSet }, null, 1));
console.log({ cmds: cmds.length, noField: noField.length, pairs: pairs.length, sep: sep.length, crossSet: crossSet.length, sameSet: sameSet.length, twinSet: twinSet.length, genSet: genSet.length, multiSet: multiSet.length, structs: structs.length, plumb: plumbFields.length, calls: Object.keys(calls).length });
