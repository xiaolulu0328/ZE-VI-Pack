# -*- coding: utf-8 -*-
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
from LUScripts.Server.projectile import ProjectileMixin

eventList = []
def Listen(funcOrStr=None, EN=serverApi.GetEngineNamespace(), ESN=serverApi.GetEngineSystemName(), priority=0):
    def binder(func):
        eventList.append((EN, ESN, funcOrStr if isinstance(funcOrStr, str)else func.__name__, func, priority))
        return func
    return binder(funcOrStr)if callable(funcOrStr)else binder

class ZE_LU_serverSystem(CoreMixin, PingMixin, ZeidMixin, ForbidMixin, PlayerMixin, AdminMixin, StorageMixin, ForbidListMixin, OpConfigMixin, BroadcastMixin, CommandMixin, ProjectileMixin, serverApi.GetServerSystemCls()):
    # 依赖云端的 /zec 子指令：都要拿 uid、读写 op_config / 封禁名单，
    # 非联机大厅（单机、本地开房）没有这些组件，直接拦掉并给出可读原因，
    # 不要放进去让它们在半路抛 AttributeError 变成「脚本层无响应」。
    CLOUD_SUBS = ('admin', 'forbid', 'forbidzeid', 'unforbid', 'zeid')
    # 非联机大厅里禁用的云端指令 -> 给玩家看的中文说明
    CLOUD_SUB_TEXT = {
        'admin': '授予/剥夺管理员（云端 op_config）',
        'forbid': '云端封禁名单',
        'forbidzeid': '按 ZEID 云端封禁',
        'unforbid': '解除云端封禁',
        'zeid': '查询 ZEID（需要云端玩家 UID）',
    }
    # 本地 tag / 本地流程类指令：不碰云端，管理员能用，
    # 操作员（OP 等级 >= 2，含房主）也能用 —— 不需要进管理员名单。
    OP_SUBS = ('chapter', 'difficulty', 'chaplock', 'difflock',
               'start', 'preload', 'skilldrop')

    def __init__(self, namespace, systemName):
        super(ZE_LU_serverSystem, self).__init__(namespace, systemName)
        for EN, ESN, eventName, callback, priority in eventList:
            self.ListenForEvent(EN, ESN, eventName, self, callback, priority)

        for i in banblock:
            serverApi.GetEngineCompFactory().CreateBlockUseEventWhiteList(levelId).AddBlockItemListenForUseEvent("{}:0".format(i))

        self.lobbyComp = serverApi.GetEngineCompFactory().CreateLobbyGame(levelId)
        self.roomInfo = self.lobbyComp.GetRoomInfo()

        # forbid 云端封禁的本地缓存：uid -> {'until':int,'room':str}
        # 只用于减少进房时的网络请求，权威数据永远在云端
        self._forbidCache = {}

        # 权限等级缓存：playerId -> 0/1/2...
        # 引擎若没有 GetPermissionLevel，就靠 PlayerPermissionChangeServerEvent
        # 和本脚本自己的 SetPermissionLevel 调用把等级记账在这里
        self._opLevels = {}

        # forbid 房间级封禁清单镜像：{ZEID: 解封时间戳}
        # 对应云端 uid=0 公共存储里的 DB.FORBID_LIST_KEY
        # 单玩家维度接口在部分环境拿不到数据时，靠这份清单兜住
        self._forbidList = {}

        # 全服广播信标：uid=0 公共存储里的 DB.FORBID_PING_KEY
        # 别的房间 forbidzeid 成功后序号会变，本房间轮询到变化就重新校验所有在线玩家
        self._forbidPing = 0

        # 尚未被云端确认的封禁：uid -> until
        # 本环境实测 LobbySetStorageAndUserItem 会失败（回调拿到 None），
        # 写入失败时云端那个 key 根本不存在，读回来是「空列表」而不是「值为 0」。
        # 所以「云端没有这条记录」只能当成「不知道」，绝不能当成「没有封禁」——
        # 否则刚封的人一重进就被放行，并且本地记录会被一起清掉，封禁彻底失效。
        self._forbidPending = {}

        # ===== 管理员名单（云端 op_config 下发，本地不再硬编码 uid）=====
        # 云端结构：{'superadmin': ['ZEID', ...], 'admin': ['ZEID', ...]}
        # 只认 ZEID，uid 不落地；ZEID 反解失败的一律忽略（防止云端写错把陌生人放进来）
        self._opConfig = {'superadmin': [], 'admin': []}
        self._opConfigLoaded = False

        # ===== 非联机大厅的本地管理员名单（按玩家名）=====
        # 大厅房间只认云端 ZEID；非大厅环境（单机/本地开房）云端通道不可用，
        # 改读 config.py 的 ADMIN_NAMES，按玩家名判定，见 _IsNameAdmin。
        self._lobbyEnv = None      # None=还没探测，True=大厅，False=非大厅
        self._lobbyEnvVerified = False  # 是否已用「玩家 uid 是否真实」复核过大厅判定
        self._adminNames = None    # 规范化后的名字集合（小写），首次用到时构建

        # 本房间已经公告过的管理员变更：zeid -> 时间戳(秒)
        # 执行者所在房间由 /zec admin 当场公告，随后 op_config 轮询也会发现名单变化，
        # 靠这张表避免同一件事在同一房间重复刷公告。
        self._adminAnnounced = {}

        # 本房间已经公告过的封禁：zeid -> 时间戳(秒)
        # 执行者所在房间在封禁成功时就 /say 过了；被封者若在别的房间，
        # 那个房间通过轮询清单/信标发现后自行踢人并公告，靠这张表避免重复刷屏。
        self._forbidAnnounced = {}

        # ===== /ze_laba 全服广播 =====
        # uid=0 公共存储里的 DB.LABA_KEY 信箱：{'seq': 毫秒时间戳, 'text': 广播文本}
        # 发起房间写一条，所有房间（含发起房间自己）轮询到新序号就播放，
        # 发起房间靠先记下自己的 seq 来跳过自己发的那条，不会重复播。
        # _labaReady：完成过一次轮询（无论信箱是否已有值）才算就绪；
        # 否则开局信箱为空时永远停在 seq=0，第一条广播会被误当基线吞掉。
        # _labaBootMs：本房间启动时刻。seq 早于它的广播是开局前就躺在信箱里的旧消息，
        # 只记基线不回放；晚于它的都是房间开起来之后的新广播，必须播。
        self._labaSeq = 0
        self._labaReady = False
        self._labaBootMs = int(time.time() * 1000)

        # 启动后拉一次清单，并按 DB.FORBID_LIST_REFRESH 周期刷新
        # （放在 AddTimer 里，避免 __init__ 里同步发网络请求）
        try:
            gameComp = CF.CreateGame(levelId)
            gameComp.AddTimer(1.0, self._LoadForbidList)
            gameComp.AddRepeatedTimer(DB.FORBID_LIST_REFRESH, self._LoadForbidList)
            gameComp.AddTimer(2.0, self._LoadForbidPing)
            gameComp.AddRepeatedTimer(DB.FORBID_PING_REFRESH, self._LoadForbidPing)
            gameComp.AddTimer(0.5, self._LoadOpConfig)
            gameComp.AddRepeatedTimer(DB.OP_CONFIG_REFRESH, self._LoadOpConfig)
            gameComp.AddTimer(3.0, self._LoadLaba)
            gameComp.AddRepeatedTimer(DB.LABA_REFRESH, self._LoadLaba)
        except Exception as e:
            print '[zec] forbid list timer init error err={}'.format(e)

        # 经验瓶子弹：需要 entity tick 事件做逐帧命中判定（移植自旧 ZeProjectileScript）
        serverApi.AddEntityTickEventWhiteList('minecraft:xp_bottle')

        # serverApi.AddEntityTickEventWhiteList('minecraft:husk')
        # serverApi.AddEntityTickEventWhiteList('minecraft:zombie')
        # serverApi.AddEntityTickEventWhiteList('minecraft:creeper')
        
    # 第三个参数必须是对端系统在 RegisterSystem 时注册的名字。
    # modMain.py 里客户端注册名是 'ZE_LU_clientSystem'（不是模板的 'ClientSystem'），
    # 填错会导致 NotifyToServer('ClientEvent', ...) 永远收不到。
    @Listen('ClientEvent', DB.ModName, 'ZE_LU_clientSystem')
    def OnGetClientEvent(self, args):
        funcArgs = args.get('args', ({},))
        if len(funcArgs)==1 and isinstance(funcArgs[0], dict):
            funcArgs[0]['__id__'] = args['__id__']
        getattr(self, args['funcName'])(*funcArgs, **args.get('kwargs', {}))
    # ---------- ZEID：uid <-> 对外封禁编号 ----------
    # 玩家 uid 是可反查账号的敏感数字，对外一律只说 ZEID。
    # 计算：z = ((uid * ZEID_KEY) & 0xFFFFFFFF) ^ ZEID_MASK
    #       ZEID = base36(z) 左补零到 7 位 + 1 位校验字符（共 8 位，小写）
    # 反解：uid = ((base36解码 ^ ZEID_MASK) * ZEID_KEY 的模 2^32 逆元) & 0xFFFFFFFF
    # 因为 ZEID_KEY 是奇数，乘法在 2^32 上是双射，所以能无损反解；
    # 又因为要同时知道 ZEID_KEY 和 ZEID_MASK 才能算，外人拿到 ZEID 也还原不出 uid。
    _ZEID_DIGITS = '0123456789abcdefghijklmnopqrstuvwxyz'
    _ZEID_BODY_LEN = 7

    @Listen('CustomCommandTriggerServerEvent')
    def CustomCommandTriggerServerEvent(self, args):
        # /ze_laba 是独立指令，先于 /zec 的闸口处理
        if args.get('command') == 'ze_laba':
            self._DoLabaCommand(args)
            return
        if args['command'] != 'zec':
            return
        # 入口权限：管理员名单来自云端 op_config（superadmin / admin 两份 ZEID 列表）
        # 例外：zeid 是查询类指令，任何人都能查（含查自己），结果只单播给发起人
        operatorId = args['origin']['entityId']
        uid = self._UidOf(operatorId)
        try:
            sub = args['args'][0]['value']
        except Exception:
            sub = ''
        # 入口日志：事件真进到脚本层就一定打这一行。
        # 如果 /zec admin 在日志里连 [zec] cmd= 都没有，说明 CustomCommandTriggerServerEvent
        # 压根没被触发 —— 那是指令 json 参数形态/解析层的问题，与脚本无关，别在脚本里找。
        print '[zec] cmd={} sub={} uid={} zeid={} admin={} super={}'.format(
            args.get('command'), sub, uid, self._ZeidFromUid(uid),
            self._IsAdmin(uid, operatorId), self._IsSuperAdmin(uid, operatorId))
        # 云端指令闸口：非联机大厅没有 uid / op_config / 云端封禁存储，一律拦掉。
        # 放在 admin 分支之前，连 zeid 这种「公开查询」也一起拦 —— 没有云端 UID 查不出东西。
        if self._IsCloudSub(sub) and not self._IsLobbyEnv():
            self._BlockCloudSub(args, operatorId, sub)
            return
        # admin 必须自己进闸：名单没加载 / 自己不在名单里时也要给明确回执。
        # 否则会被下面统一的权限闸口吞掉，而客户端拿不到可翻译的 return_msg_key 时
        # 什么都不显示，表现就是「脚本层无响应」。
        # 另外放行两类：zeid/admin/gui 自己管权限；
        # 本地 tag 类指令（OP_SUBS）对操作员开放，不必进管理员名单。
        if (self._IsAdmin(uid, operatorId)
                or sub in ('zeid', 'admin', 'gui')
                or (self._IsOpSub(sub) and self._IsOperator(operatorId))):
            Command = args['args'][0]
            if Command['value'] == 'chapter':
                CMD('/tag @s add chapter' + str(args['args'][1]['value']), args['origin']['entityId'])
                args['return_msg_key'] = 'Zombies Escape Command:chapter executes successfully'

            if Command['value'] == 'difficulty':
                CMD('/tag @s add difficulty' + str(args['args'][1]['value']), args['origin']['entityId'])
                args['return_msg_key'] = 'Zombies Escape Command:difficulty executes successfully'

            if Command['value'] == 'chaplock':
                CMD('/tag @s add chaplock' + str(args['args'][1]['value']), args['origin']['entityId'])
                args['return_msg_key'] = 'Zombies Escape Command:chapter executes successfully'

            if Command['value'] == 'difflock':
                CMD('/tag @s add difflock' + str(args['args'][1]['value']), args['origin']['entityId'])
                args['return_msg_key'] = 'Zombies Escape Command:difficulty executes successfully'
            
            if Command['value'] == 'start':
                CMD('/tag @s add start', args['origin']['entityId'])
                args['return_msg_key'] = 'Zombies Escape Command:start executes successfully'

            if Command['value'] == 'preload':
                CMD('/tag @s add preload', args['origin']['entityId'])
                args['return_msg_key'] = 'Zombies Escape Command:preload executes successfully'

            if Command['value'] == 'skilldrop':
                CMD('/tag @s add skilldrop', args['origin']['entityId'])
                args['return_msg_key'] = 'Zombies Escape Command:skilldrop executes successfully'

            if Command['value'] == 'ban':
                if self._IsAdmin(uid, operatorId):
                    until, durationText = self._UntilFromArgs(args)
                    roomId = self._RoomId()
                    for playerId, xuid in self._TargetPlayers(args):
                        # ban 用 ExtraData，必须作用在在线实体上
                        if playerId is None:
                            continue
                        # 超级管理员不可被封禁（避免把自己或服主锁在门外）
                        if self._IsSuperAdmin(xuid, playerId):
                            CMD('/say §c目标 §e{}§c 是超级管理员，不可封禁'.format(
                                CF.CreateName(playerId).GetName()))
                            continue
                        playerName = _SafeText(CF.CreateName(playerId).GetName())
                        # 1) 用 SetExtraData 打上封禁状态 + 解封时间 + 房间号（都存字符串，保险）
                        extraComp = CF.CreateExtraData(playerId)
                        extraComp.SetExtraData(DB.BAN_STATE_KEY, '1')
                        extraComp.SetExtraData(DB.BAN_UNTIL_KEY, str(until))
                        extraComp.SetExtraData(DB.BAN_ROOM_KEY, roomId)
                        # 2) 广播 + 踢出（房主先移交）
                        CMD('/say §e{}§c被管理员封禁 roomID:{} 时长:{}'.format(playerName, roomId, durationText))
                        self._KickWithHostCheck(playerId, operatorId, '§c你已被管理员封禁 roomID:{} 时长:{}'.format(roomId, durationText))
                    args['return_msg_key'] = 'Zombies Escape Command:ban executes successfully'

            # forbid      : /zec forbid <玩家> <times> <unit>      —— args1，目标选择器
            # forbidzeid  : /zec forbidzeid <ZEID> <times> <unit>  —— args5，按 ZEID 封
            # 两条命令走同一套逻辑：_TargetPlayers 已经把 playerId / ZEID / uid 统一成 (playerId, uid)
            if Command['value'] == 'forbid' or Command['value'] == 'forbidzeid':
                if self._IsAdmin(uid, operatorId):
                    until, durationText = self._UntilFromArgs(args)
                    for playerId, xuid in self._TargetPlayers(args):
                        # 超级管理员不可被封禁
                        if self._IsSuperAdmin(xuid, playerId):
                            print '[zec] forbid skip superadmin uid={}'.format(xuid)
                            CMD('/say §c目标 §eZEID:{}§c 是超级管理员，不可封禁'.format(self._ZeidFromUid(xuid)))
                            continue
                        # ZEID 是对外唯一标识，公告与踢出提示都只用它，不暴露 uid
                        zeid = self._ZeidFromUid(xuid)
                        # 1) 先提交云端，并把本地缓存标记上（缓存是兜底，不代表云端已确认）
                        self._forbidCache[xuid] = {'until': until, 'ms': int(time.time()) * 1000}
                        self._ForbidCommit(xuid, playerId, until, durationText, zeid,
                                           operatorId=operatorId,
                                           ping=(Command['value'] == 'forbidzeid'))
                    args['return_msg_key'] = 'Zombies Escape Command:{} executes successfully'.format(Command['value'])

                else:
                    args['return_msg_key'] = 'You Not can use this Command'
                    args['return_failed'] = True

            if Command['value'] == 'zeid':
                # /zec zeid <玩家>：走 args6，只把该玩家的 ZEID 私下回给指令执行者
                # 不做权限校验 —— 普通玩家也可以查（含查自己），但结果永远只单播给发起人
                lines = []
                for playerId, xuid in self._TargetPlayers(args):
                    zeid = self._ZeidFromUid(xuid)
                    try:
                        playerName = _SafeText(CF.CreateName(playerId).GetName())
                    except Exception:
                        playerName = 'ZEID:' + zeid
                    lines.append('§e{} §f的 ZEID：§b{}'.format(playerName, zeid))
                    print '[zec] zeid uid={} zeid={} to={}'.format(xuid, zeid, operatorId)
                if lines:
                    # 只发给执行者（聊天框单播），其他玩家看不到
                    try:
                        msgComp = CF.CreateMsg(operatorId)
                        for line in lines:
                            msgComp.NotifyOneMessage(operatorId, line)
                    except Exception, e:
                        # 极端情况下单播失败：退回全服公告，确保发起人仍能拿到 ZEID
                        print '[zec] zeid notify error err={}'.format(e)
                        CF.CreateGame(levelId).SetNotifyMsg(' | '.join(lines))
                args['return_msg_key'] = 'Zombies Escape Command:zeid executes successfully'

            if Command['value'] == 'unforbid':
                # /zec unforbid <ZEID>：只在 args5 提供，必须写 ZEID，不收目标选择器
                if self._IsAdmin(uid, operatorId):
                    for playerId, xuid in self._TargetPlayers(args):
                        zeid = self._ZeidFromUid(xuid)
                        # 云端 + 本地兜底 + 进程内缓存一起清（_ClearForbidStorage 内部会摘缓存）
                        self._ClearForbidStorage(xuid, playerId if playerId is not None else self._PlayerIdByUid(xuid))
                        # 再兜一次：即便云端写入与本地 ExtraData 都失败，缓存也必须立刻失效
                        self._forbidCache.pop(xuid, None)
                        if zeid:
                            self._forbidList.pop(zeid, None)
                            # 解封后清掉公告去重记录：同一人下次再被封要能重新公告
                            # 去重键形如 'zeid|until'，所以按前缀清
                            prefix = zeid + '|'
                            for k in list(self._forbidAnnounced.keys()):
                                if str(k).startswith(prefix):
                                    self._forbidAnnounced.pop(k, None)
                        CMD('/say §eZEID:{}§a已被管理员解除全服封禁'.format(zeid))
                        print '[zec] unforbid uid={} zeid={} cache_left={}'.format(xuid, zeid, xuid in self._forbidCache)
                    args['return_msg_key'] = 'Zombies Escape Command:unforbid executes successfully'
                else:
                    args['return_msg_key'] = 'You Not can use this Command'
                    args['return_failed'] = True

            if Command['value'] == 'admin':
                # /zec admin add|remove <ZEID>：授予 / 剥夺普通管理员
                # 仅超级管理员（op_config.superadmin）可用；普通管理员无权调用
                # 整段包 try/except：万一参数形态不符导致抛异常，也必须留下日志和回执，
                # 否则客户端没消息、服务端也没行，看起来就是「脚本层无响应」。
                try:
                    rawArgs = []
                    for a in (args.get('args') or []):
                        if isinstance(a, dict):
                            rawArgs.append((a.get('name'), a.get('value')))
                        else:
                            rawArgs.append(a)
                    print '[zec] admin enter uid={} args={}'.format(uid, rawArgs)
                    self._DoAdminCommand(args, uid, operatorId)
                except Exception, e:
                    import traceback
                    print '[zec] admin exception err={}\n{}'.format(e, traceback.format_exc())
                    try:
                        CF.CreateMsg(operatorId).NotifyOneMessage(
                            operatorId, '§cadmin 执行异常：§e{}'.format(e))
                    except Exception:
                        pass
                    args['return_msg_key'] = 'You Not can use this Command'
                    args['return_failed'] = True
                return


        if args['command'] == 'zec':
            Command = args['args'][0]
            print 'zec'
            if Command['value'] == 'skin':
                CMD('/scoreboard players set @s {type} {var}'.format(type=args['args'][1]['value'], var=args['args'][2]['value']), args['origin']['entityId'])
                self.NotifyToClient(args['origin']['entityId'], 'ZecSkinEvent', {'type':args['args'][1]['value'],'var':args['args'][2]['value']})
                print args['origin']['entityId'], 'ZecSkinEvent', {'type':args['args'][1]['value'],'var':args['args'][2]['value']}
            elif Command['value'] == 'gui':
                # 打开/关闭自带的 HUD 设置面板（个人设置，不需要管理员）
                self.CallClient(args['origin']['entityId'], 'ZecGuiToggle', {})
                args['return_msg_key'] = 'Zombies Escape Command:gui executes successfully'

            elif (Command['value'] not in ('zeid', 'gui')
                  and not self._IsAdmin(uid, operatorId)
                  and not (self._IsOpSub(Command['value']) and self._IsOperator(operatorId))):
                # zeid / gui 是公开指令（查询编号 / 个人 HUD 设置），非管理员也算成功，这里不能翻回失败
                # chapter 等本地 tag 指令已经对操作员放行，同样不能在这里翻回失败
                args['return_msg_key'] = 'You Not can use this Command'
                args['return_failed'] = True

    @Listen('PlayerJoinMessageEvent')
    def PlayerJoinMessageEvent(self, args):
        self.lobbyComp = serverApi.GetEngineCompFactory().CreateLobbyGame(levelId)
        self.roomInfo = self.lobbyComp.GetRoomInfo()
        playerId = args['id']
        uid = self._UidOf(playerId)

        # 原生加入提示一律取消，是否补一条由下面的校验决定
        args['cancel'] = True

        now = int(time.time())

        # 管理员（superadmin / admin 名单里的人）不受任何封禁影响
        # 直接放行 + 补加入提示 + 提权 + 挂对应前缀
        if self._IsAdmin(uid, playerId):
            self._NotifyJoin(playerId)
            self._ApplyAdminPerm(playerId, uid)
            print '[zec] admin join uid={} zeid={} super={}'.format(
                uid, self._ZeidFromUid(uid), self._IsSuperAdmin(uid, playerId))
            return

        # 房主即使不在管理员名单里，也要保留操作员权限（房主身份自带 OP）。
        # 这里只补 OP、不挂管理员前缀 —— 前缀是管理员特权，被剥夺后不该再有。
        if self._IsHostPlayer(playerId):
            self._EnsureHostPerm(playerId)

        # ---------- 1) ban：SetExtraData 记录的封禁，只对本房间生效 ----------
        banUntil, banRoom = self._GetBanUntil(playerId)
        if banUntil > 0:
            roomId = self._RoomId()
            if banRoom and roomId and banRoom != roomId:
                # 别的房间的封禁，本房间不管
                banUntil = 0
        if banUntil > now:
            # 仍在封禁期内：阻止加入（不补加入提示），走统一的踢人兜底
            self._KickPlayerSafe(playerId, '§c你已被管理员封禁 roomID:{} 剩余:{}'.format(
                banRoom or self._RoomId(), self._FormatLeft(banUntil - now)))
            return
        if banUntil > 0:
            # 已到期，清掉封禁标记
            extraComp = CF.CreateExtraData(playerId)
            extraComp.SetExtraData(DB.BAN_STATE_KEY, '0')
            extraComp.SetExtraData(DB.BAN_UNTIL_KEY, '0')

        # ---------- 2) forbid：云端封禁，全房间生效 ----------
        # 云端查询是异步的，放行提示放在回调里补，避免先放行提示再被踢
        self._CheckForbidOnJoin(playerId, uid, now)

    # ---------- 经验瓶子弹判伤（移植自旧 ZeProjectileScript） ----------
    @Listen('EntityTickServerEvent')
    def EntityTickServerEvent(self, args):
        self._HandleProjectileTick(args)

    @Listen('SpawnProjectileServerEvent')
    def SpawnProjectileServerEvent(self, args):
        self._HandleProjectileSpawn(args)

    @Listen('ProjectileDoHitEffectEvent')
    def ProjectileDoHitEffectEvent(self, args):
        if CMD('/scoreboard players test @s player 1 1', args['srcId']) == CMD('/scoreboard players test @s player 1 1', args['targetId']):
            if args['hitTargetType'] == 'ENTITY':
                args['cancel'] = True
        # 经验瓶命中时补一次判伤
        self._HandleProjectileHitEffect(args)

    #op
    @Listen('PlayerPermissionChangeServerEvent')
    def PlayerPermissionChangeServerEvent(self, args):
        playerId = args['playerId']
        print 'PlayerPermissionChangeServerEvent'
        # 记账权限等级：引擎没有 GetPermissionLevel 时，_IsOperator 全靠这份缓存
        for key in ('newPermissionLevel', 'permissionLevel', 'level'):
            if key in args:
                try:
                    self._opLevels[playerId] = int(args[key])
                    print '[zec] op level pid={} level={}'.format(playerId, args[key])
                except Exception:
                    pass
                break
        uid = self._UidOf(playerId)
        # 管理员名单里的人保持 OP；被踢出名单的人在这里降回普通权限。
        # 房主例外：房主的 OP 来自房主身份，不在名单里也要保留（只摘管理员前缀）。
        if self._IsAdmin(uid, playerId):
            comp = serverApi.GetEngineCompFactory().CreateGame(levelId)
            comp.AddTimer(0.1, self.opgive, args)
        elif self._IsHostPlayer(playerId):
            self._EnsureHostPerm(playerId)

    #禁交互
    @Listen('ServerBlockUseEvent')
    def ServerBlockUseEvent(self, args):
        args["cancel"] = True

    #禁指令
    @Listen('CommandEvent')
    def CommandEvent(self, args):
        print 'CommandEvent'
        uid = CF.CreateHttp(levelId).GetPlayerUid(args['entityId'])
        if self._IsAdmin(uid, args['entityId']):
            return

        elif serverApi.GetEngineCompFactory().CreateGame(levelId).GetGameRulesInfoServer()['cheat_info']['command_blocks_enabled']:    
            if not args['command'].startswith('/zec'):
                CF.CreateMsg(args['entityId']).NotifyOneMessage(args['entityId'],"[§c反作弊§r] §c指令已禁用")
                args['cancel'] = True
    
    #禁魔法指令
    @Listen('ClientLoadAddonsFinishServerEvent')
    def ClientLoadAddonsFinishServerEvent(self, args):
        CF.CreateAiCommand(args['playerId']).Disable()

    #发言
    @Listen('ServerChatEvent')
    def ServerChatEvent(self, args):
        playerId = args['playerId']
        uid = self._UidOf(playerId)
        if self._IsAdmin(uid, playerId):
            prefix = self._AdminPrefix(uid, playerId)
            args["username"] = prefix + "§c" + args['username'] + "§f"
            CF.CreateName(playerId).SetPlayerPrefixAndSuffixName(prefix, '§c', '', '§c', '§c')

        for i in DB.banMessage:
            if i in args["message"]:
                CF.CreateMsg(args['playerId']).NotifyOneMessage(args['playerId'],"[§c反作弊§r] §c不合法的聊天字符")
                args['cancel'] = True

    @Listen('DamageEvent')
    def DamageEvent(self, args):
        # 不是所有伤害事件都带 customTag，用 get 兜住，避免 KeyError 刷日志
        if args.get('customTag') == "lightning":
            args['damage'] = 0
            