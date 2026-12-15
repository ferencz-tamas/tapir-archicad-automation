import sys, flags
from clang import cindex
from clang.cindex import CursorKind as K
SP = sys.argv[1]
tu = cindex.Index.create().parse(sys.argv[2], args=flags.load(SP))
def walk(c, anc):
    if c.kind == K.LAMBDA_EXPR and c.extent.start.line == 278:
        for a in anc[-5:]: print(a.kind, '|', a.type.spelling[:90])
        return True
    for ch in c.get_children():
        if walk(ch, anc + [c]): return True
for ch in tu.cursor.get_children():
    if ch.location.file and ch.location.file.name.endswith('LibraryPartEditing.cpp') and ch.kind == K.VAR_DECL:
        if walk(ch, []): break
