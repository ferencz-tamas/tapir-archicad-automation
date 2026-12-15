// Static analysis: which Tapir commands touch the same Archicad API fields (API_* struct members).
// Usage: node analyze.js  -> writes overlap.json next to this file.
const fs = require('fs'), path = require('path');
const SRC = path.join(__dirname, '..', '..', 'archicad-addon', 'Sources');
const files = fs.readdirSync(SRC).filter(f => f.endsWith('.cpp'));

function strip(t) { // blank comments and string/char literal contents, keep length/newlines
  let o = '', i = 0, n = t.length;
  while (i < n) {
    const c = t[i], d = t[i + 1];
    if (c === '/' && d === '/') { while (i < n && t[i] !== '\n') { o += ' '; i++; } }
    else if (c === '/' && d === '*') { while (i < n && !(t[i] === '*' && t[i + 1] === '/')) { o += t[i] === '\n' ? '\n' : ' '; i++; } o += '  '; i += 2; }
    else if (c === '"' && /R$/.test(o.slice(-1)) && /^"[^(\s]{0,16}\(/.test(t.slice(i, i + 20))) {
      const delim = t.slice(i + 1, t.indexOf('(', i)); const end = ')' + delim + '"'; const e = t.indexOf(end, i);
      const stop = e < 0 ? n : e + end.length; while (i < stop) { o += t[i] === '\n' ? '\n' : ' '; i++; }
    }
    else if (c === '"' || c === "'") {
      o += c; i++;
      while (i < n && t[i] !== c) { if (t[i] === '\\') { o += '  '; i += 2; continue; } o += t[i] === '\n' ? '\n' : ' '; i++; }
      o += c; i++;
    } else { o += c; i++; }
  }
  return o;
}

// 1. function definitions (top level or in namespace)
const defs = []; // {name (qualified), simple, body, file}
const raw = {};
for (const f of files) {
  const text = fs.readFileSync(path.join(SRC, f), 'utf8'); raw[f] = text;
  const s = strip(text).replace(/^[ \t]*#.*$/gm, m => ' '.repeat(m.length));
  const rl = text.split('\n'), sl = s.split('\n');
  for (let i = 0; i < rl.length; i++) {
    if (!/^\{\s*$/.test(rl[i])) continue;
    let k = i - 1; const hdr = [];
    while (k >= 0 && sl[k].trim() !== '' && !/^[};]/.test(sl[k]) && !/^\s*#/.test(rl[k])) { hdr.unshift(sl[k]); k--; }
    const header = hdr.join(' ');
    let e = i + 1; while (e < rl.length && !/^\};?\s*$/.test(rl[e])) e++;
    if (/\b(namespace|class|struct|enum|union)\b/.test(header) && !/\)\s*(const)?\s*$/.test(header)) continue;
    const m = header.match(/((?:~?\w+::)*~?\w+)\s*\([^;]*?\)\s*(?:const)?\s*(?:noexcept)?\s*(?::[^;{]*)?$/s);
    if (m) defs.push({ q: m[1], simple: m[1].split('::').pop(), body: sl.slice(i, e + 1).join('\n'), file: f });
    i = e;
  }
}
const bySimple = {};
for (const d of defs) (bySimple[d.simple] ||= []).push(d);

// 2. command classes -> names
const cmdName = {};
for (const f of files) {
  const re = /(\w+Command)::GetName\s*\(\s*\)\s*const\s*\{\s*return\s*"(\w+)"/g; let m;
  while ((m = re.exec(raw[f]))) cmdName[m[1]] = m[2];
}
for (const f of files) {
  const re = /(\w+Command)::\1\s*\([^)]*\)\s*:\s*\w+\s*\(\s*"(\w+)"/g; let m;
  while ((m = re.exec(raw[f]))) if (!cmdName[m[1]]) cmdName[m[1]] = m[2];
}
const parent = {};
for (const f of fs.readdirSync(SRC).filter(f => f.endsWith('.hpp'))) {
  const t = fs.readFileSync(path.join(SRC, f), 'utf8'); const re = /class\s+(\w+)\s*:\s*public\s+(\w+)/g; let m;
  while ((m = re.exec(t))) parent[m[1]] = m[2];
}
const chainOf = c => { const o = []; while (c) { o.push(c); c = parent[c]; } return o; };
const registered = new Set();
{ const re = /RegisterCommand<(\w+)>/g; let m; while ((m = re.exec(raw['AddOnMain.cpp']))) registered.add(m[1]); }

// 3. reachable code of each command's Execute
const NOISE = new Set(['if','for','while','switch','return','sizeof','catch','Execute','GetName']);
function reach(cls) {
  
  const seen = new Set(), out = [];
  const chain = chainOf(cls);
  const roots = defs.filter(d => { const k = d.q.split('::'); if (k.length < 2) return false; const c = k[k.length - 2], f = k[k.length - 1];
    if (/Schema|^GetName$/.test(f)) return false;
    return c === cls || (f === 'Execute' && chain.includes(c)); });
  const queue = roots.map(r => ({ d: r, via: null }));
  while (queue.length) {
    const { d, via } = queue.pop();
    if (seen.has(d)) continue; seen.add(d); out.push({ d, via });
    const re = /\b((?:\w+::)*\w+)\s*\(/g; let m;
    while ((m = re.exec(d.body))) {
      const simple = m[1].split('::').pop();
      if (NOISE.has(simple)) continue;
      { const pc = d.body.slice(Math.max(0, m.index - 2), m.index); if (/(\.|->)\s*$/.test(pc)) continue; }
      for (const t of bySimple[simple] || []) {
        if (/::Execute$/.test(t.q) || /::GetName$/.test(t.q) || /Schema/.test(t.simple)) continue;
        { const k = t.q.split('::');
          if (k.length > 1) { const cl = k[k.length - 2]; if (!(chain.includes(cl) || (m[1].includes('::') && t.q.endsWith(m[1])))) continue; }
          else if (m[1].includes('::') && !/^(ElementFields|CommonSchema|GS|IO)::/.test(m[1]) && false) continue; }
        queue.push({ d: t, via: d.simple });
      }
    }
  }
  return out;
}

// 4. field access extraction
function fieldsOf(body) {
  const vars = {}; let m;
  const dre = /\bAPI_(\w+)\s*[&*]?\s*(\w+)\s*(?=[;=,)(\[{])/g;
  while ((m = dre.exec(body))) vars[m[2]] = 'API_' + m[1];
  const reads = new Set(), writes = new Set();
  const pre = /\b(\w+)((?:\s*(?:\.|->)\s*\w+){1,4})/g;
  while ((m = pre.exec(body))) {
    const t = vars[m[1]]; if (!t) continue;
    const parts = m[2].split(/\s*(?:\.|->)\s*/).filter(Boolean);
    // union members of API_Element are the element types: keep 2 levels there, else up to 2
    const p = parts.slice(0, t === 'API_Element' || t === 'API_ElementMemo' ? 3 : 2);
    if (!p.length || /^(Get|Set|Add|Push|Is|Contains|GetSize|IsEmpty|Delete|Append|Clear|ToCStr|ToPrintf|Count)\w*$/.test(p[0])) continue;
    const key = t + '.' + p.join('.');
    const after = body.slice(pre.lastIndex, pre.lastIndex + 6);
    if (/^\s*(=[^=]|\+=|-=|\*=|\/=|\|=|&=)/.test(after) && !/^\s*==/.test(after)) writes.add(key); else reads.add(key);
  }
  const mre = /ACAPI_ELEMENT_MASK_SET\s*\(\s*\w+\s*,\s*(API_\w+)\s*,\s*([\w.]+)\s*\)/g;
  while ((m = mre.exec(body))) writes.add(m[1] + '.' + m[2]);
  const calls = new Set(); const are = /\b(ACAPI_\w+|ACAPI::[\w:]+)\s*\(/g;
  while ((m = are.exec(body))) calls.add(m[1]);
  return { reads, writes, calls };
}

const GENERIC = new Set(['GetElementFields','SetElementFields','GetElementFieldDefinitions']);
const commands = [];
for (const cls of Object.keys(cmdName)) {
  if (!registered.has(cls)) continue;
  const parts = reach(cls); if (!parts.length) continue;
  const R = new Set(), W = new Set(), C = new Set(), WF = {}, RF = {};
  for (const { d } of parts) { const f = fieldsOf(d.body); f.reads.forEach(x => { R.add(x); (RF[x] ??= []).push(d.q); }); f.writes.forEach(x => { W.add(x); (WF[x] ??= []).push(d.q); }); f.calls.forEach(x => C.add(x)); }
  W.forEach(x => R.delete(x));
  commands.push({ name: cmdName[cls], cls, file: parts[0].d.file, generic: GENERIC.has(cmdName[cls]), reads: [...R].sort(), writes: [...W].sort(), calls: [...C].sort(), wf: WF, rf: RF, functions: parts.length });
}
fs.writeFileSync(path.join(__dirname, 'overlap.json'), JSON.stringify(commands, null, 1));
console.log('commands', commands.length, 'with fields', commands.filter(c => c.reads.length + c.writes.length).length);
