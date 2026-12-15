import sys, flags
from clang import cindex
from clang.cindex import CursorKind as K
tu = cindex.Index.create().parse(sys.argv[2], args=flags.load(sys.argv[1]))
def walk(c):
    if c.kind == K.CALL_EXPR and c.location.line == 319:
        r = c.referenced
        print('call', c.spelling, r.spelling if r else None, r.semantic_parent.spelling if r and r.semantic_parent else None)
        for ch in c.get_children(): print('  ', ch.kind, ch.type.spelling[:100], ch.spelling)
    for ch in c.get_children(): walk(ch)
for ch in tu.cursor.get_children():
    if ch.location.file and ch.location.file.name.endswith('LibraryPartSectionCommands.cpp'): walk(ch)
import tu_worker as W
def w2(c):
    if c.kind == K.CALL_EXPR and c.location.line == 319:
        chs = list(c.get_children()); o = W.unwrap(chs[0])
        print('unwrapped', o.kind, repr(o.type.spelling))
    for ch in c.get_children(): w2(ch)
for ch in tu.cursor.get_children():
    if ch.location.file and ch.location.file.name.endswith('LibraryPartSectionCommands.cpp'): w2(ch)
