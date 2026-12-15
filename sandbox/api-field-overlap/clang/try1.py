import sys, flags, time
from clang import cindex
cfg = sys.argv[1]; f = sys.argv[2]
args = flags.load(cfg)
idx = cindex.Index.create()
t = time.time()
tu = idx.parse(f, args=args, options=cindex.TranslationUnit.PARSE_DETAILED_PROCESSING_RECORD | cindex.TranslationUnit.PARSE_SKIP_FUNCTION_BODIES*0)
print('parsed', time.time()-t, 'diag', len(tu.diagnostics))
errs = [d for d in tu.diagnostics if d.severity >= 3]
print('errors', len(errs))
for d in errs[:8]: print(d.spelling, d.location.file, d.location.line)
