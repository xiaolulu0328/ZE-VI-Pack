# -*- coding: utf-8 -*-
import io
import sys
import difflib
sys.path.insert(0, r'.dbg')
import refactor_luscripts as RL


def read(p):
    return io.open(p, encoding='utf-8').read().replace('\r\n', '\n')


def blocks(path, marker):
    lines = read(path).split('\n')
    ci = next(i for i, l in enumerate(lines) if l.startswith(marker))
    items = RL.parse_class(lines, ci)
    out = {}
    for it in items:
        if it['kind'] == 'method':
            blk = lines[it['start']:it['end']]
            while blk and blk[-1].strip() == '':
                blk.pop()
            out[it['name']] = blk
    return out


orig = blocks(r'.dbg/refactor_backup_LUScripts/ZE_LU_serverSystem.py', 'class ZE_LU_serverSystem')
new = blocks(r'behavior_packs/behavior_pack_f7MohgMv/LUScripts/ZE_LU_serverSystem.py', 'class ZE_LU_serverSystem')
a, b = orig['CustomCommandTriggerServerEvent'], new['CustomCommandTriggerServerEvent']
print('len orig=%d new=%d' % (len(a), len(b)))
for l in difflib.unified_diff(a, b, lineterm='', n=2):
    print(l)
print('---- spots ----')
base = r'.dbg/valtest/LUScripts/'
spots = [('ZE_LU_serverSystem.py', 173), ('Server/admin.py', 112), ('Server/commands.py', 25),
         ('Server/forbid.py', 89), ('Server/lobby/opconfig.py', 49), ('Server/lobby/storage.py', 62)]
for f, ln in spots:
    lines = read(base + f).split('\n')
    print('=====', f, ln)
    for i in range(max(0, ln - 4), min(len(lines), ln + 3)):
        print('%4d|%s' % (i + 1, lines[i]))
