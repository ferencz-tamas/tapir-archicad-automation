const fs=require('fs');const r=require('./clang_out/report.json');const tx=require('./text_out/report.json');const txs=tx.stats;const pk=p=>[p.a,p.b].sort().join('|');const TS=new Set(tx.crossSet.map(pk)),CS=new Set(r.crossSet.map(pk));let both=0;for(const k of TS)if(CS.has(k))both++;
const S=r.stats;const FT=Object.assign({version:'Archicad 30'},JSON.parse(fs.readFileSync('./field_table.json','utf8')));const M=JSON.parse(fs.readFileSync('./measured.json','utf8'));const tbl=r.tblRows||[];const VM=JSON.parse(fs.readFileSync('./measured_vm.json','utf8'));const VD=JSON.parse(fs.readFileSync('./measured_vm_diffs.json','utf8'));const CB=JSON.parse(fs.readFileSync('./callbacks.json','utf8'));
const e=s=>String(s).replace(/&/g,'&amp;').replace(/</g,'&lt;');
const short=f=>e(f.replace(/^API_/,''));
const maxC=r.crossSet[0].sepWdom.length;
const bar=(v,m)=>`<span class="bar"><i style="width:${Math.max(2,v/m*100)}%"></i></span>`;
const pairRow=(p,m,open)=>`<details class="pr"><summary><span class="n">${e(p.a)}</span><span class="x">↔</span><span class="n">${e(p.b)}</span>${bar(p.sepWdom.length,m)}<b>${p.sepWdom.length}</b></summary><div class="fl">${p.sepWdom.map(f=>`<code>${short(f)}</code>`).join('')}</div></details>`;
const cross=r.crossSet,same=r.sameSet,tw=r.twinSet,md=r.multiDetail;
const mMax=md[0].fns.length;
const css=`
:root{--g:#1e6b4a;--g2:#06A647;--ink:#111827;--mut:#4b5563;--line:#e5e7eb;--card:#f6f7f9;--warn:#c2410c;--amb:#b45309}
*{box-sizing:border-box}body{margin:0;background:#eef0f2;font-family:Inter,system-ui,sans-serif;color:var(--ink);line-height:1.45}
.wrap{max-width:1180px;margin:0 auto;padding:32px 20px 80px}
h1{font-size:44px;line-height:1.05;margin:0 0 10px;font-weight:800;letter-spacing:-.02em}h1 small{display:block;font-size:18px;color:var(--mut);font-weight:500;letter-spacing:0;margin-top:10px}
h2{font-size:28px;margin:0 0 6px;font-weight:800;letter-spacing:-.01em}h2 span{color:var(--g);margin-right:8px}
.sec{background:#fff;border-radius:16px;padding:28px 30px;margin:22px 0;box-shadow:0 2px 14px #0001}
.sub{color:var(--mut);margin:0 0 18px;font-size:16px}
.stats{display:grid;grid-template-columns:repeat(auto-fit,minmax(200px,1fr));gap:14px}
.st{border:1px solid var(--line);background:var(--card);border-radius:12px;padding:14px 16px}.st b{display:block;font-size:34px;font-weight:800;color:var(--g)}.st span{color:var(--mut);font-size:14px}
.st.w b{color:var(--warn)}
.fun{display:grid;gap:8px}.fr{display:grid;grid-template-columns:260px 1fr 80px;gap:12px;align-items:center;font-size:15px}.fr .t{height:30px;background:var(--card);border-radius:8px;overflow:hidden}.fr .t i{display:block;height:100%;background:var(--g);border-radius:8px}.fr b{text-align:right}
.two{display:grid;grid-template-columns:1fr 1fr;gap:18px}@media(max-width:800px){.two{grid-template-columns:1fr}.fr{grid-template-columns:1fr}}
.dg{border:1px solid var(--line);border-radius:12px;padding:16px;background:var(--card)}.dg h4{margin:0 0 8px;font-size:16px}.dg.ok{border-color:#86d3a8}.dg.bad{border-color:#f4b183}
.dg svg{width:100%;height:auto}.dg p{margin:8px 0 0;font-size:14px;color:var(--mut)}
details.pr{border-bottom:1px solid var(--line)}details.pr summary{display:grid;grid-template-columns:minmax(0,1fr) 22px minmax(0,1fr) 160px 36px;gap:8px;align-items:center;padding:7px 4px;cursor:pointer;font-size:14px;list-style:none}
details.pr summary::-webkit-details-marker{display:none}details.pr summary:hover{background:var(--card)}
.n{font-weight:600;overflow:hidden;text-overflow:ellipsis;white-space:nowrap}.x{color:var(--mut);text-align:center}
.bar{height:12px;background:var(--card);border-radius:6px;overflow:hidden;display:block}.bar i{display:block;height:100%;background:var(--warn);border-radius:6px}
.tw .bar i{background:var(--g)}.mf .bar i{background:var(--amb)}
summary b{text-align:right}
.fl{padding:6px 8px 12px;display:flex;flex-wrap:wrap;gap:5px}code{font-family:'JetBrains Mono',monospace;font-size:11.5px;background:var(--card);border:1px solid var(--line);border-radius:6px;padding:1px 6px}
details.all>summary{cursor:pointer;font-weight:600;color:var(--g);margin:14px 0 6px}
.mfr summary{grid-template-columns:minmax(0,1.4fr) 160px 36px 1fr!important}.mfr .cm{color:var(--mut);font-size:12px;overflow:hidden;text-overflow:ellipsis;white-space:nowrap}
.lim{display:grid;gap:14px}.lc{border:1px solid var(--line);border-radius:12px;padding:16px 18px;background:var(--card)}.lc h4{margin:0 0 4px;font-size:17px}.lc h4 span{display:inline-block;background:var(--g);color:#fff;border-radius:999px;padding:1px 10px;font-size:13px;margin-right:8px}
.lc p{margin:4px 0;font-size:14.5px}.lc .pm{color:var(--mut);font-size:13px}
table{border-collapse:collapse;width:100%;font-size:14px}th,td{padding:7px 10px;border-bottom:1px solid var(--line);text-align:left;vertical-align:top}th{background:var(--card)}
.note{border-left:4px solid var(--amb);background:#fffbeb;padding:10px 14px;border-radius:0 8px 8px 0;font-size:14px;margin-top:14px}
`;
const funnel=[['Registered commands',S.cmds],['Access an API_* field',S.withFields],['Write a field',S.withW]];
const fmax=S.cmds;
const html=`<!DOCTYPE html><html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>Tapir commands that reach the same Archicad API fields</title>
<meta name="claude:search" content="An infographic report on a static code analysis of an Archicad automation add-on. It shows how many commands touch the same Archicad API fields, which pairs of commands write the same setting in separate code, which are twins, and which settings are written in the most places. Rows open to show the fields. Also covers how to get past the limits of text analysis. Also called a code overlap or duplication report.">
<link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700;800&family=JetBrains+Mono:wght@400;500&display=swap">
<style>${css}</style></head><body><div class="wrap">
<h1>Which Tapir commands reach the same Archicad API fields?<small>Compiler-based analysis (clang AST, Archicad 25 to 30) of the add-on's C++ sources: ${S.cmds} commands, ${S.fields} API struct fields. Click any row to see the fields.</small></h1>

<div class="sec"><h2><span>1</span>The size of it</h2><p class="sub">Every registered command, every field it reads or writes, followed through the helper functions it calls.</p>
<div class="stats">
<div class="st"><b>${S.cmds}</b><span>commands analysed</span></div>
<div class="st"><b>${S.withFields}</b><span>access an <code>API_*</code> field</span></div>
<div class="st"><b>${S.withW}</b><span>write at least one field</span></div>
<div class="st"><b>${S.fields}</b><span>distinct fields seen (${S.plumb} are plumbing such as guid, index)</span></div>
<div class="st w"><b>${cross.length}</b><span>pairs of different commands writing the same setting in separate code</span></div>
<div class="st w"><b>${same.length}</b><span>Create/Modify pairs of one thing with no shared apply function</span></div>
<div class="st"><b>${tw.length}</b><span>twin pairs that share the code</span></div>
<div class="st w"><b>${md.length}</b><span>settings written by 2+ separate functions</span></div>
</div>
<div class="fun" style="margin-top:20px">${funnel.map(f=>`<div class="fr"><span>${f[0]}</span><span class="t"><i style="width:${f[1]/fmax*100}%"></i></span><b>${f[1]}</b></div>`).join('')}
<div class="fr"><span>No direct field access found</span><span class="t"><i style="width:${S.noField/fmax*100}%;background:#9ca3af"></i></span><b>${S.noField}</b></div></div></div>

<div class="sec"><h2><span>2</span>Two kinds of overlap</h2><p class="sub">Two commands touching one field is only a problem when each has its own code for it.</p>
<div class="two"><div class="dg ok"><h4>Shared code — by design</h4>
<svg viewBox="0 0 420 150"><rect x="10" y="10" width="120" height="34" rx="8" fill="#fff" stroke="#9ca3af"/><text x="70" y="32" text-anchor="middle" font-size="13">CreateWalls</text>
<rect x="10" y="106" width="120" height="34" rx="8" fill="#fff" stroke="#9ca3af"/><text x="70" y="128" text-anchor="middle" font-size="13">ModifyWalls</text>
<rect x="180" y="58" width="140" height="34" rx="8" fill="#1e6b4a"/><text x="250" y="80" text-anchor="middle" font-size="13" fill="#fff">ApplyWallDetails</text>
<rect x="350" y="58" width="62" height="34" rx="8" fill="#fff" stroke="#1e6b4a"/><text x="381" y="80" text-anchor="middle" font-size="12">begC…</text>
<path d="M130 27 L180 68 M130 123 L180 82 M320 75 L350 75" stroke="#1e6b4a" stroke-width="2" fill="none"/></svg>
<p>One function writes the field. A new field is added once and every command gets it.</p></div>
<div class="dg bad"><h4>Separate code — can drift apart</h4>
<svg viewBox="0 0 420 150"><rect x="10" y="10" width="120" height="34" rx="8" fill="#fff" stroke="#9ca3af"/><text x="70" y="32" text-anchor="middle" font-size="13">SetDetailsOfElements</text>
<rect x="10" y="106" width="120" height="34" rx="8" fill="#fff" stroke="#9ca3af"/><text x="70" y="128" text-anchor="middle" font-size="13">ModifyWalls</text>
<rect x="180" y="10" width="110" height="34" rx="8" fill="#c2410c"/><text x="235" y="32" text-anchor="middle" font-size="12" fill="#fff">own writer 1</text>
<rect x="180" y="106" width="110" height="34" rx="8" fill="#c2410c"/><text x="235" y="128" text-anchor="middle" font-size="12" fill="#fff">own writer 2</text>
<rect x="340" y="58" width="72" height="34" rx="8" fill="#fff" stroke="#c2410c"/><text x="376" y="80" text-anchor="middle" font-size="12">wall.begC</text>
<path d="M130 27 L180 27 M130 123 L180 123 M290 27 L340 66 M290 123 L340 84" stroke="#c2410c" stroke-width="2" fill="none"/></svg>
<p>Two functions write the same field. A fix or a new rule has to be made twice.</p></div></div></div>

<div class="sec"><h2><span>3</span>Different commands writing the same settings</h2><p class="sub">${cross.length} pairs, not each other's Get/Set/Create/Modify. The bar is the number of shared settings written in separate code. The strongest 40 are open to read; the full list is below.</p>
${cross.slice(0,40).map(p=>pairRow(p,maxC)).join('')}
<details class="all"><summary>Show all ${cross.length} pairs</summary>${cross.slice(40).map(p=>pairRow(p,maxC)).join('')}</details></div>

<div class="sec"><h2><span>4</span>Create / Modify of one thing without a shared apply function</h2><p class="sub">${same.length} pairs. This is the gap the <code>ApplyWallDetails</code> pattern closes: the same thing written by two functions with nothing in common.</p>
${same.map(p=>pairRow(p,same[0].sepWdom.length)).join('')}</div>

<div class="sec tw"><h2><span>5</span>Twins that share the code</h2><p class="sub">${tw.length} pairs with at least half of their fields in common, written by a function both use. Not duplicates: candidates for one Grasshopper component. Bar = share of fields in common.</p>
${tw.slice(0,40).map(p=>`<details class="pr"><summary><span class="n">${e(p.a)}</span><span class="x">↔</span><span class="n">${e(p.b)}</span>${bar(p.jac,1)}<b>${Math.round(p.jac*100)}%</b></summary><div class="fl"><code>${p.shAll} shared fields, ${p.shareW.length} written through shared code</code></div></details>`).join('')}
<details class="all"><summary>Show all ${tw.length} pairs</summary>${tw.slice(40).map(p=>`<details class="pr"><summary><span class="n">${e(p.a)}</span><span class="x">↔</span><span class="n">${e(p.b)}</span>${bar(p.jac,1)}<b>${Math.round(p.jac*100)}%</b></summary><div class="fl"><code>${p.shAll} shared fields, ${p.shareW.length} written through shared code</code></div></details>`).join('')}</details></div>

<div class="sec mf"><h2><span>6</span>Settings written in the most places</h2><p class="sub">${md.length} settings with two or more writer functions. Bar = number of functions that write the setting. Open a row for the function names.</p>
${md.slice(0,40).map(m=>`<details class="pr mfr"><summary><span class="n"><code>${short(m.k)}</code></span>${bar(m.fns.length,mMax)}<b>${m.fns.length}</b><span class="cm">${m.cmds.slice(0,4).map(e).join(', ')}</span></summary><div class="fl">${m.fns.map(f=>`<code>${e(f)}</code>`).join('')}</div></details>`).join('')}
<details class="all"><summary>Show all ${md.length} settings</summary>${md.slice(40).map(m=>`<details class="pr mfr"><summary><span class="n"><code>${short(m.k)}</code></span>${bar(m.fns.length,mMax)}<b>${m.fns.length}</b><span class="cm">${m.cmds.slice(0,4).map(e).join(', ')}</span></summary><div class="fl">${m.fns.map(f=>`<code>${e(f)}</code>`).join('')}</div></details>`).join('')}</details></div>

<div class="sec"><h2><span>7</span>Compiler-based vs text analysis</h2><p class="sub">The first version read the source as text. This one parses it with clang, the real C++ front end, against the Archicad DevKits of all six supported versions (25 to 30; a field counts when any of them reaches it). The compiler resolves aliases, references, casts, macros and overloads, and a virtual call goes to the command's own override.</p>
<table><tr><th></th><th>Text</th><th>Compiler</th></tr>
<tr><td>Commands with a field access</td><td>${txs.withFields}</td><td>${S.withFields}</td></tr>
<tr><td>Fields seen</td><td>${txs.fields}</td><td>${S.fields}</td></tr>
<tr><td>Writing commands</td><td>${txs.withW}</td><td>${S.withW}</td></tr>
<tr><td>Pairs writing a setting in separate code (different things)</td><td>${tx.crossSet.length}</td><td>${cross.length}</td></tr>
<tr><td>Same pairs in both results</td><td colspan="2">${both} of ${tx.crossSet.length} text pairs are also in the compiler result; ${tx.crossSet.length-both} text pairs were false leads, ${cross.length-both} compiler pairs the text missed.</td></tr></table>
<div class="note"><b>Check against what is known:</b> the compiler finds that \`SetDetailsOfElements\` writes a wall's <code>begC</code>, <code>endC</code>, <code>height</code>, <code>offset</code> and thickness in its own code, separate from \`ModifyWalls\`, which is what the project notes say ("\`SetDetailsOfElements\`'s wall case only takes coordinates, height, offset and the thicknesses").</div></div>

<div class="sec"><h2><span>8</span>The generic field commands, now counted</h2><p class="sub"><code>GetElementFields</code> and <code>SetElementFields</code> reach a field by its offset in the generated table of <code>ElementFieldTable.cpp</code>, so the compiler sees no member access. Each row of that table (${FT.version}: ${FT.fields} fields, ${FT.writable} writable) is now counted as touched by them. Below: for every typed command, how many of the settings it writes the generic command can write too, and which only the typed command can.</p>
<div class="stats" style="margin-bottom:14px"><div class="st"><b>${FT.fields}</b><span>fields in the table</span></div><div class="st"><b>${FT.writable}</b><span>of them writable by SetElementFields</span></div><div class="st w"><b>${tbl.length}</b><span>typed commands whose settings are in the table</span></div><div class="st"><b>${r.genSet.length}</b><span>pairs of a generic command with a typed one writing the same setting</span></div></div>
${tbl.slice(0,30).map(t=>`<details class="pr mfr"><summary><span class="n">${e(t[0])}</span>${bar(t[2],t[1])}<b>${t[3]}</b><span class="cm">${t[1]} settings, ${t[4]} only in the command</span></summary><div class="fl">${t[5]?t[5].split(', ').map(x=>'<span>'+x+'</span>').join(''):''}<span style="color:#4b5563;font-size:12px">full list of these fields: fields.csv, pairs_all.csv</span></div></details>`).join('')}
<details class="all"><summary>Show all ${tbl.length} commands</summary>${tbl.slice(30).map(t=>`<details class="pr mfr"><summary><span class="n">${e(t[0])}</span>${bar(t[2],t[1])}<b>${t[3]}</b><span class="cm">${t[1]} settings, ${t[4]} only in the command</span></summary><div class="fl">${t[5]?t[5].split(', ').map(x=>'<span>'+x+'</span>').join(''):''}</div></details>`).join('')}</details>
<div class="note">The bar is the share of the command's settings that <code>SetElementFields</code> can also write. "Only in the command" are written by the command and have no row in the table: nothing generic can set them.</div></div>

<div class="sec"><h2><span>9</span>Measured on a live Archicad</h2><p class="sub">An analysis shows what the code can touch; a run shows what it does. The repository holds a run of the field round trip audit (<code>Test/FieldAudit/</code>) on Archicad ${M.archicad} (${M.generatedAt}): every writable field written through <code>SetElementFields</code>, and the fields with a key through the type's own command, each read back and restored. It is joined to the static result here.</p>
<div class="stats"><div class="st"><b>${M.probes.generic}</b><span>generic writes probed</span></div><div class="st"><b>${M.genericApplied}</b><span>applied through SetElementFields</span></div><div class="st"><b>${M.probes.typed}</b><span>typed writes probed</span></div><div class="st"><b>${M.typedApplied}</b><span>applied through the typed command</span></div>
<div class="st w"><b>${M.overlapInEffect.appliedByBoth}</b><span>fields applied by both: the overlap is real, not only in the code</span></div><div class="st"><b>${M.validation.typedAppliedFound}/${M.validation.ofTypedApplied}</b><span>measured typed writes the static analysis found in the command's code</span></div><div class="st w"><b>${M.silentNoEffect.length}</b><span>typed writes the command answered "success" and changed nothing</span></div></div>
<p class="sub" style="margin-top:14px"><b>Check of the analysis.</b> ${M.validation.typedAppliedFound} of ${M.validation.ofTypedApplied} fields that a typed command really changed on the live Archicad are in that command's written set in the static result${M.validation.missed.length?' (missed: '+M.validation.missed.map(x=>'<code>'+short(x.field)+'</code> of '+e(x.command)).join(', ')+')':''}. The analysis is therefore close to what happens at run time for the fields measured.</p>
<p class="sub" style="margin-top:14px"><b>Newer runs on a real Archicad in the test VM</b> (the same audit, read only for this report): the analysis checked against each run.</p><table><tr><th>Run</th><th>Probes</th><th>Generic applied</th><th>Typed applied</th><th>Found in the command's code</th><th>Applied by both</th><th>Accepted, no effect</th></tr>${VM.map(v=>`<tr><td>${e(v.label)}</td><td>${v.probes}</td><td>${v.genericApplied}</td><td>${v.typedApplied}</td><td>${v.found}/${v.typedApplied}${v.missed.length?" (missed "+v.missed.map(e).join(", ")+")":""}</td><td>${v.both}</td><td>${v.silent.length}</td></tr>`).join("")}</table>
<p class="sub" style="margin-top:14px"><b>What changed between runs</b> (same type, command, key and pass): the Archicad 30 run of 13 Dec against the one of 15 Dec, and Archicad 30 against Archicad 29 of the same day. The visibility fields below are refused by Archicad 29 in every run, so it is a version difference, not a change of the add-on. The Archicad 30 run on the extra element types (15 Dec, 2090 probes) gave exactly the results of the December runs of the same types (2037 and 53 probes): no differences.</p>${VD.map(d=>`<table><tr><th colspan="5">${e(d.label)}: ${d.changes.length} changed</th></tr><tr><th>Type</th><th>Command</th><th>Setting</th><th>Pass</th><th>Result</th></tr>${d.changes.map(c=>`<tr><td>${e(c.type)}</td><td>${e(c.command)}</td><td>${e(c.key)}</td><td>${e(c.pass)}</td><td>${e(c.from)} → ${e(c.to)}</td></tr>`).join("")}</table>`).join("")}
<details class="all"><summary>Typed writes that were accepted and changed nothing (${M.silentNoEffect.length})</summary>
<table><tr><th>Command</th><th>Field</th><th>Result</th><th>Written in the code</th></tr>${M.silentNoEffect.map(x=>`<tr><td>${e(x.command)}</td><td><code>${short(x.field)}</code></td><td>${e(x.result)}</td><td>${x.writtenInCode?'yes':'no'}</td></tr>`).join('')}</table></details>
<div class="note">The probes cover the element types the audit has recipes for and the fields with a key of their own (${M.probes.typed} of the typed fields); other commands are not measured. A new run on a live Archicad updates it: <code>python archicad-addon/Test/FieldAudit/field_round_trip_audit.py</code> in an empty project, then <code>node measure.js</code>.</div></div>

<div class="sec"><h2><span>10</span>The three gaps</h2><div class="lim">
<div class="lc"><h4><span>✓</span>Callbacks stored in std::function</h4><p>Every lambda is now its own function node. A lambda written in place is reached from the function that contains it. A lambda stored in a struct of <code>std::function</code> members (such as the script table of <code>LibraryPartEditing</code>) is linked to every call of a member of that struct: ${CB.lambdas} such stored lambdas were found, called from ${CB.calls} places.</p></div>
<div class="lc"><h4><span>✓</span>The generic field commands</h4><p>Counted from the table (section 8), with the DevKit's <code>using</code> aliases (<code>API_DoorType</code> is <code>API_WindowType</code>, <code>API_LampType</code> is <code>API_ObjectType</code>) resolved so the table and the code name a field alike.</p></div>
<div class="lc"><h4><span>✓</span>What really runs</h4><p>Measured data of the audit run joined to the analysis (section 9). The committed run is from Dec 1; newer runs of the same audit on Archicad 29 and 30 in the test VM (13 to 15 Dec) are joined too, and agree with it: all but one of the 89 to 90 fields a typed command really changed are in its written set in the analysis (the same one every time, ModifyMorphs level), 31 of 31 on the extra element types. They cover the probed types and keys only.</p></div>
</div></div>

<div class="sec"><h2><span>11</span>How to read it</h2>
<table><tr><th>Counted as</th><th>Meaning</th></tr>
<tr><td>Write</td><td>An assignment to the field (<code>=</code>, <code>+=</code>, <code>++</code>), or a mask bit set with <code>ACAPI_ELEMENT_MASK_SET</code> for a field the function does not assign itself. Passing a field by address or non-const reference to an API call counts as a read, because the call may only read it.</td></tr>
<tr><td>Field name</td><td>The struct that declares the member: <code>element.wall.begC</code> and <code>wall.begC</code> are both <code>API_WallType.begC</code>.</td></tr>
<tr><td>Separate code</td><td>No function that touches the field is reached by both commands.</td></tr>
<tr><td>Plumbing</td><td>Fields used by more than 30 commands, <code>header</code> members and basic types (guid, index, coordinates, colour). In the data, left out of the settings lists.</td></tr>
<tr><td>No access</td><td>${S.noField} commands read or write no <code>API_*</code> member (file, dialog, navigation and similar commands); listed in the full report.</td></tr></table>
<div class="note">Full data: <code>sandbox/api-field-overlap/clang_out/REPORT.md</code> and the CSV files there. Run it again: <code>clang/run_versions.sh</code>, then <code>clang/merge.py</code> per version, <code>clang/union.js</code>, <code>MODE=clang OUT=clang_out node report.js</code> and <code>node gen_infographic.js</code>.</div></div>
</div></body></html>`;
fs.writeFileSync('INFOGRAPHIC.html',html);console.log(html.length);
