# -*- coding: utf-8 -*-
"""把 LUScripts 根目录脚本重排为 Server/Client/Public 包结构。

- 系统类里的非监听方法按功能拆到 Server/xxx.py / Client/xxx.py 的 Mixin 类中，系统类改为多继承这些 Mixin；
- 监听事件的方法（@Listen 装饰）与 __init__ / Destroy 留在系统类文件；
- config.py、draggableButton.py 移到 Public/；
- ZecHudUi.py / ZecFormUi.py / ZecTouchUi.py 移到 Client/；
- 各新目录补 __init__.py（py2 包要求）。
"""
import io
import os
import re

ROOT = r'D:\MCStudioDownload\work\mshcm0328@163.com\Cpp\Map\8d6ebf5a561c4d6faa34b53569e80fff\behavior_packs\behavior_pack_f7MohgMv\LUScripts'


def read(p):
    with io.open(p, 'r', encoding='utf-8', newline='') as f:
        return f.read().replace('\r\n', '\n')


def write(p, s):
    d = os.path.dirname(p)
    if d and not os.path.isdir(d):
        os.makedirs(d)
    with io.open(p, 'w', encoding='utf-8', newline='') as f:
        f.write(s)


def indent_of(line):
    return len(line) - len(line.lstrip(' '))


def leading_start(lines, bound, idx):
    """从 idx（首个装饰器/def/类属性语句行）向上吸收紧邻的注释块与至多一个空行。"""
    i = idx
    k = i
    while k - 1 > bound and lines[k - 1].startswith('    #'):
        k -= 1
    if k < i:
        return k
    if i - 1 > bound and lines[i - 1].strip() == '':
        k = i - 1
        m = k
        while m - 1 > bound and lines[m - 1].startswith('    #'):
            m -= 1
        if m < k:
            return m
    return i


def parse_class(lines, class_idx):
    """返回类体顶层条目：method / attr（类属性语句），带 start/end。"""
    n = len(lines)
    bound = class_idx
    items = []
    for i in range(bound + 1, n):
        if lines[i].startswith('    def '):
            m = re.match(r'    def ([A-Za-z_][A-Za-z0-9_]*)', lines[i])
            assert m, lines[i]
            s = i
            while s - 1 > bound and lines[s - 1].startswith('    @'):
                s -= 1
            s = leading_start(lines, bound, s)
            decs = [lines[k].strip() for k in range(s, i) if lines[k].strip().startswith('@')]
            items.append({'kind': 'method', 'name': m.group(1), 'start': s, 'def_idx': i, 'decs': decs})
    for i in range(bound + 1, n):
        l = lines[i]
        if not l.strip() or indent_of(l) != 4:
            continue
        if l.startswith('    def ') or l.startswith('    @') or l.startswith('    #'):
            continue
        j = i - 1
        while j > bound and lines[j].strip() == '':
            j -= 1
        if j <= bound or indent_of(lines[j]) <= 4:
            items.append({'kind': 'attr', 'name': None, 'start': leading_start(lines, bound, i), 'def_idx': i, 'decs': []})
    items.sort(key=lambda it: it['start'])
    starts = [it['start'] for it in items]
    assert len(starts) == len(set(starts)), 'overlapping item starts'
    for k, it in enumerate(items):
        it['end'] = items[k + 1]['start'] if k + 1 < len(items) else n
        assert it['start'] <= it['def_idx'] < it['end'], ('bad item range', it)
    return items


def clean_text(text):
    text = re.sub(r'\n{3,}', '\n\n', text)
    return text.rstrip('\n') + '\n'


SERVER_MIXIN_IMPORTS = [
    '# -*- coding: utf-8 -*-',
    'import time',
    'import json',
    'import server.extraServerApi as serverApi',
    'from LUScripts.Public import config as DB',
    'from LUScripts.Server.context import CF, levelId, CMD, INVALID_UID, _SafeText, banblock',
]

CLIENT_MIXIN_IMPORTS = [
    '# -*- coding: utf-8 -*-',
    'import client.extraClientApi as clientApi',
    'from LUScripts.Public import config as DB',
    'from LUScripts.Client.context import CF, PID, levelId, CPS_WINDOW',
]


def make_mixin_text(side, mod_path, mixin_name, desc, imports, blocks):
    head = imports[:]
    head.insert(1, '# 由 ZE_LU_%s 拆出的 mixin：%s' % (side, desc))
    parts = ['\n'.join(head), '', '', 'class %s(object):' % mixin_name]
    parts.append('\n\n'.join('\n'.join(blk) for _, blk in blocks))
    return '\n'.join(parts) + '\n'


SERVER_MODULES = [
    ('core', 'CoreMixin', ['CallClient', 'CallAllClient'], '服务端事件发送封装'),
    ('ping', 'PingMixin', ['ZecPingPong'], 'HUD Ping 测速往返'),
    ('zeid', 'ZeidMixin', ['_ModInverse', '_ZeidInvKey', '_ZeidCheck', '_IsRealUid', '_ZeidFromUid',
                            '_UidFromZeid', '_PlayerIdByUid', '_ZeidList'], 'ZEID 编号编解码'),
    ('forbid', 'ForbidMixin', ['_RoomId', '_UnitSeconds', '_UnitLabel', '_ReadBanArgs', '_UntilFromArgs',
                                '_FormatLeft', '_WriteLocalForbid', '_GetForbidUntilLocal', '_WriteForbidStorage',
                                '_ForbidCommit', '_ForgetForbidCache', '_ClearForbidStorage', '_ForbidAnnounceKey',
                                '_AnnounceForbid', '_RecheckAllOnline', '_RecheckForbid', '_ClearLocalForbid',
                                '_ReadForbidListUntil', '_CheckForbidOnJoin', '_GetBanUntil'], '封禁/解禁（ban / forbid）业务逻辑'),
    ('players', 'PlayerMixin', ['_TargetPlayers', '_GetHostPlayerId', '_TransferHost', '_KickWithHostCheck',
                                 '_KickPlayerSafe', '_KickByCommand', '_NotifyJoin', '_PlayerNameOf', '_UidOf'],
     '玩家定位、房主移交与踢出'),
    ('admin', 'AdminMixin', ['_NameKey', '_AdminNameSet', '_IsCloudSub', '_BlockCloudSub', '_IsOpSub',
                              '_GetPermissionLevel', '_IsOperator', '_IsNameAdmin', '_IsSuperByZeid', '_AdminPrefix',
                              '_IsSuperAdmin', '_IsAdmin', '_ApplyAdminPerm', '_IsHostPlayer', '_RevokeAdminPerm',
                              '_EnsureHostPerm', '_AdminAnnounceKey', '_AnnounceAdminChange', '_RefreshOnlineAdminPerm',
                              'opgive'], '管理员/操作员权限判定'),
    ('lobby.storage', 'StorageMixin', ['_StorageOk', '_StorageWriteOk', '_StorageBrief', '_StorageWrite',
                                        '_StorageRead', '_UidVariants', '_StorageWriteMulti', '_StorageReadMulti'],
     '联机大厅云存储通道封装'),
    ('lobby.forbidlist', 'ForbidListMixin', ['_ForbidListSet', '_LoadForbidList', '_PublishForbidPing', '_LoadForbidPing'],
     '联机大厅封禁名单广播与同步'),
    ('lobby.opconfig', 'OpConfigMixin', ['_ParseOpConfig', '_LoadOpConfig', '_SaveOpConfig', '_MutateOpConfig',
                                          '_VerifyLobbyByUid', '_IsLobbyEnv'], '联机大厅 op_config 管理员名单同步'),
    ('lobby.broadcast', 'BroadcastMixin', ['_LabaShow', '_PublishLaba', '_LoadLaba'], '跨房间全服广播（/ze_laba）'),
    ('commands', 'CommandMixin', ['_DoAdminCommand', '_DoLabaCommand'], '管理命令实现（/zec admin、/ze_laba）'),
]

SERVER_STAY = ['__init__', 'OnGetClientEvent', 'CustomCommandTriggerServerEvent', 'PlayerJoinMessageEvent',
               'ProjectileDoHitEffectEvent', 'PlayerPermissionChangeServerEvent', 'ServerBlockUseEvent',
               'CommandEvent', 'ClientLoadAddonsFinishServerEvent', 'ServerChatEvent', 'DamageEvent']

CLIENT_MODULES = [
    ('core', 'CoreMixin', ['CallServer', 'CallClient', 'CallAllClient', 'config'], '客户端事件发送封装'),
    ('hud', 'HudMixin', ['_LoadHudFlags', '_SaveHudFlags', '_InitHud', '_BindSettingsButton', '_OnSettingsButton',
                          '_ApplyFlagsToNodes', 'ToggleHudFlag'], 'HUD 显隐配置与节点刷新'),
    ('touch', 'TouchMixin', ['_InitTouch', '_ApplyTouchVisible', 'ResetTouchPos', '_LoadTouchMode', '_SaveTouchMode',
                              '_GetOperationComp', '_ApplyControlMode', 'IsTouchMode', 'ToggleControlMode'],
     '触摸屏/准星操作切换按钮'),
    ('form', 'FormMixin', ['_InitForm', '_BuildHudForm', 'OpenHudForm', 'ZecGuiToggle', 'OnFormResult'],
     'HUD 设置表单界面的打开与回传'),
    ('ping', 'PingMixin', ['_SchedulePing', '_PingTick', 'ZecPingBack', 'GetPingMs'], 'HUD Ping 测速'),
    ('cps', 'CpsMixin', ['_Now', '_PushClick', '_CountClicks', 'GetCps'], 'CPS 点击统计'),
]

CLIENT_STAY = ['__init__', 'Destroy', 'OnGetServerEvent', 'UiInitFinished', 'ZecMusicEvent', 'ClientBlockUseEvent',
               'LeftClickBeforeClientEvent', 'OnKeyPressInGame', 'LeftClickDownEvent', 'RightClickDownEvent']

SERVER_HEADER = """# -*- coding: utf-8 -*-
import time
import json
import server.extraServerApi as serverApi
from LUScripts.Public import config as DB
from LUScripts.Server.context import CF, levelId, CMD, INVALID_UID, _SafeText, banblock
from LUScripts.Server.core import CoreMixin
from LUScripts.Server.ping import PingMixin
from LUScripts.Server.zeid import ZeidMixin
from LUScripts.Server.forbid import ForbidMixin
from LUScripts.Server.players import PlayerMixin
from LUScripts.Server.admin import AdminMixin
from LUScripts.Server.lobby.storage import StorageMixin
from LUScripts.Server.lobby.forbidlist import ForbidListMixin
from LUScripts.Server.lobby.opconfig import OpConfigMixin
from LUScripts.Server.lobby.broadcast import BroadcastMixin
from LUScripts.Server.commands import CommandMixin

eventList = []
def Listen(funcOrStr=None, EN=serverApi.GetEngineNamespace(), ESN=serverApi.GetEngineSystemName(), priority=0):
    def binder(func):
        eventList.append((EN, ESN, funcOrStr if isinstance(funcOrStr, str)else func.__name__, func, priority))
        return func
    return binder(funcOrStr)if callable(funcOrStr)else binder
"""

CLIENT_HEADER = """# -*- coding: utf-8 -*-
import client.extraClientApi as clientApi
from LUScripts.Public import config as DB
from LUScripts.Client.context import CF, PID, levelId, CPS_WINDOW
from LUScripts.Client.core import CoreMixin
from LUScripts.Client.hud import HudMixin
from LUScripts.Client.touch import TouchMixin
from LUScripts.Client.form import FormMixin
from LUScripts.Client.ping import PingMixin
from LUScripts.Client.cps import CpsMixin

eventList = []
def Listen(funcOrStr=None, EN=clientApi.GetEngineNamespace(), ESN=clientApi.GetEngineSystemName(), priority=0):
    def binder(func):
        eventList.append((EN, ESN, funcOrStr if isinstance(funcOrStr, str)else func.__name__, func, priority))
        return func
    return binder(funcOrStr)if callable(funcOrStr)else binder

banblock = ["minecraft:chest","minecraft:trapped_chest",
             "minecraft:ender_chest","minecraft:barrel",
             "minecraft:hopper",
             "minecraft:dispenser","minecraft:dropper",
             "minecraft:furnace","minecraft:blast_furnace",
             "minecraft:smoker","minecraft:anvil",
             "minecraft:smithing_table"]
"""

SERVER_NEW_CLASS = ('class ZE_LU_serverSystem(CoreMixin, PingMixin, ZeidMixin, ForbidMixin, PlayerMixin, AdminMixin, '
                    'StorageMixin, ForbidListMixin, OpConfigMixin, BroadcastMixin, CommandMixin, '
                    'serverApi.GetServerSystemCls()):')

CLIENT_NEW_CLASS = ('class ZE_LU_clientSystem(CoreMixin, HudMixin, TouchMixin, FormMixin, PingMixin, CpsMixin, '
                    'clientApi.GetClientSystemCls()):')


def refactor_system(side, system_file, class_marker, modules, stay, header, new_class):
    path = os.path.join(ROOT, system_file)
    lines = read(path).split('\n')
    class_idx = next(i for i, l in enumerate(lines) if l.startswith(class_marker))
    items = parse_class(lines, class_idx)
    methods = [it for it in items if it['kind'] == 'method']
    names = [it['name'] for it in methods]
    assert len(names) == len(set(names)), 'duplicate method names'
    decorated = [it['name'] for it in methods if it['decs']]
    assert set(decorated) <= set(stay), ('decorated method not in stay list', set(decorated) - set(stay))

    moved = []
    for mod_path, mixin, mnames, desc in modules:
        moved.extend(mnames)
    assert len(moved) == len(set(moved)), 'duplicate moved names'
    missing = [n for n in moved if n not in names]
    assert not missing, ('moved method not found', missing)
    extra = [n for n in names if n not in moved and n not in stay]
    assert not extra, ('method not assigned', extra)

    blocks_by_mod = {}
    for mod_path, mixin, mnames, desc in modules:
        blocks = []
        for it in methods:
            if it['name'] in mnames:
                blk = lines[it['start']:it['end']]
                while blk and blk[-1].strip() == '':
                    blk.pop()
                assert not any(l.startswith('    @') for l in blk), ('decorator inside moved block', it['name'])
                blocks.append((it['name'], blk))
        assert len(blocks) == len(mnames), (mod_path, len(blocks), len(mnames))
        blocks_by_mod[mod_path] = blocks

    # 生成 mixin 文件
    imports = SERVER_MIXIN_IMPORTS if side == 'Server' else CLIENT_MIXIN_IMPORTS
    for mod_path, mixin, mnames, desc in modules:
        rel = os.path.join(side, *(mod_path.split('.'))) + '.py'
        write(os.path.join(ROOT, rel), make_mixin_text(side, mod_path, mixin, desc, imports, blocks_by_mod[mod_path]))
        print('WROTE %-40s %-16s %2d methods' % (rel, mixin, len(mnames)))

    # 移除已迁移方法块
    kill = set()
    for it in methods:
        if it['name'] in moved:
            kill.update(range(it['start'], it['end']))
    filtered = [l for i, l in enumerate(lines) if i not in kill]
    ci = next(i for i, l in enumerate(filtered) if l.startswith(class_marker))
    new_lines = header.rstrip('\n').split('\n') + ['', new_class] + filtered[ci + 1:]
    write(path, clean_text('\n'.join(new_lines)))
    print('REBUILT %-36s kept %d methods, moved %d methods' % (system_file, len(stay), len(moved)))


SERVER_CONTEXT = '''# -*- coding: utf-8 -*-
# 服务端各 mixin 共用的引擎句柄、常量与工具函数
import time
import json
import server.extraServerApi as serverApi
from LUScripts.Public import config as DB

CF = serverApi.GetEngineCompFactory()
levelId = serverApi.GetLevelId()
CMD = CF.CreateCommand(levelId).SetCommand

banblock = ["minecraft:chest","minecraft:trapped_chest",
             "minecraft:ender_chest","minecraft:barrel",
             "minecraft:hopper",
             "minecraft:dispenser","minecraft:dropper",
             "minecraft:furnace","minecraft:blast_furnace",
             "minecraft:smoker","minecraft:anvil",
             "minecraft:smithing_table"]

# 非联机大厅（单机 / 本地开房）里，GetPlayerUid 对所有玩家都返回 0xFFFFFFFF。
# 它不是「某个玩家的 uid」，而是「没有云端 uid」的哨兵值：
# 拿它去调 LobbyGetStorage 只会得到 `LobbyGetStorage uid should be int!!`
# （py2 里 4294967295 是 long，引擎按 int 校验直接拒），并且回调恒为空。
# 所以凡是 uid 维度的云端操作，先过 _IsRealUid 这道闸。
INVALID_UID = 4294967295

def _SafeText(value):
    # py2 坑：把玩家名塞进 bytes 格式串（'... {}'.format(name)）时，
    # 如果 name 是 unicode，str.format 会先用 ascii 编码它 —— 中文名直接抛
    # UnicodeEncodeError。GetName() 在不同环境下可能给 unicode 也可能给 utf-8 bytes，
    # 这里统一转成 bytes，两者都能安全参与格式化。
    if isinstance(value, unicode):
        try:
            return value.encode('utf-8')
        except Exception:
            return repr(value)
    return value
'''

CLIENT_CONTEXT = '''# -*- coding: utf-8 -*-
# 客户端各 mixin 共用的引擎句柄与常量
import client.extraClientApi as clientApi
from LUScripts.Public import config as DB

CF = clientApi.GetEngineCompFactory()
PID = clientApi.GetLocalPlayerId()
levelId = clientApi.GetLevelId()

# CPS 统计窗口（秒）：只统计最近 1 秒内的点击次数
CPS_WINDOW = 1.0
'''

MODMAIN = '''# -*- coding: utf-8 -*-
from common.mod import Mod
from LUScripts.Public.config import ModName
import server.extraServerApi as serverApi
import client.extraClientApi as clientApi
@Mod.Binding(name = ModName, version ='0.0.1')
class Main(object):
    @Mod.InitServer()
    def ServerInit(self):
        serverApi.RegisterSystem(ModName, 'ZE_LU_serverSystem', ModName+'.ZE_LU_serverSystem.ZE_LU_serverSystem')
    @Mod.DestroyServer()
    def ServerDestroy(self):
        pass
    @Mod.InitClient()
    def ClientInit(self):
        clientApi.RegisterSystem(ModName, 'ZE_LU_clientSystem', ModName+'.ZE_LU_clientSystem.ZE_LU_clientSystem')
        # 可拖动按钮模块（方案 A：沿用官方命名，多模组共享实例互相避让）
        if not clientApi.GetSystem('sevenstarsDraggableButton', 'DraggableButtonClient'):
            clientApi.RegisterSystem('sevenstarsDraggableButton', 'DraggableButtonClient',
                                     ModName + '.Public.draggableButton.DraggableButtonClient')
    @Mod.DestroyClient()
    def ClientDestroy(self):
        pass
'''


def move_with_edits(src_rel, dst_rel, edits):
    src = os.path.join(ROOT, src_rel)
    dst = os.path.join(ROOT, dst_rel)
    text = read(src)
    for old, new in edits:
        assert old in text, (src_rel, old)
        text = text.replace(old, new)
    write(dst, text)
    os.remove(src)
    print('MOVED %-24s -> %s' % (src_rel, dst_rel))


def main():
    # 1) 公共目录
    for d in ('Public', 'Server', 'Client', 'Server/lobby'):
        p = os.path.join(ROOT, *d.split('/'), '__init__.py')
        if not os.path.exists(p):
            write(p, '')

    # 2) context 文件
    write(os.path.join(ROOT, 'Server', 'context.py'), SERVER_CONTEXT)
    write(os.path.join(ROOT, 'Client', 'context.py'), CLIENT_CONTEXT)

    # 3) 拆分服务端/客户端系统类
    refactor_system('Server', 'ZE_LU_serverSystem.py', 'class ZE_LU_serverSystem',
                    SERVER_MODULES, SERVER_STAY, SERVER_HEADER, SERVER_NEW_CLASS)
    refactor_system('Client', 'ZE_LU_clientSystem.py', 'class ZE_LU_clientSystem',
                    CLIENT_MODULES, CLIENT_STAY, CLIENT_HEADER, CLIENT_NEW_CLASS)

    # 4) 公共文件迁移
    old_modname = "ModName = __file__.rsplit('/'if'/'in __file__ else'.', 2)[-2]"
    new_modname = ("_P = __file__.replace('\\\\', '/')\n"
                   "ModName = _P.rstrip('/').rsplit('/', 3)[-3] if '/' in _P else _P.rsplit('.', 3)[-3]")
    move_with_edits('config.py', 'Public/config.py', [
        (old_modname, new_modname),
        ("HUD_UI_CLS = 'LUScripts.ZecHudUi.ZecHudScreen'", "HUD_UI_CLS = 'LUScripts.Client.ZecHudUi.ZecHudScreen'"),
        ("FORM_UI_CLS = 'LUScripts.ZecFormUi.ZecFormScreen'", "FORM_UI_CLS = 'LUScripts.Client.ZecFormUi.ZecFormScreen'"),
        ("TOUCH_UI_CLS = 'LUScripts.ZecTouchUi.ZecTouchScreen'", "TOUCH_UI_CLS = 'LUScripts.Client.ZecTouchUi.ZecTouchScreen'"),
    ])
    move_with_edits('draggableButton.py', 'Public/draggableButton.py', [])

    # 5) UI 文件迁移并改引用
    move_with_edits('ZecHudUi.py', 'Client/ZecHudUi.py', [
        ('import config as DB', 'from LUScripts.Public import config as DB'),
    ])
    move_with_edits('ZecTouchUi.py', 'Client/ZecTouchUi.py', [
        ('from LUScripts.draggableButton import DraggableButton as ScreenNode',
         'from LUScripts.Public.draggableButton import DraggableButton as ScreenNode'),
        ('from LUScripts import draggableButton as DBTN',
         'from LUScripts.Public import draggableButton as DBTN'),
        ('import config as DB', 'from LUScripts.Public import config as DB'),
    ])
    move_with_edits('ZecFormUi.py', 'Client/ZecFormUi.py', [])

    # 6) modMain 注册路径
    write(os.path.join(ROOT, 'modMain.py'), MODMAIN)
    print('WROTE modMain.py')
    print('DONE')


if __name__ == '__main__':
    main()
