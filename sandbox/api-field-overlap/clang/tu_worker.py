"""Parse one .cpp with libclang and write what each function in archicad-addon/Sources does with
API_* struct members: the fields it reads, writes, the functions it calls and the ACAPI calls it makes."""
import sys, os, json, re, bisect, threading
from clang import cindex
from clang.cindex import CursorKind as K, TokenKind
import flags

SRC = os.path.normcase(os.path.abspath(os.path.join(os.path.dirname(__file__), '..', '..', '..', 'archicad-addon', 'Sources')))
ASSIGN = {'=', '+=', '-=', '*=', '/=', '%=', '|=', '&=', '^=', '<<=', '>>='}
FUNC_KINDS = (K.FUNCTION_DECL, K.CXX_METHOD, K.CONSTRUCTOR, K.DESTRUCTOR, K.FUNCTION_TEMPLATE, K.CONVERSION_FUNCTION)
WRAP = (K.UNEXPOSED_EXPR, K.PAREN_EXPR, K.CSTYLE_CAST_EXPR, K.CXX_STATIC_CAST_EXPR, K.CXX_REINTERPRET_CAST_EXPR, K.CXX_CONST_CAST_EXPR)

def fkey(t):
    """one key for std::function<R (A, B)> and for the std::_Func_class<R, A, B> its operator() belongs to"""
    t = re.sub(r'\b(const|volatile)\b|[&*]|\s+', '', t)
    m = re.search(r'(?:function|_Func_class)<(.*)>$', t)
    if not m: return t
    inner = m.group(1)
    if t.startswith('std::function<'):
        return inner
    parts, depth, cur = [], 0, ''
    for ch in inner:
        if ch == '<': depth += 1
        if ch == '>': depth -= 1
        if ch == ',' and depth == 0:
            parts.append(cur); cur = ''
        else:
            cur += ch
    parts.append(cur)
    return parts[0] + '(' + ','.join(parts[1:]) + ')'


def in_src(c):
    f = c.location.file
    return f is not None and os.path.normcase(f.name).startswith(SRC)

def qname(c):
    parts = []
    while c is not None and c.kind != K.TRANSLATION_UNIT:
        if c.spelling: parts.append(c.spelling)
        c = c.semantic_parent
    return '::'.join(reversed(parts))

def tname(t):
    s = t.get_canonical().spelling if False else t.spelling
    s = re.sub(r'\b(const|volatile|struct|union|enum|class)\b', '', s).strip()
    return s

def struct_name(decl):
    p = decl.semantic_parent
    if p is None: return ''
    n = p.type.spelling if p.type is not None else ''
    n = re.sub(r'\b(struct|union|class)\b', '', n).strip()
    if 'unnamed' in n or 'anonymous' in n or not n:
        return ''
    return n

def base_of(c):
    ch = list(c.get_children())
    for x in ch:
        return x
    return None

def unwrap(c):
    while c is not None and c.kind in WRAP + (K.ARRAY_SUBSCRIPT_EXPR,):
        ch = list(c.get_children())
        if not ch: return None
        c = ch[0]
    return c

def chain_of(c):
    """members from root to leaf for the member-ref chain whose outermost node is c"""
    nodes = [c]; cur = c
    while True:
        b = unwrap(base_of(cur))
        if b is not None and b.kind == K.MEMBER_REF_EXPR and b.referenced is not None and b.referenced.kind == K.FIELD_DECL:
            nodes.append(b); cur = b
        else:
            # pointer deref / unary & etc. around the base
            if b is not None and b.kind == K.UNARY_OPERATOR:
                ch = list(b.get_children()); bb = unwrap(ch[0]) if ch else None
                if bb is not None and bb.kind == K.MEMBER_REF_EXPR and bb.referenced is not None and bb.referenced.kind == K.FIELD_DECL:
                    nodes.append(bb); cur = bb; continue
            break
    return list(reversed(nodes))

def base_type(n):
    b = unwrap(base_of(n))
    if b is None: return ''
    t = re.sub(r'\b(const|volatile|struct|union|class)\b|[&*]', '', b.type.spelling).strip()
    return '' if ('unnamed' in t or 'anonymous' in t) else t

def key_of(nodes):
    mem = [(n.referenced.spelling, struct_name(n.referenced)) for n in nodes]
    bt = base_type(nodes[0])
    first_parent = mem[0][1]
    # the union member of API_Element that selects the element type (element.wall.x): the struct after it names the field
    if len(mem) >= 2 and (first_parent == 'API_Element' or (first_parent == '' and bt == 'API_Element')):
        mem = mem[1:]
        first_parent = mem[0][1]
        if first_parent == '': first_parent = bt
    elif first_parent == '':
        first_parent = bt
    if not mem or not first_parent: return None
    return first_parent + '.' + '.'.join(m[0] for m in mem)

def op_of(a, first_child_end=None):
    toks = [t.spelling for t in a.get_tokens()]
    return toks

def is_assignment_lhs(a, x):
    ch = list(a.get_children())
    if not ch or ch[0] != x: return False
    lhs = ch[0].extent.end.offset
    for t in a.get_tokens():
        if t.extent.start.offset >= lhs:
            return t.spelling in ASSIGN
    return False

def role(anc, c):
    """'w' assign/inc/dec, 'o' address-taken or passed to a non-const reference/pointer, else 'r'"""
    x = c; i = len(anc) - 1
    while i >= 0:
        a = anc[i]
        if a.kind in WRAP:
            x = a; i -= 1; continue
        if a.kind == K.ARRAY_SUBSCRIPT_EXPR:
            ch = list(a.get_children())
            if ch and ch[0] == x: x = a; i -= 1; continue
            return 'r'
        break
    if i < 0: return 'r'
    a = anc[i]
    if a.kind in (K.BINARY_OPERATOR, K.COMPOUND_ASSIGNMENT_OPERATOR):
        return 'w' if is_assignment_lhs(a, x) else 'r'
    if a.kind == K.UNARY_OPERATOR:
        toks = [t.spelling for t in a.get_tokens()]
        if toks and (toks[0] in ('++', '--') or toks[-1] in ('++', '--')): return 'w'
        if toks and toks[0] == '&': return 'o'
        return 'r'
    if a.kind == K.CALL_EXPR:
        callee = a.referenced
        args = list(a.get_arguments())
        for idx, ar in enumerate(args):
            if ar == x or (ar.extent.start.offset <= x.extent.start.offset and x.extent.end.offset <= ar.extent.end.offset):
                try:
                    at = list(callee.type.argument_types()) if callee is not None else []
                    if idx < len(at):
                        t = at[idx]
                        if t.kind in (cindex.TypeKind.LVALUEREFERENCE, cindex.TypeKind.POINTER):
                            if not t.get_pointee().is_const_qualified(): return 'o'
                except Exception:
                    pass
        return 'r'
    return 'r'

def analyse(path, args):
    idx = cindex.Index.create()
    tu = idx.parse(path, args=args, options=cindex.TranslationUnit.PARSE_DETAILED_PROCESSING_RECORD)
    errs = sum(1 for d in tu.diagnostics if d.severity >= 3)
    funcs = {}; classes = {}; methods = []; ranges = {}  # ranges: file -> list of (start,end,usr)
    masks = []

    lamowner = {}
    def walk(c, anc, F):
        k = c.kind
        if k == K.LAMBDA_EXPR:
            e = c.extent
            lu = 'lambda@%s:%d:%d' % (os.path.basename(e.start.file.name) if e.start.file else '?', e.start.line, e.start.column)
            F['calls'].append(lu)
            LF = {'q': F['q'] + '::<lambda>', 'file': F['file'], 'acc': [], 'calls': [], 'api': [], 'masks': [], 'cb': [], 'cls': None}
            funcs[lu] = LF
            # a lambda stored in a table or member (not one passed to a call, which runs inside it): link it to every call of that std::function type
            child = c
            for a_ in reversed(anc):
                if a_.kind in FUNC_KINDS: break
                if a_.kind == K.INIT_LIST_EXPR:
                    kids = list(a_.get_children()); idx = next((i for i, x in enumerate(kids) if x.extent.start.offset <= child.extent.start.offset and child.extent.end.offset <= x.extent.end.offset), -1)
                    decl = a_.type.get_declaration(); flds = [f for f in decl.get_children() if f.kind == K.FIELD_DECL] if decl is not None else []
                    if 0 <= idx < len(flds) and 'function<' in flds[idx].type.get_canonical().spelling:
                        lamowner.setdefault(lu, []).append(fkey(flds[idx].type.get_canonical().spelling))
                    break
                if a_.kind == K.BINARY_OPERATOR:
                    chs = list(a_.get_children()); l_ = unwrap(chs[0]) if chs else None
                    if l_ is not None and 'function<' in l_.type.get_canonical().spelling and l_ is not child:
                        lamowner.setdefault(lu, []).append(fkey(l_.type.get_canonical().spelling)); break
                child = a_
            anc.append(c)
            for ch in c.get_children(): walk(ch, anc, LF)
            anc.pop()
            return
        if k == K.MEMBER_REF_EXPR:
            if anc and anc[-1].kind == K.MEMBER_REF_EXPR:
                pass  # inner node: handled with the outermost node of its chain
            elif anc and anc[-1].kind in WRAP and len(anc) >= 2 and anc[-2].kind == K.MEMBER_REF_EXPR and unwrap(base_of(anc[-2])) == c:
                pass
            else:
                ref = c.referenced
                if ref is not None and ref.kind == K.FIELD_DECL:
                    nodes = chain_of(c)
                    key = key_of(nodes)
                    if key and re.match(r'API_|ACAPI|IFCAPI|MEP|Analytical', key):
                        F['acc'].append((key, role(anc, c), c.location.line))
        elif k == K.CALL_EXPR or k == K.CXX_MEMBER_CALL_EXPR if hasattr(K, 'CXX_MEMBER_CALL_EXPR') else k == K.CALL_EXPR:
            r = c.referenced
            if r is not None and r.spelling == 'operator()' and r.semantic_parent is not None and r.semantic_parent.spelling in ('function', '_Func_class'):
                chs = list(c.get_children()); o_ = unwrap(chs[0]) if chs else None
                if o_ is not None and ('function<' in o_.type.get_canonical().spelling or '_Func_class<' in o_.type.get_canonical().spelling):
                    F['cb'].append(fkey(o_.type.get_canonical().spelling))
            if r is not None and r.kind in FUNC_KINDS:
                F['calls'].append(r.get_usr())
                qn = qname(r)
                if re.match(r'^(ACAPI_|ACAPI::|IFCAPI::)', qn): F['api'].append(qn)
        elif k == K.CXX_CONSTRUCT_EXPR if hasattr(K, 'CXX_CONSTRUCT_EXPR') else False:
            pass
        elif k == K.DECL_REF_EXPR:
            r = c.referenced
            if r is not None and r.kind in FUNC_KINDS and (not anc or anc[-1].kind != K.CALL_EXPR):
                F['calls'].append(r.get_usr())
        if k == K.CALL_EXPR and False: pass
        anc.append(c)
        for ch in c.get_children(): walk(ch, anc, F)
        anc.pop()

    def visit(c):
        for ch in c.get_children():
            k = ch.kind
            if k in (K.NAMESPACE, K.LINKAGE_SPEC):
                visit(ch); continue
            if not in_src(ch): continue
            if k in (K.CLASS_DECL, K.STRUCT_DECL, K.CLASS_TEMPLATE, K.UNION_DECL):
                if ch.is_definition():
                    cu = ch.get_usr(); name = ch.spelling
                    bases = [x.referenced.get_usr() for x in ch.get_children() if x.kind == K.CXX_BASE_SPECIFIER and x.referenced is not None]
                    classes[cu] = {'name': name, 'bases': bases}
                visit(ch); continue
            if k in FUNC_KINDS:
                if k == K.CXX_METHOD or k == K.CONSTRUCTOR:
                    p = ch.semantic_parent
                    if p is not None:
                        sig = ch.spelling + '(' + ','.join(a.spelling for a in ch.type.argument_types()) + ')'
                        methods.append((p.get_usr(), sig, ch.get_usr(), ch.is_definition()))
                if ch.is_definition():
                    u = ch.get_usr()
                    if u in funcs: continue
                    F = {'q': qname(ch), 'file': os.path.basename(ch.location.file.name), 'acc': [], 'calls': [], 'api': [], 'masks': [], 'cb': [],
                         'cls': ch.semantic_parent.get_usr() if ch.semantic_parent is not None and ch.semantic_parent.kind in (K.CLASS_DECL, K.STRUCT_DECL) else None}
                    funcs[u] = F
                    e = ch.extent
                    ranges.setdefault(os.path.normcase(e.start.file.name), []).append((e.start.line, e.end.line, u))
                    # ctor initialisers and bodies
                    for sub in ch.get_children(): walk(sub, [ch], F)
            elif k == K.VAR_DECL and ch.is_definition():
                u = ch.get_usr()
                if u not in funcs:
                    F = {'q': 'global:' + qname(ch), 'file': os.path.basename(ch.location.file.name), 'acc': [], 'calls': [], 'api': [], 'masks': [], 'cb': [], 'cls': None}
                    funcs[u] = F
                    for sub in ch.get_children(): walk(sub, [ch], F)
    sys.setrecursionlimit(30000)
    visit(tu.cursor)
    # ACAPI_ELEMENT_MASK_SET (mask, Type, member)
    for ch in tu.cursor.get_children():
        if ch.kind == K.MACRO_INSTANTIATION and ch.spelling == 'ACAPI_ELEMENT_MASK_SET' and ch.location.file is not None:
            fn = os.path.normcase(ch.location.file.name)
            if not fn.startswith(SRC): continue
            toks = [t.spelling for t in ch.get_tokens()]
            try:
                s = toks.index('('); inner = toks[s + 1: len(toks) - 1] if toks[-1] == ')' else toks[s + 1:]
                parts = ''.join(inner).split(',', 2)
                key = parts[1].strip() + '.' + parts[2].strip()
            except Exception:
                continue
            line = ch.location.line
            for (a, b, u) in ranges.get(fn, []):
                if a <= line <= b:
                    funcs[u]['masks'].append(key); break
    return {'file': os.path.basename(path), 'errors': errs, 'funcs': funcs, 'classes': classes, 'methods': methods, 'lamowner': lamowner}

if __name__ == '__main__':
    cfg, path, out = sys.argv[1], sys.argv[2], sys.argv[3]
    def run():
        r = analyse(path, flags.load(cfg))
        json.dump(r, open(out, 'w'))
    threading.stack_size(64 * 1024 * 1024)
    t = threading.Thread(target=run); t.start(); t.join()
