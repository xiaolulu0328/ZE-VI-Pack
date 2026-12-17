# -*- coding: utf-8 -*-
"""重构校验：方法体逐字比对 + py2->py3 编译检查 + 桩模块导入 + MRO/方法存在性。"""
import io
import os
import re
import shutil
import sys

ROOT = r'D:\MCStudioDownload\work\mshcm0328@163.com\Cpp\Map\8d6ebf5a561c4d6faa34b53569e80fff'
PKG = os.path.join(ROOT, 'behavior_packs', 'behavior_pack_f7MohgMv', 'LUScripts')
BAK = os.path.join(ROOT, '.dbg', 'refactor_backup_LUScripts')
VAL = os.path.join(ROOT, '.dbg', 'valtest')

sys.path.insert(0, os.path.join(ROOT, '.dbg'))
import refactor_luscripts as RL


def read(p):
    with io.open(p, 'r', encoding='utf-8', newline='') as f:
        return f.read().replace('\r\n', '\n')


def parse_file(path, class_marker):
    lines = read(path).split('\n')
    ci = next(i for i, l in enumerate(lines) if l.startswith(class_marker))
    return lines, ci, RL.parse_class(lines, ci)


ok = True


def check(cond, msg):
    global ok
    if not cond:
        ok = False
        print('FAIL:', msg)


# ---------- A. 方法体 / 类属性逐字比对 ----------
def blocks_of(side, orig_file, marker):
    _, _, items = parse_file(os.path.join(BAK, orig_file), marker)
    return items


def get_method_blocks(path, marker):
    lines, ci, items = parse_file(path, marker)
    res = {}
    for it in items:
        if it['kind'] == 'method':
            blk = lines[it['start']:it['end']]
            while blk and blk[-1].strip() == '':
                blk.pop()
            res[it['name']] = '\n'.join(blk)
    return res, lines, ci, items


for side, orig_file, marker, modules in (
        ('Server', 'ZE_LU_serverSystem.py', 'class ZE_LU_serverSystem', RL.SERVER_MODULES),
        ('Client', 'ZE_LU_clientSystem.py', 'class ZE_LU_clientSystem', RL.CLIENT_MODULES)):
    orig_items = blocks_of(side, orig_file, marker)
    orig_methods = {}
    for it in orig_items:
        if it['kind'] == 'method':
            # 重新用原始文件取块
            pass
    olines = read(os.path.join(BAK, orig_file)).split('\n')
    for it in orig_items:
        if it['kind'] == 'method':
            blk = olines[it['start']:it['end']]
            while blk and blk[-1].strip() == '':
                blk.pop()
            orig_methods[it['name']] = '\n'.join(blk)

    new_methods = {}
    for mod_path, mixin, mnames, desc in modules:
        rel = os.path.join(PKG, side, *mod_path.split('.')) + '.py'
        mb, _, _, _ = get_method_blocks(rel, 'class ' + mixin)
        for n in mnames:
            check(n in mb, '%s mixin %s missing method %s' % (side, mixin, n))
            check(n not in new_methods, 'duplicate method %s' % n)
            if n in mb and n in orig_methods:
                check(mb[n] == orig_methods[n], 'method body differs: %s.%s' % (mixin, n))
            new_methods[n] = mb.get(n)
    sys_methods, sys_lines, sys_ci, sys_items = get_method_blocks(os.path.join(PKG, orig_file), marker)
    sys_attrs = ['\n'.join([l for l in sys_lines[it['start']:it['end']] if l.strip()]) for it in sys_items if it['kind'] == 'attr']
    for n, b in sys_methods.items():
        check(n not in new_methods, 'method %s both in system and mixin' % n)
        new_methods[n] = b
    check(set(new_methods) == set(orig_methods), '%s method set changed: missing=%s extra=%s' % (
        side, sorted(set(orig_methods) - set(new_methods)), sorted(set(new_methods) - set(orig_methods))))
    for n in sys_methods:
        check(sys_methods[n] == orig_methods.get(n), 'system method body differs: %s' % n)
    print('[%s] methods orig=%d new=%d (system=%d, mixins=%d) attrs in system=%d' % (
        side, len(orig_methods), len(new_methods), len(sys_methods), len(new_methods) - len(sys_methods), len(sys_attrs)))

    # 装饰器方法必须留在系统类
    _, _, new_items = parse_file(os.path.join(PKG, orig_file), marker)
    moved_names = set(new_methods) - set(sys_methods)
    for it in new_items:
        if it['kind'] == 'method' and it['name'] in moved_names:
            check(not it['decs'], 'moved method has decorators: %s' % it['name'])

# ---------- B. py2 -> py3 转换后编译检查 ----------
if os.path.isdir(VAL):
    shutil.rmtree(VAL)
shutil.copytree(PKG, os.path.join(VAL, 'LUScripts'))

EXCEPT_RE = re.compile(r'^(\s*except\s+.+?),\s*([A-Za-z_]\w*)\s*:')
import io as _io
import tokenize
import token as _token


def _blank_spans(src, spans):
    lines = src.split('\n')
    for (sr, sc, er, ec) in sorted(spans, reverse=True):
        if sr == er:
            length = len(lines[sr - 1])
            lines[sr - 1] = lines[sr - 1][:sc] + 'pass' + ' ' * max(0, length - sc - 4)
        else:
            for r in range(er, sr, -1):
                lines[r - 1] = ' ' * len(lines[r - 1])
            first_len = len(lines[sr - 1])
            lines[sr - 1] = lines[sr - 1][:sc] + 'pass' + ' ' * max(0, first_len - sc - 4)
            lines[er - 1] = ' ' * ec + lines[er - 1][ec:]
    return '\n'.join(lines)


def to_py3(src):
    lines = src.split('\n')
    for i, line in enumerate(lines):
        m = EXCEPT_RE.match(line)
        if m:
            lines[i] = '%s as %s:' % (m.group(1), m.group(2))
    src = '\n'.join(lines)
    toks = list(tokenize.generate_tokens(_io.StringIO(src).readline))
    spans = []
    at_start = True
    depth = 0
    cur = None
    i = 0
    while i < len(toks):
        tok = toks[i]
        tt = tok.type
        s = tok.string
        if cur is not None:
            if tt == tokenize.OP:
                if s in ('(', '[', '{'):
                    depth += 1
                elif s in (')', ']', '}'):
                    depth -= 1
                elif s == ';' and depth == 0:
                    spans.append((cur[0], cur[1], tok.start[0], tok.start[1]))
                    cur = None
                    at_start = True
                    i += 1
                    continue
            if tt == tokenize.NEWLINE and depth == 0:
                spans.append((cur[0], cur[1], tok.start[0], tok.start[1]))
                cur = None
                at_start = True
                i += 1
                continue
            i += 1
            continue
        if tt == tokenize.NEWLINE or tt == tokenize.INDENT or tt == tokenize.DEDENT:
            at_start = True
            i += 1
            continue
        if tt in (tokenize.NL, tokenize.COMMENT, tokenize.ENCODING, tokenize.ENDMARKER):
            i += 1
            continue
        if tt == tokenize.OP and s in (';', ':'):
            at_start = True
            i += 1
            continue
        if at_start and tt == tokenize.NAME and s == 'print':
            cur = tok.start
            depth = 0
            i += 1
            continue
        at_start = False
        i += 1
    return _blank_spans(src, spans)


compiled = 0
import symtable
import builtins

BUILTINS = set(dir(builtins)) | set(['unicode', 'long', 'basestring', 'xrange', 'raw_input', 'file', 'cmp', 'reduce', 'execfile'])


def check_globals(src, path):
    st = symtable.symtable(src, path, 'exec')
    top = set(st.get_identifiers())
    missing = []

    def walk(t, scope):
        for sym in t.get_symbols():
            if sym.is_referenced() and sym.is_global():
                n = sym.get_name()
                if n not in top and n not in BUILTINS:
                    missing.append((scope, n))
        for ch in t.get_children():
            walk(ch, scope + '.' + ch.get_name())

    for ch in st.get_children():
        walk(ch, ch.get_name())
    return missing


for dirpath, _, files in os.walk(os.path.join(VAL, 'LUScripts')):
    for fn in files:
        if not fn.endswith('.py'):
            continue
        p = os.path.join(dirpath, fn)
        src = read(p)
        conv = to_py3(src)
        try:
            compile(conv, p, 'exec')
            compiled += 1
        except SyntaxError as e:
            ok = False
            print('FAIL compile', os.path.relpath(p, VAL), e)
        else:
            with io.open(p, 'w', encoding='utf-8', newline='') as f:
                f.write(conv)
            miss = check_globals(conv, p)
            if miss:
                ok = False
                print('FAIL unresolved globals', os.path.relpath(p, VAL), sorted(set(miss)))
print('compiled py files:', compiled)

# ---------- C. 桩模块导入 ----------
STUBS = os.path.join(VAL, 'stubs')
os.makedirs(os.path.join(STUBS, 'server'))
os.makedirs(os.path.join(STUBS, 'client'))
os.makedirs(os.path.join(STUBS, 'common'))
os.makedirs(os.path.join(STUBS, 'mod', 'client', 'ui'))
for d in ('server', 'client', 'common', 'mod', 'mod/client', 'mod/client/ui'):
    open(os.path.join(STUBS, *d.split('/'), '__init__.py'), 'w').close()

with io.open(os.path.join(STUBS, 'server', 'extraServerApi.py'), 'w') as f:
    f.write('''
class _Any(object):
    def __getattr__(self, k): return _Any()
    def __call__(self, *a, **k): return _Any()
def GetEngineCompFactory(): return _Any()
def GetLevelId(): return 'level'
def GetEngineNamespace(): return 'ns'
def GetEngineSystemName(): return 'sys'
class ServerSystemBase(object):
    def __init__(self, *a, **k): pass
def GetServerSystemCls(): return ServerSystemBase
''')
with io.open(os.path.join(STUBS, 'client', 'extraClientApi.py'), 'w') as f:
    f.write('''
class _Any(object):
    def __getattr__(self, k): return _Any()
    def __call__(self, *a, **k): return _Any()
def GetEngineCompFactory(): return _Any()
def GetLocalPlayerId(): return '__PID__'
def GetLevelId(): return 'level'
def GetEngineNamespace(): return 'ns'
def GetEngineSystemName(): return 'sys'
class ClientSystemBase(object):
    def __init__(self, *a, **k): pass
class ScreenNodeBase(object):
    def __init__(self, *a, **k): pass
def GetClientSystemCls(): return ClientSystemBase
def GetScreenNodeCls(): return ScreenNodeBase
def GetSystem(ns, name): return None
class _ViewBinder(object):
    BF_ButtonClickUp = 'BF_ButtonClickUp'
    @staticmethod
    def binding(*a, **k):
        return lambda f: f
def GetViewBinderCls(): return _ViewBinder
''')
with io.open(os.path.join(STUBS, 'common', 'mod.py'), 'w') as f:
    f.write('''
class Mod(object):
    @staticmethod
    def Binding(name=None, version=None):
        def deco(cls): return cls
        return deco
    @staticmethod
    def InitServer():
        return lambda f: f
    @staticmethod
    def DestroyServer():
        return lambda f: f
    @staticmethod
    def InitClient():
        return lambda f: f
    @staticmethod
    def DestroyClient():
        return lambda f: f
''')
with io.open(os.path.join(STUBS, 'mod', 'client', 'ui', 'draggableButton.py'), 'w') as f:
    f.write('class DraggableButton(object):\n    pass\n')

sys.path.insert(0, STUBS)
sys.path.insert(0, VAL)
import importlib

mods = [
    'LUScripts.Public.config',
    'LUScripts.Public.draggableButton',
    'LUScripts.Server.context',
    'LUScripts.Server.core', 'LUScripts.Server.ping', 'LUScripts.Server.zeid', 'LUScripts.Server.forbid',
    'LUScripts.Server.players', 'LUScripts.Server.admin', 'LUScripts.Server.commands',
    'LUScripts.Server.lobby.storage', 'LUScripts.Server.lobby.forbidlist',
    'LUScripts.Server.lobby.opconfig', 'LUScripts.Server.lobby.broadcast',
    'LUScripts.ZE_LU_serverSystem',
    'LUScripts.Client.context', 'LUScripts.Client.core', 'LUScripts.Client.hud', 'LUScripts.Client.touch',
    'LUScripts.Client.form', 'LUScripts.Client.ping', 'LUScripts.Client.cps',
    'LUScripts.Client.ZecHudUi', 'LUScripts.Client.ZecFormUi', 'LUScripts.Client.ZecTouchUi',
    'LUScripts.ZE_LU_clientSystem',
    'LUScripts.modMain',
]
loaded = {}
for m in mods:
    try:
        loaded[m] = importlib.import_module(m)
    except Exception as e:
        ok = False
        import traceback
        traceback.print_exc()
        print('FAIL import', m, e)

if 'LUScripts.Public.config' in loaded:
    MN = loaded['LUScripts.Public.config'].ModName
    check(MN == 'LUScripts', 'ModName=%r' % MN)
    print('ModName =', MN)

# 类 MRO 与全部方法存在性
if 'LUScripts.ZE_LU_serverSystem' in loaded and 'LUScripts.ZE_LU_clientSystem' in loaded:
    for modname, clsname, methods in (
            ('LUScripts.ZE_LU_serverSystem', 'ZE_LU_serverSystem', None),
            ('LUScripts.ZE_LU_clientSystem', 'ZE_LU_clientSystem', None)):
        cls = getattr(loaded[modname], clsname)
        mro = [c.__name__ for c in cls.__mro__]
        print(clsname, 'MRO:', ' -> '.join(mro))
    # 统计继承来的方法
    for modname, clsname, ek, modules in (
            ('LUScripts.ZE_LU_serverSystem', 'ZE_LU_serverSystem', 'Server', RL.SERVER_MODULES),
            ('LUScripts.ZE_LU_clientSystem', 'ZE_LU_clientSystem', 'Client', RL.CLIENT_MODULES)):
        cls = getattr(loaded[modname], clsname)
        names = set()
        for mp, mixin, mnames, desc in modules:
            names.update(mnames)
            mix = getattr(loaded['LUScripts.%s.%s' % (ek, mp)], mixin, None)
            check(mix is not None, 'mixin class missing %s' % mixin)
        miss = [n for n in names if not hasattr(cls, n)]
        check(not miss, '%s missing methods: %s' % (clsname, miss))
        print(clsname, 'inherited method count:', sum(1 for n in names if hasattr(cls, n)))

print('RESULT:', 'ALL OK' if ok else 'FAILED')

# ---------- D. 轻量运行时冒烟（跨 mixin 调用） ----------
if ok:
    try:
        SC = getattr(loaded['LUScripts.ZE_LU_serverSystem'], 'ZE_LU_serverSystem')
        srv = SC.__new__(SC)
        check(srv._ModInverse(3, 11) == 4, 'ModInverse')
        z = srv._ZeidFromUid(123456789)
        check(len(z) == 8 and srv._UidFromZeid(z) == 123456789, 'Zeid roundtrip %r' % z)
        check(srv._ZeidFromUid(4294967295) == '', 'invalid uid -> empty zeid')
        check(srv._IsRealUid(123) and not srv._IsRealUid(4294967295), '_IsRealUid')
        sent = []
        srv.NotifyToClient = lambda pid, ev, data: sent.append((pid, ev, data))
        srv.ZecPingPong({'__id__': 'p1', 't': 5})
        check(len(sent) == 1 and sent[0][0] == 'p1' and sent[0][1] == 'ServerEvent'
              and sent[0][2]['funcName'] == 'ZecPingBack' and sent[0][2]['args'][0]['t'] == 5,
              'ZecPingPong -> CallClient')
        CC = getattr(loaded['LUScripts.ZE_LU_clientSystem'], 'ZE_LU_clientSystem')
        cli = CC.__new__(CC)
        cli._leftClicks = []
        cli._rightClicks = []
        cli._PushClick(cli._leftClicks)
        check(cli.GetCps() == (1, 0), 'GetCps')
        check(cli.CallClient('__PID__', 'GetCps') == (1, 0), 'Client CallClient local dispatch')
        print('smoke tests done')
    except Exception:
        ok = False
        import traceback
        traceback.print_exc()
    print('RESULT:', 'ALL OK' if ok else 'FAILED')

sys.exit(0 if ok else 1)
