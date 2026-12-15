// How many stored std::function lambdas the compiler analysis found, and how many call sites use them (Archicad 30 run).
const fs = require('fs'), path = require('path');
const dir = process.argv[2]; let lambdas = 0, calls = 0; const owners = {};
for (const f of fs.readdirSync(dir)) { if (!f.endsWith('.json')) continue; const r = JSON.parse(fs.readFileSync(path.join(dir, f), 'utf8'));
  for (const [u, ss] of Object.entries(r.lamowner || {})) { lambdas++; ss.forEach(s => owners[s] = (owners[s] || 0) + 1); }
  for (const fn of Object.values(r.funcs)) calls += (fn.cb || []).length; }
fs.writeFileSync('callbacks.json', JSON.stringify({ lambdas, calls, owners }));
console.log({ lambdas, calls, owners });
