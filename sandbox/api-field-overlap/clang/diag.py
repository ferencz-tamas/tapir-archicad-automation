import sys, flags
from clang import cindex
args = flags.load(sys.argv[1])
for f in sys.argv[2:]:
    tu = cindex.Index.create().parse(f, args=args)
    for d in tu.diagnostics:
        if d.severity >= 3: print(f.split('/')[-1], d.spelling, d.location.file, d.location.line)
