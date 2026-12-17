# -*- coding: utf-8 -*-
import server.extraServerApi as serverApi
import config as DB
import time
import json
CF = serverApi.GetEngineCompFactory()
levelId = serverApi.GetLevelId()
CMD = CF.CreateCommand(levelId).SetCommand
eventList = []
def Listen(funcOrStr=None, EN=serverApi.GetEngineNamespace(), ESN=serverApi.GetEngineSystemName(), priority=0):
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

class ZE_LU_serverSystem(serverApi.GetServerSystemCls()):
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
    def CallClient(self, playerId, funcName, *args, **kwargs):
        self.NotifyToClient(playerId, 'ServerEvent', DB.CreateEventData(funcName, args, kwargs))
    def CallAllClient(self, funcName, *args, **kwargs):
        self.BroadcastToAllClient('ServerEvent', DB.CreateEventData(funcName, args, kwargs))

    # ==================== HUD Ping：客户端往返测速 ====================
    # 客户端 _PingTick 发 {'t': 本地时间}，这里原样回送，客户端用 (now - t) 算 RTT
    # 不在这里做任何计算，避免服务端时钟与客户端时钟不同源导致误差
    def ZecPingPong(self, data):
        try:
            playerId = data.get('__id__')
            payload = {'t': data.get('t', 0)}
            if playerId is not None:
                self.CallClient(playerId, 'ZecPingBack', payload)
        except Exception as e:
            print '[zec] ping pong error err={}'.format(e)

    # ==================== /zec ban / forbid 封禁支撑 ====================
    # ban    -> SetExtraData 存在玩家实体上，只对当前房间生效（按 roomId 隔离）
    # forbid -> 存在联机大厅云端（LobbySetStorageAndUserItem），全房间生效
    # 两者都记录「封禁状态 + 解封时间戳(秒)」，进房时比对时间决定放行/踢出

    def _RoomId(self):
        roomInfo = self.roomInfo or {}
        try:
            return str(roomInfo.get('roomId', ''))
        except Exception:
            return ''

    def _UnitSeconds(self, unit):
        # 一个时间单位 = 多少秒（月按 30 天、年按 365 天估算）
        return {
            'second': 1,
            'minute': 60,
            'hour': 3600,
            'day': 86400,
            'week': 604800,
            'month': 2592000,
            'year': 31536000,
        }.get(unit, 86400)

    def _UnitLabel(self, unit):
        return {
            'second': '秒',
            'minute': '分钟',
            'hour': '小时',
            'day': '天',
            'week': '周',
            'month': '个月',
            'year': '年',
        }.get(unit, '天')

    def _ReadBanArgs(self, args):
        # 返回 (times, unit, 总秒数)；times 缺省 1、unit 缺省 day
        times = 1
        unit = 'day'
        try:
            if len(args['args']) > 2:
                times = args['args'][2].get('value', 1)
            if len(args['args']) > 3:
                unit = args['args'][3].get('value', 'day')
        except Exception:
            times, unit = 1, 'day'
        try:
            times = int(times)
        except Exception:
            times = 1
        return times, unit, times * self._UnitSeconds(unit)

    def _UntilFromArgs(self, args):
        # 返回 (解封时间戳, 时长描述文本)；times <= 0 视为永久
        times, unit, seconds = self._ReadBanArgs(args)
        if times <= 0:
            return 4102444800, '永久'
        return int(time.time()) + seconds, '{}{}'.format(times, self._UnitLabel(unit))

    def _FormatLeft(self, seconds):
        # 把剩余秒数格式化成 X天X小时X分钟X秒
        if seconds <= 0:
            return '0秒'
        seconds = int(seconds)
        parts = []
        for size, label in ((86400, '天'), (3600, '小时'), (60, '分钟'), (1, '秒')):
            if seconds >= size:
                parts.append('{}{}'.format(seconds // size, label))
                seconds = seconds % size
        return ''.join(parts[:2]) if parts else '0秒'

    # ---------- ZEID：uid <-> 对外封禁编号 ----------
    # 玩家 uid 是可反查账号的敏感数字，对外一律只说 ZEID。
    # 计算：z = ((uid * ZEID_KEY) & 0xFFFFFFFF) ^ ZEID_MASK
    #       ZEID = base36(z) 左补零到 7 位 + 1 位校验字符（共 8 位，小写）
    # 反解：uid = ((base36解码 ^ ZEID_MASK) * ZEID_KEY 的模 2^32 逆元) & 0xFFFFFFFF
    # 因为 ZEID_KEY 是奇数，乘法在 2^32 上是双射，所以能无损反解；
    # 又因为要同时知道 ZEID_KEY 和 ZEID_MASK 才能算，外人拿到 ZEID 也还原不出 uid。
    _ZEID_DIGITS = '0123456789abcdefghijklmnopqrstuvwxyz'
    _ZEID_BODY_LEN = 7

    def _ModInverse(self, a, m):
        # 扩展欧几里得：求 a 在模 m 下的乘法逆元
        oldR, r = a % m, m
        oldS, s = 1, 0
        while r:
            q = oldR // r
            oldR, r = r, oldR - q * r
            oldS, s = s, oldS - q * s
        if oldR != 1:
            return 0
        return oldS % m

    def _ZeidInvKey(self):
        # ZEID_KEY 的逆元只算一次，缓存在实例上
        inv = getattr(self, '_zeidInvKey', None)
        if inv is None:
            inv = self._ModInverse(DB.ZEID_KEY, 0x100000000)
            self._zeidInvKey = inv
        return inv

    def _ZeidCheck(self, body):
        # 加权和校验：第 i 位权重 (i+1)，避免手抄错一位还能反解成别人的 uid
        total = 0
        for idx, ch in enumerate(body):
            total += (idx + 1) * self._ZEID_DIGITS.index(ch)
        return self._ZEID_DIGITS[total % 36]

    def _IsRealUid(self, uid):
        # 是否是「真正的玩家 uid」：非联机大厅整房都是 INVALID_UID，
        # 传进引擎只会被拒（`uid should be int!!`）并静默超时，所以对外一律先过滤。
        try:
            u = int(uid)
        except Exception:
            return False
        return 0 < u < INVALID_UID

    def _ZeidFromUid(self, uid):
        # uid -> 8 位 ZEID；uid 非法返回 ''
        try:
            uid = int(uid)
        except Exception:
            return ''
        if uid <= 0 or uid >= INVALID_UID:
            return ''
        z = ((uid * DB.ZEID_KEY) & 0xFFFFFFFF) ^ DB.ZEID_MASK
        body = ''
        n = z
        while n:
            n, rem = divmod(n, 36)
            body = self._ZEID_DIGITS[rem] + body
        body = (body or '0').rjust(self._ZEID_BODY_LEN, '0')
        if len(body) > self._ZEID_BODY_LEN:
            return ''
        return body + self._ZeidCheck(body)

    def _UidFromZeid(self, zeid):
        # ZEID -> uid；格式不对或校验不过返回 None
        s = str(zeid or '').strip().lower()
        # 容忍玩家从聊天栏复制时带上前后缀
        for prefix in ('zeid:', 'zeid', 'ze:', 'zec:', '#'):
            if s.startswith(prefix):
                s = s[len(prefix):]
                break
        s = s.strip().strip('-_ ')
        if len(s) != self._ZEID_BODY_LEN + 1:
            return None
        body, check = s[:-1], s[-1]
        for ch in s:
            if ch not in self._ZEID_DIGITS:
                return None
        if self._ZeidCheck(body) != check:
            return None
        inv = self._ZeidInvKey()
        if not inv:
            return None
        uid = (((int(body, 36) ^ DB.ZEID_MASK) * inv) & 0xFFFFFFFF)
        if uid <= 0 or uid >= INVALID_UID:
            return None
        return uid

    def _PlayerIdByUid(self, uid):
        # 用 uid 反查在线玩家 playerId，不在线返回 None
        try:
            players = serverApi.GetPlayerList() or []
        except Exception:
            return None
        httpComp = CF.CreateHttp(levelId)
        for pid in players:
            try:
                if httpComp.GetPlayerUid(pid) == uid:
                    return pid
            except Exception:
                continue
        return None

    def _TargetPlayers(self, args):
        # 归一化被封禁目标，支持三种写法：
        #   1) args1 的 target 类型        -> [playerId, ...]
        #   2) args5 的 playerZEID 字符串  -> 反解成 uid，再尝试匹配在线玩家
        #   3) 直接写 uid 数字
        # 注意：playerId 和 uid 都是大整数，光看类型分不开，
        # 所以先拿在线玩家列表对一遍——是在线 playerId 就当 playerId，
        # 否则才当 uid（这样既能处理 target，也能处理 ZEID/uid）。
        # 统一返回 [(playerId|None, uid)]，playerId 为 None 表示该玩家当前不在线
        raw = args['args'][1].get('value')
        if not isinstance(raw, (list, tuple)):
            raw = [raw]
        httpComp = CF.CreateHttp(levelId)

        def _uidOfPid(pid):
            # 非联机大厅没有云端 UID：本地指令（ban）只需要 playerId，
            # 这里回 0 占位，别回 None，否则这条目标会被整个丢掉。
            if httpComp is None:
                return 0
            try:
                return httpComp.GetPlayerUid(pid)
            except Exception:
                return None

        try:
            onlineIds = serverApi.GetPlayerList() or []
        except Exception:
            onlineIds = []
        result = []
        for item in raw:
            if item in (None, ''):
                continue
            playerId = None
            uid = None
            if isinstance(item, (int, long)):
                if item in onlineIds:
                    # 在线 playerId
                    playerId = item
                    uid = _uidOfPid(item)
                else:
                    uid = int(item)
            elif isinstance(item, str):
                s = item.strip()
                # 先按 ZEID 反解（8 位、含校验位，全数字的 ZEID 也能正确识别）
                uid = self._UidFromZeid(s)
                if uid is None and s.isdigit():
                    n = int(s)
                    if n in onlineIds:
                        playerId = n
                        uid = _uidOfPid(n)
                    else:
                        uid = n
                elif uid is None:
                    # 不是 ZEID 也不是纯数字：当作 playerId（形如 "Player123"）
                    uid = _uidOfPid(item)
                    if uid is not None:
                        playerId = item
            if uid is None:
                continue
            if playerId is None:
                playerId = self._PlayerIdByUid(uid)
            result.append((playerId, uid))
        return result

    def _GetHostPlayerId(self):
        # 取当前房主的 playerId，取不到返回 None
        try:
            hostId = serverApi.GetHostPlayerId()
        except Exception:
            return None
        if hostId is None or hostId == -1:
            return None
        return hostId

    def _TransferHost(self, targetPlayerId, toPlayerId):
        # 把房主从 targetPlayerId 移交给 toPlayerId。
        # 现阶段 SDK 没有公开“设置房主”的接口，这里保留统一入口：
        # 若后续组件上出现 SetHostPlayerId / SetOwnerId 之类的写入接口，
        # 只需要在这个方法里补一行调用，其余封禁逻辑不用改。
        if not toPlayerId or toPlayerId == targetPlayerId:
            return False
        for name in ('SetHostPlayerId', 'SetOwnerId', 'TransferHost'):
            setter = getattr(self.lobbyComp, name, None)
            if callable(setter):
                try:
                    setter(toPlayerId)
                    return True
                except Exception:
                    pass
        print '[zec] no host-transfer api, skip transfer {} -> {}'.format(targetPlayerId, toPlayerId)
        return False

    def _KickWithHostCheck(self, targetPlayerId, operatorPlayerId, msg):
        # 被封禁者是房主时，先移交房主给指令执行者，再踢出
        if self._GetHostPlayerId() == targetPlayerId:
            self._TransferHost(targetPlayerId, operatorPlayerId)
            try:
                CMD('/say §e房主已移交给 §b{}'.format(CF.CreateName(operatorPlayerId).GetName()))
            except Exception:
                pass
        self._KickPlayerSafe(targetPlayerId, msg)

    def _KickPlayerSafe(self, playerId, msg):
        # 保底踢人：
        #   1) 先走联机大厅的 KickPlayer；
        #   2) 抛异常或明确返回 False，立刻退回 /kick 指令；
        #   3) 正常返回也挂一个 1 秒后的复核，玩家还在线就再补一刀，
        #      防止 KickPlayer 返回成功但实际没踢掉。
        ret = None
        try:
            ret = self.lobbyComp.KickPlayer(playerId, msg)
        except Exception as e:
            print '[zec] KickPlayer error pid={} err={}'.format(playerId, e)
            ret = False
        if ret is False:
            self._KickByCommand(playerId, msg)
            return False
        try:
            CF.CreateGame(levelId).AddTimer(1.0, lambda: self._KickByCommand(playerId, msg, verify=True))
        except Exception as e:
            print '[zec] kick verify timer error pid={} err={}'.format(playerId, e)
        return True

    def _KickByCommand(self, playerId, msg, verify=False):
        # /kick 兜底。verify=True 时先确认玩家还在线，已经踢掉就不再补刀
        try:
            if verify:
                online = serverApi.GetPlayerList() or []
                if playerId not in online:
                    return True
            name = _SafeText(CF.CreateName(playerId).GetName())
        except Exception as e:
            print '[zec] kick fallback resolve error pid={} err={}'.format(playerId, e)
            return False
        if not name:
            return False
        reason = str(msg)
        try:
            CMD('/kick {} {}'.format(name, reason))
        except Exception as e:
            print '[zec] kick fallback cmd error pid={} err={}'.format(playerId, e)
            return False
        print '[zec] kick fallback cmd pid={} name={}'.format(playerId, name)
        return True

    def _NotifyJoin(self, playerId):
        # 放行时用 SetNotifyMsg 仿造一条加入提示（原生提示已在 JoinMessageEvent 取消）
        playerName = _SafeText(CF.CreateName(playerId).GetName())
        CF.CreateGame(levelId).SetNotifyMsg('§e{} 加入了游戏'.format(playerName))

    def _WriteLocalForbid(self, playerId, until):
        # forbid 的本地兜底记录：写在该玩家实体的 ExtraData 上
        # 云端只是权威源，本地这份保证「云端不可用 / 回调慢」时也不会漏封
        try:
            CF.CreateExtraData(playerId).SetExtraData(DB.FORBID_KEY, str(until))
            return True
        except Exception as e:
            print '[zec] forbid extra write error pid={} err={}'.format(playerId, e)
            return False

    def _GetForbidUntilLocal(self, playerId):
        # 读本地兜底的 forbid 解封时间戳；没有记录返回 0
        try:
            val = CF.CreateExtraData(playerId).GetExtraData(DB.FORBID_KEY)
        except Exception:
            return 0
        if not val:
            return 0
        try:
            return int(val)
        except Exception:
            return 0

    def _WriteForbidStorage(self, uid, playerId, until, done=None):
        # forbid：把封禁状态+解封时间写入联机大厅云端（全服生效）
        # 写两处云端 + 一处本地：
        #   1) 房间维度（uid=0）云端键 DB.FORBID_LIST_KEY 里的 JSON 清单  <-- 权威通道
        #   2) 单玩家维度云端键 DB.FORBID_KEY                            <-- 可选补充
        #   3) 玩家 ExtraData（本地兜底，最可靠）
        # 权威通道之所以只能是 uid=0：实测日志里同一次 forbid，
        #   `forbid storage failed uid=<玩家uid> resp=None`
        #   `forbid list set ok uid=<玩家uid> count=1`
        # 同一接口、同一时刻，传玩家 uid 的回调恒为 None（本环境未开通单玩家存储），
        # 传 0 的房间级槽位读写都正常。所以 done(ok) 必须由房间清单的写入结果决定。
        if playerId is not None:
            self._WriteLocalForbid(playerId, until)

        # 云端写入还没被确认之前，先记在待确认表里。
        # 这一步很关键：上传失败时云端那个 key 根本不存在，
        # 之后读回来是「没有这条记录」而不是「值等于 0」，
        # 若不区分，刚封的人一重进就会被当成已解封放行。
        self._forbidPending[uid] = until

        def getter():
            # value 用整数而不是字符串：官方示例里 money/items 都是原生类型，
            # 字符串可能被网关当成非法值。读回来时 int() 两种都兼容。
            try:
                val = int(until)
            except Exception:
                val = 0
            return [{'key': DB.FORBID_KEY, 'value': val}]

        def callback(data, used):
            # 单玩家维度只是补充通道：成功与否都不改变结论，也不驱动 done
            if data is None:
                print '[zec] forbid storage unavailable uid={}（单玩家维度所有 uid 形态均失败，改走房间级清单）'.format(
                    repr(uid))
                return
            print '[zec] forbid storage ok uid={}({}) until={}'.format(
                repr(used), type(used).__name__, until)

        # uid 形态自适应：先试 int，再试 str（日志证明大厅事件里的 uid 是字符串）
        self._StorageWriteMulti(self._UidVariants(uid), getter, callback, tag='forbid-player')

        # 权威通道：房间级清单，done 由它的结果决定（需求：云端确认成功再踢人）
        self._ForbidListSet(uid, until, done)

    def _ForbidCommit(self, uid, playerId, until, durationText, zeid, operatorId=None, ping=False):
        # forbid / forbidzeid 的统一提交动作：
        #   先等云端返回「上传成功」，成功之后才广播 + 踢人（需求要求）
        #   云端失败时只写本地兜底并提示执行者，不假装已封禁
        state = {'done': False}

        def finish(ok):
            if state['done']:
                return
            state['done'] = True
            if ok:
                self._forbidPending.pop(uid, None)
                print '[zec] forbid confirmed uid={} zeid={} until={}'.format(uid, zeid, until)
            else:
                # 云端没存上：本地兜底仍在（ExtraData + 内存缓存），本房间照样拦得住，
                # 但别对外宣称全服生效，执行者需要知道这次没写进云端
                print '[zec] forbid NOT confirmed uid={} zeid={} until={} (local fallback only)'.format(uid, zeid, until)

            # 云端确认成功才向全服广播（forbidzeid）：其他房间轮询到信标变化会重校验
            if ok and ping:
                self._PublishForbidPing()

            if playerId is None:
                if ok:
                    CMD('/say §eZEID:{}§c被管理员全服封禁 时长:{}（该玩家当前不在线）'.format(zeid, durationText))
                else:
                    CMD('/say §eZEID:{}§c封禁已记录到本房间，云端上传失败 时长:{}'.format(zeid, durationText))
                # 本房间已经公告过，之后轮询到清单变化时不再重复
                self._forbidAnnounced[self._ForbidAnnounceKey(zeid, until)] = int(time.time())
                return

            try:
                playerName = _SafeText(CF.CreateName(playerId).GetName())
            except Exception:
                playerName = 'ZEID:' + zeid

            if ok:
                CMD('/say §e{}§c(ZEID:{})被管理员全服封禁 时长:{}'.format(playerName, zeid, durationText))
                self._KickWithHostCheck(playerId, operatorId, '§c你已被管理员全服封禁 时长:{} ZEID：{}'.format(durationText, zeid))
            else:
                # 云端没确认：仍然踢掉当前这个人（本地已拦住），但提示词说明情况
                CMD('/say §e{}§c(ZEID:{})被封禁 时长:{}（云端上传失败，仅本房间生效）'.format(playerName, zeid, durationText))
                self._KickWithHostCheck(playerId, operatorId, '§c你已被管理员封禁 时长:{} ZEID：{}'.format(durationText, zeid))
            # 本房间已经公告过，之后轮询到清单变化时不再重复
            self._forbidAnnounced[self._ForbidAnnounceKey(zeid, until)] = int(time.time())

        self._WriteForbidStorage(uid, playerId, until, done=finish)
        # 兜底：云端迟迟不回（网关超时），超时后按失败收尾，不能一直不踢
        CF.CreateGame(levelId).AddTimer(DB.FORBID_WRITE_TIMEOUT,
                                       lambda: finish(uid not in self._forbidPending))

    def _ForgetForbidCache(self, uid, playerId=None):
        # 解封 / 到期清理的统一入口：把进程内所有缓存一并摘掉，
        # 否则进房判定会读到残留缓存继续拦人
        self._forbidCache.pop(uid, None)
        self._forbidPending.pop(uid, None)
        zeid = self._ZeidFromUid(uid)
        if zeid:
            self._forbidList.pop(zeid, None)
        if playerId is not None:
            self._WriteLocalForbid(playerId, 0)
        return zeid

    def _ClearForbidStorage(self, uid, playerId=None):
        # 封禁到期/解封，清掉本地缓存 + 云端记录
        zeid = self._ForgetForbidCache(uid, playerId)

        def getter():
            return [{'key': DB.FORBID_KEY, 'value': '0'}]

        def callback(data, used):
            # 单玩家维度清不清得掉都不影响结论，房间清单才是判据
            if data is None:
                print '[zec] forbid clear skipped uid={}（单玩家维度全部形态失败）'.format(repr(uid))
                return
            print '[zec] forbid clear ok uid={}({})'.format(repr(used), type(used).__name__)

        self._StorageWriteMulti(self._UidVariants(uid), getter, callback, tag='forbid-clear')
        # 房间清单里摘掉该 ZEID，这一步必须落地，否则下次进房又被清单拦住
        self._ForbidListSet(uid, 0)

    # ---------- 联机大厅存储通道封装 ----------
    # 统一入口：orderId 一律传 None（非购买类写入传空串 '' 会被网关判成非法订单，
    # 直接返回 404 页面——这就是日志里那两段 <title>404 Page Not Found</title> 的来源）

    def _StorageOk(self, data):
        # 判定一次云端响应是否真的是有效数据，而不是 HTML 错误页
        if not isinstance(data, dict) or not data:
            return False
        if 'entity' not in data:
            return False
        return True

    def _StorageWriteOk(self, data):
        # 写接口的成功判定：除结构正确外还要看返回码
        # code: 0 成功 / 2 数据冲突 / 5 订单冲突（官方 lobbyGoodsServerSystem 的说明）
        if not self._StorageOk(data):
            return False
        try:
            code = data.get('code', 0)
        except Exception:
            code = 0
        if code in (None, 0):
            return True
        print '[zec] storage write code={} resp={}'.format(code, self._StorageBrief(data))
        return False

    def _StorageBrief(self, data):
        # 日志里只留 200 字，避免把整页 HTML 打进日志
        try:
            return repr(data)[:200]
        except Exception:
            return '<unrepr>'

    def _StorageWrite(self, uid, getter, callback):
        # 闸口：uid 非 0 且不是真实 uid 时，引擎会打 `LobbySetStorageAndUserItem
        # should be int!!!` 并永不回调，这里直接按失败返回，交给上层降级。
        if uid != 0 and not self._IsRealUid(uid):
            return False
        try:
            httpComp = CF.CreateHttp(levelId)
        except Exception as e:
            print '[zec] CreateHttp failed err={}'.format(e)
            return False
        if httpComp is None:
            print '[zec] CreateHttp None（非联机大厅环境）'
            return False
        try:
            httpComp.LobbySetStorageAndUserItem(callback, uid, None, getter)
            return True
        except Exception as e:
            print '[zec] storage write error uid={}({}) err={}'.format(
                repr(uid), type(uid).__name__, e)
            return False

    def _StorageRead(self, uid, keys, callback):
        # 同上：无云端 uid 的查询只会换来一句 `LobbyGetStorage uid should be int!!`，
        # 直接不发，让调用方走 room-list / 本地兜底。
        if uid != 0 and not self._IsRealUid(uid):
            return False
        try:
            httpComp = CF.CreateHttp(levelId)
        except Exception as e:
            print '[zec] CreateHttp failed err={}'.format(e)
            return False
        if httpComp is None:
            print '[zec] CreateHttp None（非联机大厅环境）'
            return False
        try:
            httpComp.LobbyGetStorage(callback, uid, keys)
            return True
        except Exception as e:
            print '[zec] storage read error uid={}({}) err={}'.format(
                repr(uid), type(uid).__name__, e)
            return False

    # ---------- uid 归一 ----------
    # 引擎侧对 uid 有硬校验：传字符串会直接在调用阶段被拒，
    # 日志为 `LobbySetStorageAndUserItem should be int!!!`，而且**不会回调**，
    # 结果就是整轮流程白等到超时（表现为「只打了一次 miss 就静默」）。
    # 所以这里不再试字符串形态，统一归一到 int；不是合法数字的直接返回空表（调用方按失败处理）。
    def _UidVariants(self, uid):
        try:
            if isinstance(uid, basestring):
                text = uid.strip()
                if not text.isdigit():
                    print '[zec] storage uid not int: {}({})'.format(repr(uid), type(uid).__name__)
                    return []
                u = int(text)
            else:
                u = int(uid)
        except Exception as e:
            print '[zec] storage uid normalize error uid={} err={}'.format(repr(uid), e)
            return []
        # uid=0 是房间维度公共槽位（op_config / 封禁清单 / 广播信箱），永远合法；
        # 玩家维度必须是真实 uid，非联机大厅的 4294967295 直接跳过，别让引擎刷报错。
        if u != 0 and not self._IsRealUid(u):
            print '[zec] storage skip uid={}（非联机大厅无云端 uid）'.format(u)
            return []
        return [u]

    def _StorageWriteMulti(self, uids, getter, callback, tag='write'):
        # 依次尝试每种 uid 形态；全部失败时回 (None, None)
        state = {'i': 0}

        def step():
            i = state['i']
            if i >= len(uids):
                callback(None, None)
                return
            state['i'] = i + 1
            u = uids[i]

            def cb(data):
                if self._StorageWriteOk(data):
                    print '[zec] storage {} ok uid={}({})'.format(
                        tag, repr(u), type(u).__name__)
                    callback(data, u)
                    return
                print '[zec] storage {} miss uid={}({}) resp={}'.format(
                    tag, repr(u), type(u).__name__, self._StorageBrief(data))
                step()

            if not self._StorageWrite(u, getter, cb):
                step()

        step()

    def _StorageReadMulti(self, uids, keys, callback, tag='read'):
        state = {'i': 0}

        def step():
            i = state['i']
            if i >= len(uids):
                callback(None, None)
                return
            state['i'] = i + 1
            u = uids[i]

            def cb(data):
                if self._StorageOk(data):
                    print '[zec] storage {} ok uid={}({})'.format(
                        tag, repr(u), type(u).__name__)
                    callback(data, u)
                    return
                print '[zec] storage {} miss uid={}({}) resp={}'.format(
                    tag, repr(u), type(u).__name__, self._StorageBrief(data))
                step()

            if not self._StorageRead(u, keys, cb):
                step()

        step()

    def _ForbidListSet(self, uid, until, done=None):
        # 房间维度清单：uid=0 的公共存储里放一份 {ZEID: 解封时间戳} JSON
        # 单玩家维度读不到时，靠这份清单判定；uid 只在内网出现，清单对外只有 ZEID
        zeid = self._ZeidFromUid(uid)
        if not zeid:
            if done:
                done(False)
            return
        try:
            until = int(until or 0)
        except Exception:
            until = 0
        if until > 0:
            self._forbidList[zeid] = until
        else:
            # 解封时把条目摘掉，清单不会无限膨胀
            self._forbidList.pop(zeid, None)

        def getter():
            try:
                text = json.dumps(self._forbidList)
            except Exception:
                text = '{}'
            return [{'key': DB.FORBID_LIST_KEY, 'value': text}]

        def callback(data):
            if self._StorageWriteOk(data):
                print '[zec] forbid list set ok uid={} count={}'.format(uid, len(self._forbidList))
                if done:
                    done(True)
                return
            print '[zec] forbid list failed resp={}'.format(self._StorageBrief(data))
            if done:
                done(False)

        if not self._StorageWrite(0, getter, callback):
            if done:
                done(False)

    def _LoadForbidList(self):
        # 启动时把房间级封禁清单拉进本地镜像，之后进房判定不必等网络
        # 非联机大厅没有云端存储：直接空转，别再每 30 秒打一条 no resp
        if not self._IsLobbyEnv():
            return
        def callback(data):
            if not self._StorageOk(data):
                print '[zec] forbid list load no resp resp={}'.format(self._StorageBrief(data))
                return
            found = False
            for item in (data.get('entity') or {}).get('data', []):
                if item.get('key') != DB.FORBID_LIST_KEY:
                    continue
                found = True
                text = item.get('value') or '{}'
                try:
                    loaded = json.loads(text) if isinstance(text, str) else (text or {})
                except Exception:
                    print '[zec] forbid list parse error text={}'.format(repr(text)[:120])
                    continue
                if not isinstance(loaded, dict):
                    continue
                # 每次都用云端清单重建本地镜像：解封删掉的条目必须一起消失，
                # 否则本地会一直挂着已经不存在的封禁
                fresh = {}
                for zeid, until in loaded.items():
                    try:
                        u = int(until or 0)
                    except Exception:
                        u = 0
                    if u:
                        fresh[str(zeid)] = u
                self._forbidList = fresh
                print '[zec] forbid list loaded count={}'.format(len(self._forbidList))
            if not found:
                # 清单键不存在说明云端从来没有成功写入过这份清单，
                # 这时不能把本地镜像清空，否则刚封的人立刻被放行
                print '[zec] forbid list key absent，保留本地镜像 count={}'.format(len(self._forbidList))

        self._StorageRead(0, [DB.FORBID_LIST_KEY], callback)

    # ==================== 全服广播：forbidzeid 成功后让所有房间重新校验 ====================
    # 网易 Mod SDK 没有跨房间发消息的接口（Lobby* 里只有本房间的 KickPlayer / SetNotifyMsg），
    # 所以「通知所有在线房间」用 uid=0 公共存储做信箱：
    # 房主执行 forbidzeid 成功后写一个单调递增的信标，其他房间轮询到变化就重校验所有在线玩家。
    def _PublishForbidPing(self):
        # 用时间戳当序号：不需要读-改-写，天然单调递增，也避免多房间并发覆盖丢号
        seq = int(time.time() * 1000)
        self._forbidPing = seq

        def getter():
            return [{'key': DB.FORBID_PING_KEY, 'value': str(seq)}]

        def callback(data):
            if not self._StorageOk(data):
                print '[zec] forbid ping write no resp resp={}'.format(self._StorageBrief(data))
                return
            print '[zec] forbid ping published seq={}'.format(seq)

        if self._StorageWrite(0, getter, callback):
            print '[zec] forbid ping publish seq={}'.format(seq)
        return seq

    def _LoadForbidPing(self):
        # 轮询信箱：序号变了说明别的房间封了人，本房间要重新校验所有在线玩家
        if not self._IsLobbyEnv():
            return
        def callback(data):
            if not self._StorageOk(data):
                return
            seq = 0
            for item in (data.get('entity') or {}).get('data', []):
                if item.get('key') != DB.FORBID_PING_KEY:
                    continue
                try:
                    seq = int(item.get('value') or 0)
                except Exception:
                    seq = 0
                break
            if seq <= 0:
                return
            if self._forbidPing <= 0:
                # 首次拉到信标，只记基准，不触发全量重校验，避免开局误踢
                self._forbidPing = seq
                print '[zec] forbid ping baseline seq={}'.format(seq)
                return
            if seq == self._forbidPing:
                return
            print '[zec] forbid ping changed {} -> {}, recheck all'.format(self._forbidPing, seq)
            self._forbidPing = seq
            self._RecheckAllOnline()

        self._StorageRead(0, [DB.FORBID_PING_KEY], callback)

    # ==================== /ze_laba 全服广播 ====================
    # 跨房间唯一可用通道仍是联机大厅 uid=0 公共存储 + 轮询
    # （SDK 没有 LobbyBroadcast / LobbySendMsg / LobbyGetAllRoom 之类的接口）
    # 发起房间写 {'seq': 毫秒时间戳, 'text': 广播文本} 到 DB.LABA_KEY，
    # 所有房间轮询到新序号就播放 title/subtitle/聊天栏；
    # 发起房间先记下自己的 seq，轮询读到相同序号直接跳过，不会重复播。

    def _LabaShow(self, text):
        # py2 坑：text 若是 unicode（GetName/json.loads 都可能返回 unicode），
        # '/say {}'.format(unicode) 会按 ascii 解码直接抛 UnicodeDecodeError。
        # 统一归一成 utf-8 bytes 再拼格式串。
        if isinstance(text, unicode):
            text = text.encode('utf-8')
        # 本房间播放：title 固定「§e全服广播」，subtitle 放消息正文，聊天栏再补一条
        try:
            CMD('/playsound ui.toast.challenge_complete @a')
            CMD('/title @a subtitle §f{}'.format(text))
            CMD('/title @a title §e全服广播')
        except Exception as e:
            print '[zec] laba title error err={}'.format(e)
        try:
            CMD('/say {}'.format(text))
        except Exception as e:
            print '[zec] laba say error err={}'.format(e)

    def _PublishLaba(self, text):
        seq = int(time.time() * 1000)
        self._labaSeq = seq
        payload = {'seq': seq, 'text': text}

        def getter():
            return [{'key': DB.LABA_KEY, 'value': json.dumps(payload)}]

        def callback(data):
            if not self._StorageOk(data):
                print '[zec] laba publish no resp resp={}'.format(self._StorageBrief(data))
                return
            print '[zec] laba published seq={}'.format(seq)

        if self._StorageWrite(0, getter, callback):
            print '[zec] laba publish seq={}'.format(seq)
        return seq

    def _LoadLaba(self):
        if not self._IsLobbyEnv():
            # 没有云端信箱就标成已就绪，别让 /ze_laba 一直停在「未就绪」
            self._labaReady = True
            return
        def callback(data):
            if not self._StorageOk(data):
                # 网络失败也算完成过一次轮询，避免永远卡在「未就绪」状态
                self._labaReady = True
                return
            self._labaReady = True
            seq = 0
            text = None
            for item in (data.get('entity') or {}).get('data', []):
                if item.get('key') != DB.LABA_KEY:
                    continue
                try:
                    payload = json.loads(item.get('value') or '')
                except Exception:
                    payload = None
                if isinstance(payload, dict):
                    try:
                        seq = int(payload.get('seq') or 0)
                    except Exception:
                        seq = 0
                    text = payload.get('text')
                break
            if seq <= 0 or not text:
                return
            self._labaReady = True
            if self._labaSeq <= 0 and seq <= self._labaBootMs:
                # 开局前就躺在信箱里的旧广播，只记基线不回放
                self._labaSeq = seq
                print '[zec] laba baseline seq={}'.format(seq)
                return
            if seq == self._labaSeq:
                # 自己发的那条，或已经播过的旧广播
                return
            # py2 坑：text 可能是 unicode（json.loads 返回），直接 format/print
            # 会按 ascii 编码炸（'ascii' codec can't encode），先归一 utf-8 bytes
            if isinstance(text, unicode):
                text = text.encode('utf-8')
            print '[zec] laba received seq={} text={}'.format(seq, text)
            self._labaSeq = seq
            self._LabaShow(text)

        self._StorageRead(0, [DB.LABA_KEY], callback)

    # ==================== /zec admin：云端 op_config 管理员名单 ====================
    # 云端 uid=0 公共存储里的 op_config 键，值形如：
    #   {'superadmin': ['zeid1'], 'admin': ['zeid2', 'zeid3']}
    # 只认 ZEID，不存 uid；本地不再有任何硬编码名单。

    def _ZeidList(self, arr):
        # 云端名单 -> 规范化 ZEID 列表（小写、去重、保序、丢弃非法项）
        out = []
        seen = {}
        if not isinstance(arr, (list, tuple)):
            return out
        for item in arr:
            s = str(item or '').strip()
            if not s:
                continue
            uid = self._UidFromZeid(s)
            if uid is None:
                print '[zec] op_config bad zeid={}'.format(repr(s))
                continue
            zeid = self._ZeidFromUid(uid)
            if zeid and zeid not in seen:
                seen[zeid] = True
                out.append(zeid)
        return out

    def _ParseOpConfig(self, value):
        # 兼容两种云端写法：JSON 字符串，或直接是 dict
        # 返回 None 表示「这份值不可信」——调用方必须保留旧名单，不能当成空名单
        # 返回 {'superadmin': [...], 'admin': [...]}（含两个空 list）表示「云端明确说没有」
        cfg = {'superadmin': [], 'admin': []}
        if isinstance(value, basestring):
            try:
                value = json.loads(value)
            except Exception as e:
                print '[zec] op_config json error err={}'.format(e)
                return None
        if not isinstance(value, dict):
            return None
        cfg['superadmin'] = self._ZeidList(value.get('superadmin'))
        cfg['admin'] = self._ZeidList(value.get('admin'))
        return cfg

    def _LoadOpConfig(self):
        # 轮询名单：一次读两个键，拿不到就保留上一份本地名单，绝不清空
        #   OP_WRITE_KEY（zecOpConfig）—— 地图自己写的，有就以它为准
        #   OP_CONFIG_KEY（op_config）  —— 平台预置的种子，只在可写键没有时兜底
        if not self._IsLobbyEnv():
            # 非联机大厅：管理员改由 config.ADMIN_NAMES 判定，不再轮询云端
            return
        def callback(data, used=None):
            if not self._StorageOk(data):
                print '[zec] op_config no resp resp={}'.format(self._StorageBrief(data))
                return
            gotWrite = None
            gotSeed = None
            for item in (data.get('entity') or {}).get('data', []):
                key = item.get('key')
                if key == DB.OP_WRITE_KEY:
                    gotWrite = item.get('value')
                elif key == DB.OP_CONFIG_KEY:
                    gotSeed = item.get('value')
            if gotWrite is None and gotSeed is None:
                print '[zec] op_config key absent，保留本地名单 super={} admin={}'.format(
                    len(self._opConfig.get('superadmin') or []),
                    len(self._opConfig.get('admin') or []))
                return
            cfg = None
            source = ''
            if gotWrite is not None:
                cfg = self._ParseOpConfig(gotWrite)
                source = DB.OP_WRITE_KEY
                if cfg is None:
                    print '[zec] op_config write-key unparsable，尝试平台种子'
            if cfg is None and gotSeed is not None:
                cfg = self._ParseOpConfig(gotSeed)
                source = DB.OP_CONFIG_KEY
            if cfg is None:
                # 两个键都在但都解析不了（脏数据 / 非 dict / 坏 JSON）：同样不清空
                print '[zec] op_config unparsable，保留本地名单 super={} admin={}'.format(
                    len(self._opConfig.get('superadmin') or []),
                    len(self._opConfig.get('admin') or []))
                return
            oldSuper = list(self._opConfig.get('superadmin') or [])
            oldAdmin = list(self._opConfig.get('admin') or [])
            self._opConfig = cfg
            self._opConfigLoaded = True
            changed = (oldSuper != cfg['superadmin']) or (oldAdmin != cfg['admin'])
            print '[zec] op_config loaded super={} admin={} changed={} from={}'.format(
                len(cfg['superadmin']), len(cfg['admin']), changed, source)
            if changed:
                # 名单变了：在线玩家的权限跟着刷新，不用等他们重新进房
                # 被移出名单的人立刻降权 + 清前缀；新进名单的人立刻提权
                # 传入旧名单，用来判断「这个人在本次变更里身份有没有变」，变了就在本房间公告
                self._RefreshOnlineAdminPerm({'superadmin': oldSuper, 'admin': oldAdmin})

        self._StorageReadMulti(self._UidVariants(0),
                               [DB.OP_WRITE_KEY, DB.OP_CONFIG_KEY],
                               callback, tag='op_config-load')

    def _SaveOpConfig(self, cfg, done=None, _retry=0):
        # 回写 op_config（uid=0 公共存储），成功后同步内存名单
        payload = {'superadmin': list(cfg.get('superadmin') or []),
                   'admin': list(cfg.get('admin') or [])}

        # value 必须是字符串：同一个 uid=0 槽位，forbid 清单写 json.dumps(...) 字符串
        # 能拿到 `forbid list set ok`，而 op_config 早期直接把 dict 塞进去，回调恒为 None
        # （日志 `[zec] op_config save failed resp=None`）。网关不接受 dict 值。
        try:
            text = json.dumps(payload)
        except Exception as e:
            print '[zec] op_config dump error err={}'.format(e)
            if done is not None:
                done(False)
            return

        def getter():
            return [{'key': DB.OP_WRITE_KEY, 'value': text}]

        # 回调可能永远不来（网关丢包）：到点按失败收尾并重试，避免指令永久无响应
        state = {'done': False}

        def settle(ok):
            if state['done']:
                return False
            state['done'] = True
            if done is not None:
                done(ok)
            return True

        def callback(data):
            ok = self._StorageWriteOk(data)
            if ok:
                parsed = self._ParseOpConfig(text)
                if parsed is not None:
                    self._opConfig = parsed
                    self._opConfigLoaded = True
                print '[zec] op_config saved super={} admin={}'.format(
                    len(self._opConfig['superadmin']), len(self._opConfig['admin']))
                settle(True)
                return

            print '[zec] op_config save failed resp={} retry={}'.format(
                self._StorageBrief(data), _retry)
            if _retry < DB.OP_CONFIG_SAVE_RETRY:
                # 网关偶发不收：隔一会儿重来，别让一次抖动就判定管理员操作失败。
                # 先把自己标成已收尾（但不回调 done），否则本轮的写超时定时器
                # 稍后醒来会再排一条重试链，重试次数翻倍、done 也可能被叫两次。
                state['done'] = True
                delay = 1.0 + 0.5 * _retry
                try:
                    CF.CreateGame(levelId).AddTimer(
                        delay, lambda: self._SaveOpConfig(cfg, done, _retry + 1))
                    return
                except Exception as e:
                    print '[zec] op_config retry timer error err={}'.format(e)
            settle(False)

        def on_multi(data, used):
            # _StorageWriteMulti 只在成功时给有效 data；全形态失败时给 (None, None)
            if data is None:
                print '[zec] op_config save unavailable（uid=0 各形态均失败）'
                callback(None)
                return
            callback(data)

        # 写入同样跑一遍 uid 形态自适应（int 0 / str '0'），和封禁通道保持一致
        self._StorageWriteMulti(self._UidVariants(0), getter, on_multi, tag='op_config')

        # 写入超时兜底：回调一直不来也要给出明确失败，并在预算内重试
        def on_timeout():
            if state['done']:
                return
            print '[zec] op_config save timeout retry={}'.format(_retry)
            callback(None)

        try:
            CF.CreateGame(levelId).AddTimer(DB.FORBID_WRITE_TIMEOUT, on_timeout)
        except Exception as e:
            print '[zec] op_config save timeout timer error err={}'.format(e)

    def _MutateOpConfig(self, zeid, adding, done=None):
        # 读-改-写：先拉最新云端名单，再改，避免覆盖别处的改动
        zeid = str(zeid or '').strip().lower()
        if not zeid:
            if done is not None:
                done(False, 'invalid')
            return

        def apply(base):
            cfg = {'superadmin': list(base.get('superadmin') or []),
                   'admin': list(base.get('admin') or [])}
            admins = [z for z in cfg['admin'] if z != zeid]
            if adding:
                admins.append(zeid)
            cfg['admin'] = admins
            return cfg

        def finish(ok, reason=''):
            if done is not None:
                done(ok, reason)

        # 收尾只许走一次：读回调、读超时兜底、写回调都可能先到
        state = {'wrote': False}

        def abort(reason):
            # 读不到云端名单就绝不能写：本地名单通常是空的，
            # 拿它当基底回写会直接把云端 superadmin 覆盖成空，超管把自己关在门外。
            if state['wrote']:
                return
            state['wrote'] = True
            print '[zec] op_config mutate abort zeid={} adding={} reason={}'.format(
                zeid, adding, reason)
            finish(False, reason)

        def start_write(base, how):
            if state['wrote']:
                return
            state['wrote'] = True
            print '[zec] op_config mutate write zeid={} adding={} base_super={} base_admin={} via={}'.format(
                zeid, adding, len(base.get('superadmin') or []),
                len(base.get('admin') or []), how)
            self._SaveOpConfig(apply(base), finish)

        def callback(data, used=None):
            if self._StorageOk(data):
                base = self._opConfig
                for item in (data.get('entity') or {}).get('data', []):
                    key = item.get('key')
                    if key == DB.OP_WRITE_KEY:
                        # 可写键优先：它才是 /zec admin 的权威结果
                        parsed = self._ParseOpConfig(item.get('value'))
                        if parsed is not None:
                            base = parsed
                        else:
                            print '[zec] op_config write-key read unparsable'
                        break
                if base is self._opConfig:
                    for item in (data.get('entity') or {}).get('data', []):
                        if item.get('key') == DB.OP_CONFIG_KEY:
                            parsed = self._ParseOpConfig(item.get('value'))
                            if parsed is not None:
                                base = parsed
                                print '[zec] op_config mutate base from 平台种子'
                            break
                start_write(base, 'cloud')
                return
            print '[zec] op_config read before write no resp resp={}'.format(
                self._StorageBrief(data))
            abort('read-fail')

        print '[zec] op_config mutate start zeid={} adding={}'.format(zeid, adding)
        # 读两个键：先看地图可写键，没有再用平台种子兜底。
        # 注意：_StorageReadMulti 不返回成功/失败，最终结论只由 callback 决定
        self._StorageReadMulti(self._UidVariants(0),
                               [DB.OP_WRITE_KEY, DB.OP_CONFIG_KEY],
                               callback, tag='op_config-read')
        # 读超时兜底：回调一直不来就明确失败，别让指令永远无响应
        try:
            CF.CreateGame(levelId).AddTimer(
                DB.FORBID_WRITE_TIMEOUT,
                lambda: abort('read-timeout'))
        except Exception as e:
            print '[zec] op_config read timeout timer error err={}'.format(e)

    # ---------- 非联机大厅：按玩家名的本地管理员名单 ----------
    def _NameKey(self, name):
        # 名字 -> 比较用的规范键：统一 utf-8 bytes、去空格、小写
        # py2 坑：GetName() 可能返回 unicode，直接 str() 遇到中文名会炸
        try:
            if isinstance(name, unicode):
                name = name.encode('utf-8')
            return str(name or '').strip().lower()
        except Exception:
            return ''

    def _AdminNameSet(self):
        # config.ADMIN_NAMES -> 规范化名字集合，首次用到时构建并缓存
        if self._adminNames is None:
            out = set()
            try:
                for item in (getattr(DB, 'ADMIN_NAMES', None) or []):
                    key = self._NameKey(item)
                    if key:
                        out.add(key)
            except Exception as e:
                print '[zec] admin names parse error err={}'.format(e)
            self._adminNames = out
            print '[zec] admin names loaded count={}'.format(len(out))
        return self._adminNames

    def _VerifyLobbyByUid(self):
        # 复核：CreateHttp 能拿到组件并不能证明是联机大厅 —— 非联机大厅也可能有这个组件，
        # 但那时房内**所有**玩家的 GetPlayerUid 都是 INVALID_UID。
        # 只在有玩家在线时下结论，拿不到 uid（异常）的一律不下结论，下次再试。
        try:
            players = serverApi.GetPlayerList() or []
        except Exception:
            return
        if not players:
            return
        try:
            httpComp = CF.CreateHttp(levelId)
        except Exception:
            httpComp = None
        if httpComp is None:
            self._lobbyEnv = False
            self._lobbyEnvVerified = True
            print '[zec] admin env downgrade to local（CreateHttp 不可用）'
            return
        known = 0
        real = 0
        for pid in players:
            try:
                u = httpComp.GetPlayerUid(pid)
            except Exception:
                continue
            known += 1
            if self._IsRealUid(u):
                real += 1
        if not known:
            return
        self._lobbyEnvVerified = True
        if real == 0:
            self._lobbyEnv = False
            print '[zec] admin env downgrade to local（在线 {} 人全部无云端 uid，判定非联机大厅）'.format(known)
        else:
            print '[zec] admin env confirm lobby（在线 {} 人云端 uid 可用）'.format(known)

    def _IsLobbyEnv(self):
        # 判定是否联机大厅房间，结果缓存（判权是热路径，不能每次建组件）
        #   ADMIN_ENV_MODE='local'/'lobby' 直接按配置走，方便本地测试
        #   'auto' 看 CreateHttp：大厅能拿到组件，单机/本地开房拿到 None
        #          （与 _StorageWrite / _StorageRead 里的判定一致）
        # 注意 auto 的这份判据并不充分：非联机大厅有时也能拿到 CreateHttp，
        # 但那时所有玩家的 uid 都是 INVALID_UID，所以进房后由 _VerifyLobbyByUid 复核降级。
        # 强制模式优先于缓存：改 config 后不必重启也能立刻生效
        mode = str(getattr(DB, 'ADMIN_ENV_MODE', 'auto') or 'auto').strip().lower()
        if mode == 'local':
            if self._lobbyEnv is not False:
                print '[zec] admin env forced local，本地名单生效 count={}'.format(
                    len(self._AdminNameSet()))
            self._lobbyEnv = False
            self._lobbyEnvVerified = True
            return False
        if mode == 'lobby':
            if self._lobbyEnv is not True:
                print '[zec] admin env forced lobby，本地名单不生效'
            self._lobbyEnv = True
            self._lobbyEnvVerified = True
            return True
        if self._lobbyEnvVerified:
            return self._lobbyEnv
        if self._lobbyEnv is not None:
            if self._lobbyEnv:
                self._VerifyLobbyByUid()
            return self._lobbyEnv
        env = False
        try:
            env = CF.CreateHttp(levelId) is not None
        except Exception as e:
            print '[zec] admin env detect error err={}'.format(e)
            env = False
        self._lobbyEnv = env
        print '[zec] admin env detect lobby={} local_names={}'.format(
            env, len(self._AdminNameSet()))
        if env:
            self._VerifyLobbyByUid()
        else:
            self._lobbyEnvVerified = True
        return self._lobbyEnv

    def _PlayerNameOf(self, playerId):
        # playerId -> 玩家名；拿不到返回 ''
        if playerId is None:
            return ''
        try:
            return CF.CreateName(playerId).GetName() or ''
        except Exception as e:
            print '[zec] admin get name error pid={} err={}'.format(playerId, e)
            return ''

    def _UidOf(self, playerId):
        # playerId -> uid；非联机大厅 CreateHttp 是 None，这里返回 0 而不是抛异常。
        # 所有事件入口都必须走这里，否则单机/本地开房一进房就是 AttributeError。
        if playerId is None:
            return 0
        try:
            httpComp = CF.CreateHttp(levelId)
            if httpComp is None:
                return 0
            return httpComp.GetPlayerUid(playerId) or 0
        except Exception as e:
            print '[zec] get uid error pid={} err={}'.format(playerId, e)
            return 0

    def _IsCloudSub(self, sub):
        # 该 /zec 子指令是否属于「只有联机大厅能用」的云端指令
        return str(sub or '').strip().lower() in self.CLOUD_SUBS

    def _BlockCloudSub(self, args, operatorId, sub):
        # 非联机大厅拦云端指令：日志 + 单播原因 + 失败回执，三样都要有
        why = self.CLOUD_SUB_TEXT.get(str(sub).strip().lower(), '云端功能')
        print '[zec] cloud cmd blocked sub={} why={}'.format(sub, why)
        try:
            CF.CreateMsg(operatorId).NotifyOneMessage(
                operatorId, '§c非联机大厅环境不支持 /zec {}：§e{}'.format(sub, why))
        except Exception as e:
            print '[zec] cloud cmd blocked notify error err={}'.format(e)
        args['return_msg_key'] = 'You Not can use this Command'
        args['return_failed'] = True

    # ---------- 操作员（OP）判定 ----------
    # 「操作员」= 房主，或权限等级 >= 2 的玩家。和管理员是两套身份：
    # 管理员来自名单，操作员来自 OP 权限，非联机大厅里两者都可以是本地玩家。
    def _IsOpSub(self, sub):
        # 该子指令是否允许「非管理员的操作员」使用
        return str(sub or '').strip().lower() in self.OP_SUBS

    def _GetPermissionLevel(self, playerId):
        # 实时权限等级；接口不存在时退回本地记账，都没有返回 -1（未知）
        if playerId is None:
            return -1
        try:
            level = CF.CreatePlayer(playerId).GetPermissionLevel()
            if level is not None:
                return int(level)
        except Exception:
            pass
        return int(self._opLevels.get(playerId, -1))

    def _IsOperator(self, playerId):
        if playerId is None:
            return False
        if self._IsHostPlayer(playerId):
            return True
        level = self._GetPermissionLevel(playerId)
        if level >= 2:
            return True
        if level >= 0:
            # 明确知道自己不是 OP
            return False
        # 等级未知（引擎没这个接口、也没抓到权限事件）：
        # 非联机大厅里房间里只有他一个人时，他必然就是房主，按操作员处理。
        # 只在「房间只有 1 人」时生效，多人房间里不会误放权。
        if not self._IsLobbyEnv():
            try:
                players = serverApi.GetPlayerList() or []
            except Exception:
                players = []
            if len(players) == 1 and players[0] == playerId:
                print '[zec] op fallback solo player pid={}'.format(playerId)
                return True
        return False

    def _IsNameAdmin(self, playerId=None, uid=None):
        # 非联机大厅环境：按 config.ADMIN_NAMES 里的玩家名判定管理员
        # 大厅房间一律返回 False —— 那边只认云端 op_config 的 ZEID，两套名单不混用
        if self._IsLobbyEnv():
            return False
        names = self._AdminNameSet()
        if not names:
            return False
        if playerId is None and uid is not None:
            playerId = self._PlayerIdByUid(uid)
        name = self._PlayerNameOf(playerId)
        if not name:
            return False
        hit = self._NameKey(name) in names
        if hit:
            print '[zec] admin by name pid={} name={}'.format(
                playerId, _SafeText(name))
        return hit

    def _IsSuperByZeid(self, uid):
        zeid = self._ZeidFromUid(uid)
        if not zeid:
            return False
        return zeid in (self._opConfig.get('superadmin') or [])

    def _AdminPrefix(self, uid, playerId=None):
        if self._IsSuperByZeid(uid):
            return "§6[§b超级管理员§6]"
        # 本地名单打开超管开关时同样显示超管前缀
        if getattr(DB, 'ADMIN_NAMES_AS_SUPER', False) and self._IsNameAdmin(playerId, uid):
            return "§6[§b超级管理员§6]"
        return "§6[§b管理员§6]"

    def _IsSuperAdmin(self, uid, playerId=None):
        # 超级管理员 = op_config.superadmin 里的 ZEID
        # 非联机大厅：ADMIN_NAMES_AS_SUPER 打开时，本地名单成员也算超管
        if self._IsSuperByZeid(uid):
            return True
        if not getattr(DB, 'ADMIN_NAMES_AS_SUPER', False):
            return False
        return self._IsNameAdmin(playerId, uid)

    def _IsAdmin(self, uid, playerId=None):
        # 普通管理员 = superadmin ∪ admin（云端 ZEID）
        # 非联机大厅 = config.ADMIN_NAMES 里的玩家名
        # 注意：不再把服务器 OP 当作管理员
        if self._IsSuperByZeid(uid):
            return True
        zeid = self._ZeidFromUid(uid)
        if zeid and zeid in (self._opConfig.get('admin') or []):
            return True
        return self._IsNameAdmin(playerId, uid)

    def _ApplyAdminPerm(self, playerId, uid):
        # 进房/授权时统一套用：给权限等级 2 + 管理员前缀
        try:
            CF.CreatePlayer(playerId).SetPermissionLevel(2)
            self._opLevels[playerId] = 2
        except Exception as e:
            print '[zec] admin perm error pid={} err={}'.format(playerId, e)
        try:
            CF.CreateName(playerId).SetPlayerPrefixAndSuffixName(
                self._AdminPrefix(uid, playerId), '§c', '', '§c', '§c')
        except Exception as e:
            print '[zec] admin prefix error pid={} err={}'.format(playerId, e)

    def _IsHostPlayer(self, playerId):
        # 判断某个 playerId 是不是当前房主。
        # 房主的 OP 权限来自「房主身份」而不是管理员名单，两者必须分开处理：
        # 被剥夺管理员时只摘掉管理员特权（前缀/名单身份），房主该有的操作员权限保留。
        if playerId is None:
            return False
        hostId = self._GetHostPlayerId()
        return hostId is not None and hostId == playerId

    def _RevokeAdminPerm(self, uid):
        playerId = self._PlayerIdByUid(uid)
        if playerId is None:
            return False
        # 房主被剥夺管理员时保留操作员权限：房主的 OP 来自房主身份而非管理员名单，
        # 一起降到 0 会让他没法管理自己开的房间（踢人/改设置），这不是「剥夺管理员」的本意。
        # 管理员特权（前缀）仍然摘掉，所以这里只补 OP、不回挂前缀。
        if self._EnsureHostPerm(playerId):
            return True
        try:
            CF.CreatePlayer(playerId).SetPermissionLevel(0)
            self._opLevels[playerId] = 0
        except Exception as e:
            print '[zec] admin revoke perm error pid={} err={}'.format(playerId, e)
        try:
            CF.CreateName(playerId).SetPlayerPrefixAndSuffixName('', '§f', '', '§f', '§f')
        except Exception as e:
            print '[zec] admin revoke prefix error pid={} err={}'.format(playerId, e)
        return True

    def _EnsureHostPerm(self, playerId):
        # 房主的操作员权限来自房主身份，与管理员名单无关。
        # 被剥夺管理员后这里只清掉管理员前缀，权限等级保持房主应有的 OP，
        # 否则房主会失去管理房间（踢人、改设置）的能力。
        if not self._IsHostPlayer(playerId):
            return False
        try:
            CF.CreatePlayer(playerId).SetPermissionLevel(2)
            self._opLevels[playerId] = 2
        except Exception as e:
            print '[zec] host perm error pid={} err={}'.format(playerId, e)
        try:
            CF.CreateName(playerId).SetPlayerPrefixAndSuffixName('', '§f', '', '§f', '§f')
        except Exception:
            pass
        print '[zec] host keep op pid={}'.format(playerId)
        return True

    def _AdminAnnounceKey(self, zeid, label):
        # 去重键必须带上「变的到底是什么」：
        # 之前只用 zeid 当键，于是 60 秒内「先授予再剥夺」时，
        # 剥夺被当成「同一件事的重复公告」直接吞掉，两个房间都看不到提示。
        return '{}|{}'.format(zeid, label)

    def _AnnounceAdminChange(self, playerId, uid, wasSuper, wasAdmin, isSuper, isAdmin, forceLabel=None):
        # 在本房间公告一次管理员身份变更，同一件事只公告一次
        zeid = self._ZeidFromUid(uid)
        if not zeid:
            return False
        # 先判定「这次到底发生了哪种迁移」，没有任何迁移就直接返回。
        # forceLabel：指令本身知道自己干了什么，本地名单没来得及同步时
        # （比如刚 add 完立刻 remove，本地 _opConfig 还是旧的）靠快照推断会得出
        # 「什么都没变」，于是发起房间也不公告。这种情况由调用方直接指定标签。
        label = forceLabel or ''
        if not label:
            if isSuper and not wasSuper:
                label = 'super-add'
            elif isAdmin and not wasAdmin:
                label = 'admin-add'
            elif wasSuper and not isSuper:
                label = 'super-remove'
            elif wasAdmin and not isAdmin:
                label = 'admin-remove'
        if not label:
            return False
        key = self._AdminAnnounceKey(zeid, label)
        now = int(time.time())
        last = self._adminAnnounced.get(key)
        if last and now - last < DB.ADMIN_ANNOUNCE_GAP:
            return False
        self._adminAnnounced[key] = now
        try:
            playerName = _SafeText(CF.CreateName(playerId).GetName())
        except Exception:
            playerName = 'ZEID:' + zeid
        if label == 'super-add':
            CMD('/say §e{}§f(ZEID:{}) 已被设为 §b超级管理员'.format(playerName, zeid))
        elif label == 'admin-add':
            CMD('/say §e{}§f(ZEID:{}) 已被授予 §b管理员§f 权限'.format(playerName, zeid))
        elif label == 'super-remove':
            CMD('/say §e{}§f(ZEID:{}) 已被移出 §c超级管理员'.format(playerName, zeid))
        else:
            CMD('/say §e{}§f(ZEID:{}) 的管理员权限已被 §c剥夺'.format(playerName, zeid))
        print '[zec] admin announce pid={} zeid={} label={} was_super={} is_super={} was_admin={} is_admin={}'.format(
            playerId, zeid, label, wasSuper, isSuper, wasAdmin, isAdmin)
        return True

    def _ForbidAnnounceKey(self, zeid, until):
        # 同理：封禁公告的去重键要带解封时间，
        # 这样「同一个人换了时长再封一次」依然能在本房间看到提示。
        try:
            until = int(until or 0)
        except Exception:
            until = 0
        return '{}|{}'.format(zeid, until)

    def _AnnounceForbid(self, playerId, uid, until):
        # 在本房间公告一次「某人被封禁」，同一件事只公告一次。
        # 执行者所在房间在封禁成功时已经 /say 过（并把同样的键记进 _forbidAnnounced），
        # 所以这里只会在「被封者人在别的房间」时补一次公告 —— 正好实现
        # 「执行者房间 + 被封者所在房间各显示一次」，不需要跨房间通道。
        zeid = self._ZeidFromUid(uid)
        if not zeid:
            return False
        key = self._ForbidAnnounceKey(zeid, until)
        now = int(time.time())
        last = self._forbidAnnounced.get(key)
        if last and now - last < DB.FORBID_ANNOUNCE_GAP:
            return False
        self._forbidAnnounced[key] = now
        try:
            playerName = _SafeText(CF.CreateName(playerId).GetName())
        except Exception:
            playerName = 'ZEID:' + zeid
        left = self._FormatLeft(until - now) if until > now else '0秒'
        CMD('/say §e{}§c(ZEID:{})被管理员全服封禁 剩余:{}'.format(playerName, zeid, left))
        print '[zec] forbid announce pid={} zeid={} until={}'.format(playerId, zeid, until)
        return True

    def _RefreshOnlineAdminPerm(self, prev=None):
        # 云端名单变化后调用：逐个在线玩家对一遍当前名单，该给的给、该收的收
        # prev 是变化前的名单：拿它和当前名单比对，只有「本次变更里身份真的变了」的人
        # 才在本房间公告。这样超管在 A 房间改名单，被改的玩家在 B 房间时，
        # B 房间自己轮询到名单变化也会给他公告 —— 等价于「跨存档显示」，
        # 而且不需要额外的跨房间通道（SDK 也没有这个接口）。
        prevSuper = list((prev or {}).get('superadmin') or [])
        prevAdmin = list((prev or {}).get('admin') or [])
        curSuper = list(self._opConfig.get('superadmin') or [])
        curAdmin = list(self._opConfig.get('admin') or [])
        try:
            players = serverApi.GetPlayerList() or []
        except Exception as e:
            print '[zec] admin refresh get players error err={}'.format(e)
            return
        for playerId in players:
            try:
                uid = CF.CreateHttp(levelId).GetPlayerUid(playerId)
            except Exception:
                uid = None
            # 非联机大厅拿不到真实 uid，但本地名单（ADMIN_NAMES）仍然要生效，
            # 所以这里只挡「uid 完全取不到」，不挡 INVALID_UID。
            if uid is None:
                continue
            if self._IsAdmin(uid, playerId):
                self._ApplyAdminPerm(playerId, uid)
            elif self._IsHostPlayer(playerId):
                # 云端名单里没有这个人，但他是房主：操作员权限保留，只摘管理员前缀。
                # 房主的 OP 来自房主身份，不是管理员名单，一起降掉会让房主失去管理房间的能力。
                self._EnsureHostPerm(playerId)
            elif self._IsOperator(playerId):
                # 不在名单里、也不是房主，但确实被授过 OP：保留操作员权限，只清管理员前缀。
                # 否则每次刷新都会把手动给的操作员打回普通玩家，本地 tag 指令就用不了了。
                try:
                    CF.CreatePlayer(playerId).SetPermissionLevel(2)
                    self._opLevels[playerId] = 2
                except Exception as e:
                    print '[zec] admin refresh keep op error pid={} err={}'.format(playerId, e)
                try:
                    CF.CreateName(playerId).SetPlayerPrefixAndSuffixName('', '§f', '', '§f', '§f')
                except Exception:
                    pass
            else:
                # 既不在名单里也不是房主：降回普通权限并清前缀
                try:
                    CF.CreatePlayer(playerId).SetPermissionLevel(0)
                except Exception as e:
                    print '[zec] admin refresh perm error pid={} err={}'.format(playerId, e)
                try:
                    CF.CreateName(playerId).SetPlayerPrefixAndSuffixName('', '§f', '', '§f', '§f')
                except Exception:
                    pass
            # 只对「本次变更涉及的人」公告，避免每次轮询都刷一遍
            if prev is None:
                continue
            zeid = self._ZeidFromUid(uid)
            if not zeid:
                continue
            wasSuper = zeid in prevSuper
            wasAdmin = wasSuper or (zeid in prevAdmin)
            isSuper = zeid in curSuper
            isAdmin = isSuper or (zeid in curAdmin)
            self._AnnounceAdminChange(playerId, uid, wasSuper, wasAdmin, isSuper, isAdmin)
        print '[zec] admin refresh done players={}'.format(len(players))

    def _RecheckAllOnline(self):
        # 遍历本房间所有在线玩家做一次封禁复核（只拦不欢迎）
        try:
            players = serverApi.GetPlayerList() or []
        except Exception as e:
            print '[zec] recheck get players error err={}'.format(e)
            return
        now = int(time.time())
        for playerId in players:
            try:
                uid = CF.CreateHttp(levelId).GetPlayerUid(playerId)
            except Exception:
                uid = None
            if not self._IsRealUid(uid):
                continue
            # 管理员（含超级管理员）不受封禁影响，复核直接跳过
            if self._IsAdmin(uid, playerId):
                continue
            self._RecheckForbid(playerId, uid, now)
        print '[zec] recheck done players={}'.format(len(players))

    def _RecheckForbid(self, playerId, uid, now):
        # 广播触发的复核：与进房校验同一套判据（云端优先），只是放行时不发加入提示
        self._CheckForbidOnJoin(playerId, uid, now, notify=False)

    def _ClearLocalForbid(self, playerId, uid):
        # 云端明确「未封禁」时的本地清理：
        #   ExtraData、进程内缓存、房间清单条目一起抹掉，避免解禁后又被本地旧记录挡住
        if playerId is not None:
            self._WriteLocalForbid(playerId, 0)
        if uid is not None:
            self._forbidCache.pop(uid, None)
            self._forbidPending.pop(uid, None)
            zeid = self._ZeidFromUid(uid)
            if zeid:
                self._forbidList.pop(zeid, None)

    def _ReadForbidListUntil(self, uid, callback):
        # 读房间级封禁清单（uid=0 公共存储），回调 callback(ok, until)
        # ok=False 表示这次读取拿不到权威数据（404/超时），调用方自己决定要不要信本地
        zeid = self._ZeidFromUid(uid)

        def cb(data):
            if not self._StorageOk(data):
                print '[zec] forbid list no resp uid={} resp={}'.format(uid, self._StorageBrief(data))
                callback(False, 0)
                return
            text = None
            for item in (data.get('entity') or {}).get('data', []):
                if item.get('key') == DB.FORBID_LIST_KEY:
                    text = item.get('value')
                    break
            if text is None:
                # 清单键根本不存在：多半是之前写入失败过，这不是「云端权威数据」，
                # 只能当成本房间的一份补充线索：
                #   本地镜像里有该 ZEID -> 用它拦人
                #   镜像里也没有        -> 交给调用方去信 ExtraData / 缓存
                until = 0
                if zeid:
                    try:
                        until = int(self._forbidList.get(str(zeid), 0) or 0)
                    except Exception:
                        until = 0
                print '[zec] forbid list key absent uid={}，本地镜像 until={} count={}'.format(
                    uid, until, len(self._forbidList))
                callback(bool(until), until)
                return
            table = {}
            if text:
                try:
                    table = json.loads(text) or {}
                except Exception:
                    table = {}
            # 清单键存在就以它为准，顺带把本地镜像同步成最新
            self._forbidList = {}
            for k, v in table.items():
                try:
                    u = int(v or 0)
                except Exception:
                    u = 0
                if u > 0:
                    self._forbidList[str(k)] = u
            until = 0
            if zeid:
                try:
                    until = int(self._forbidList.get(str(zeid), 0) or 0)
                except Exception:
                    until = 0
            callback(True, until)

        return self._StorageRead(0, [DB.FORBID_LIST_KEY], cb)

    def _CheckForbidOnJoin(self, playerId, uid, now, notify=True):
        # forbid 进房校验。
        # 判定顺序（云端优先，见需求：进房向云端取封禁状态）：
        #   1) 房间级封禁清单（uid=0 公共存储，DB.FORBID_LIST_KEY，本环境唯一可用的云端通道）
        #        -> 清单键存在：它就是权威数据
        #             命中且未过期 -> 拦截
        #             没有该 ZEID / 已过期 -> 清掉本地残留，放行
        #        -> 清单键不存在（从没写成功过）：不当权威，继续往下
        #   2) 云端单玩家键（DB.FORBID_KEY，部分环境未开通，恒无响应）
        #        -> key 存在且值为 0 -> 明确未封禁，放行
        #        -> key 不存在 / 无响应 -> 不是「没封」，继续往下
        #   3) 两条云端通道都拿不到结论：才信任本地（ExtraData 与进程缓存同级取 max，再加待确认表）
        # 关键点：ExtraData 只作为离线兜底缓存，绝不先于云端否决。
        # 玩家离线时被执行 unforbid 拿不到 playerId、写不了他的 ExtraData，
        # 若先看 ExtraData 就会把已解禁的玩家继续踢出去（20:40:15 那次就是这样被踢的）。
        # 非联机大厅：整房 uid 都是 INVALID_UID，云端封禁通道整体不可用
        # （单玩家键必然报 `uid should be int!!`、房间清单也拿不到权威数据）。
        # ban（ExtraData）在上面已经判过，这里只需要补一条加入提示。
        if not self._IsRealUid(uid):
            print '[zec] forbid skip: no cloud uid pid={} uid={}'.format(playerId, uid)
            if notify:
                self._NotifyJoin(playerId)
            return

        state = {'done': False}

        def deny(until):
            if state['done']:
                return
            state['done'] = True
            # 记一份本地兜底，下次云端抽风时也能拦住
            self._WriteLocalForbid(playerId, until)
            # notify=False 表示这是「别的房间封了人、本房间复核后拦人」，
            # 本房间观众还不知道发生了什么，补一条公告（封禁指令所在房间已经 /say 过，
            # 那条消息会把 zeid 记进 _forbidAnnounced，这里不会重复）
            if not notify:
                self._AnnounceForbid(playerId, uid, until)
            self._KickPlayerSafe(playerId, '§c你已被管理员全服封禁 时长剩余:{} ZEID：{}'.format(
                self._FormatLeft(until - now), self._ZeidFromUid(uid)))

        def allow():
            if state['done']:
                return
            state['done'] = True
            self._ClearLocalForbid(playerId, uid)
            if notify:
                self._NotifyJoin(playerId)

        def trust_local(reason):
            # 云端单玩家键 + 房间清单都拿不到：才用本地记录
            # ExtraData 与进程内缓存同级，取两者中较晚的解封时间作为本地结论
            localUntil = self._GetForbidUntilLocal(playerId)
            cached = self._forbidCache.get(uid)
            cacheUntil = 0
            if cached:
                try:
                    cacheUntil = int(cached.get('until', 0) or 0)
                except Exception:
                    cacheUntil = 0
            # 还没被云端确认的封禁也要算进去：
            # 封一个离线玩家时写不了他的 ExtraData，云端又上传失败，
            # 这时 _forbidPending 是唯一记录，丢了这条就等于没封
            pendingUntil = 0
            try:
                pendingUntil = int(self._forbidPending.get(uid, 0) or 0)
            except Exception:
                pendingUntil = 0
            until = max(localUntil, cacheUntil, pendingUntil)
            if until > now:
                print '[zec] forbid trust local(deny) uid={} extra={} cache={} pending={} reason={}'.format(
                    uid, localUntil, cacheUntil, pendingUntil, reason)
                deny(until)
                return
            print '[zec] forbid trust local(allow) uid={} extra={} cache={} pending={} reason={}'.format(
                uid, localUntil, cacheUntil, pendingUntil, reason)
            allow()

        def judge(until, source):
            if until > now:
                print '[zec] forbid hit({}) uid={} until={}'.format(source, uid, until)
                # 命中来源已经是房间清单时不必再回写清单，省一次云端写入
                if source != 'room-list':
                    self._ForbidListSet(uid, until)
                self._forbidCache[uid] = {'until': until, 'ms': now * 1000}
                deny(until)
                return
            if until:
                print '[zec] forbid expired on {} uid={} until={}'.format(source, uid, until)
            else:
                print '[zec] forbid clear on {} uid={}'.format(source, uid)
            # 云端明确放行：本地镜像里若还挂着这个 ZEID，说明是残留，顺手把云端清单也摘掉
            zeid = self._ZeidFromUid(uid)
            if zeid and zeid in self._forbidList:
                print '[zec] forbid stale list entry drop uid={} zeid={}'.format(uid, zeid)
                self._ForbidListSet(uid, 0)
            allow()

        # ---------- 1) 房间级封禁清单（权威通道，uid=0 公共存储，本环境读写均正常） ----------
        def stepList():
            if not self._ReadForbidListUntil(uid, onList):
                stepPlayerKey()

        def onList(ok, until):
            if not ok:
                # 清单都读不到，才退到单玩家键 / 本地
                stepPlayerKey()
                return
            judge(until, 'room-list')

        # ---------- 2) 云端单玩家键（补充通道，uid 形态自适应） ----------
        def stepPlayerKey():
            def cb(data, used):
                onPlayerKey(data)
            self._StorageReadMulti(self._UidVariants(uid), [DB.FORBID_KEY], cb, tag='forbid-query')

        def onPlayerKey(data):
            if not self._StorageOk(data):
                # 单玩家维度在本环境恒无响应：这不是「云端说没封」，交给本地
                print '[zec] forbid query no resp uid={} resp={}'.format(uid, self._StorageBrief(data))
                trust_local('player-key-no-resp')
                return
            until = 0
            found = False
            for item in (data.get('entity') or {}).get('data', []):
                if item.get('key') == DB.FORBID_KEY:
                    found = True
                    try:
                        until = int(item.get('value') or 0)
                    except Exception:
                        until = 0
                    break
            if not found:
                # 读到有效响应但里面没有这个 key。
                # 这可能是「从来没写成功过」（上传失败），绝不能当成「云端说已解封」，
                # 否则刚封的人一重进就被放行、本地记录还会被一起清掉。
                # 只有「key 存在且值为 0」才是云端明确表示未封禁。
                print '[zec] forbid key absent uid={}，不视为已解封'.format(uid)
                trust_local('player-key-absent')
                return
            judge(until, 'player-key')

        # 权威通道是房间清单，先查它；接口调不起来才降级
        stepList()
        # 整体超时兜底：4 秒内还没结论就按本地记录决策，避免玩家进了房看不到提示
        CF.CreateGame(levelId).AddTimer(4.0, lambda: trust_local('timeout') if not state['done'] else None)

    def _GetBanUntil(self, playerId):
        # 读 ban 封禁数据，返回 (解封时间戳, 封禁所在房间)；未封禁返回 (0, '')
        try:
            extraComp = CF.CreateExtraData(playerId)
            state = extraComp.GetExtraData(DB.BAN_STATE_KEY)
            untilStr = extraComp.GetExtraData(DB.BAN_UNTIL_KEY)
            room = extraComp.GetExtraData(DB.BAN_ROOM_KEY)
        except Exception:
            return 0, ''
        if not state or not untilStr:
            return 0, ''
        try:
            until = int(untilStr)
        except Exception:
            return 0, ''
        return until, str(room or '')

    def _DoAdminCommand(self, args, uid, operatorId):
        # /zec admin add|remove <ZEID> 的实际逻辑；从事件处理里拆出来，
        # 便于统一 try/except 包裹并留下可定位的日志
        if not self._IsSuperAdmin(uid, operatorId):
            # 明确告诉执行者为什么被拒，而不是静默失败
            why = '你的身份不在超级管理员名单里'
            if not self._ZeidFromUid(uid):
                why = '取不到你的 uid，无法判定身份'
            elif not self._IsLobbyEnv():
                # 非联机大厅没有云端名单，指令写不进去，提前说清楚该改哪里
                why = '非联机大厅环境没有云端名单，请改 config.py 的 ADMIN_NAMES'
            elif not self._opConfigLoaded:
                why = '云端 op_config 还未拉到（名单为空），请稍后重试'
            print '[zec] admin denied uid={} zeid={} loaded={} why={}'.format(
                uid, self._ZeidFromUid(uid), self._opConfigLoaded, why)
            try:
                CF.CreateMsg(operatorId).NotifyOneMessage(
                    operatorId, '§c无权使用 admin：§e{}'.format(why))
            except Exception, e:
                print '[zec] admin denied notify error err={}'.format(e)
            args['return_msg_key'] = 'You Not can use this Command'
            args['return_failed'] = True
            return

        action = 'add'
        targetZeid = ''
        try:
            action = str(args['args'][1].get('value') or 'add').strip().lower()
        except Exception, e:
            print '[zec] admin read action error err={}，按 add 处理'.format(e)
            action = 'add'
        try:
            targetZeid = str(args['args'][2].get('value') or '').strip().lower()
        except Exception, e:
            print '[zec] admin read zeid error err={}'.format(e)
            targetZeid = ''

        targetUid = self._UidFromZeid(targetZeid)
        if not targetZeid or targetUid is None:
            print '[zec] admin bad zeid={}'.format(repr(targetZeid))
            CF.CreateMsg(operatorId).NotifyOneMessage(
                operatorId, '§c无效的 ZEID：§e{}'.format(targetZeid or '(空)'))
            args['return_msg_key'] = 'You Not can use this Command'
            args['return_failed'] = True
            return

        targetZeid = self._ZeidFromUid(targetUid)
        # 超级管理员名单只能通过云端手改，指令不能增删 superadmin
        if targetZeid in (self._opConfig.get('superadmin') or []):
            print '[zec] admin target is superadmin zeid={}'.format(targetZeid)
            CF.CreateMsg(operatorId).NotifyOneMessage(
                operatorId, '§cZEID:{} 是超级管理员，需在云端 op_config 手动修改'.format(targetZeid))
            args['return_msg_key'] = 'You Not can use this Command'
            args['return_failed'] = True
            return

        adding = (action != 'remove')

        # 变更前的名单快照：onDone 里用它算「这次到底变了什么」，避免名字/身份判断错
        prevSuper = list(self._opConfig.get('superadmin') or [])
        prevAdmin = list(self._opConfig.get('admin') or [])
        wasSuper = targetZeid in prevSuper
        wasAdmin = wasSuper or (targetZeid in prevAdmin)
        # 指令只改 admin 列表：add 之后必在 admin 里，remove 之后必不在（超管身份不经指令变更）
        isSuper = wasSuper
        isAdmin = wasSuper or adding
        # 指令自己最清楚发生了什么，别依赖本地名单是否已同步：
        # 刚 add 完立刻 remove、或本地名单还没轮询到最新状态时，
        # 用快照对比会得出「什么都没变」，导致发起房间也不公告。
        announceLabel = 'admin-add' if adding else 'admin-remove'
        if wasSuper:
            # 超管身份不经指令变更，本来就不该有迁移；这里清空避免误报
            announceLabel = ''

        def onDone(ok, reason=''):
            if ok:
                CF.CreateMsg(operatorId).NotifyOneMessage(
                    operatorId, '§a已{}管理员：§bZEID:{}'.format(
                        '授予' if adding else '剥夺', targetZeid))
                # 执行者所在房间当场公告；同一件事的公告时间会记进 _adminAnnounced，
                # 之后本房间轮询到名单变化时不会再重复刷一遍
                self._AnnounceAdminChange(
                    self._PlayerIdByUid(targetUid), targetUid,
                    wasSuper, wasAdmin, isSuper, isAdmin, forceLabel=announceLabel)
                if adding:
                    # 在线就立刻提权并挂前缀，不用等下次进房
                    pid = self._PlayerIdByUid(targetUid)
                    if pid is not None:
                        self._ApplyAdminPerm(pid, targetUid)
                else:
                    self._RevokeAdminPerm(targetUid)
                print '[zec] admin {} ok zeid={} adder={} label={}'.format(
                    action, targetZeid, self._ZeidFromUid(uid), announceLabel)
            else:
                CF.CreateMsg(operatorId).NotifyOneMessage(
                    operatorId, '§c操作失败（云端未确认）：§bZEID:{} reason={}'.format(
                        targetZeid, reason or 'unknown'))
                print '[zec] admin {} failed zeid={} reason={}'.format(
                    action, targetZeid, reason)

        self._MutateOpConfig(targetZeid, adding, onDone)
        args['return_msg_key'] = 'Zombies Escape Command:admin executes successfully'

    def _DoLabaCommand(self, args):
        # /ze_laba <消息>：仅管理员；向所有在线房间广播
        # 1) 本房间立即播放 title/subtitle/聊天栏
        # 2) 写 uid=0 公共存储 DB.LABA_KEY 信箱，其他房间轮询到新序号后同样播放
        operatorId = args['origin']['entityId']
        uid = self._UidOf(operatorId)
        if not self._IsAdmin(uid, operatorId):
            print '[zec] laba denied uid={}'.format(uid)
            args['return_msg_key'] = 'You Not can use this Command'
            args['return_failed'] = True
            try:
                CF.CreateMsg(operatorId).NotifyOneMessage(operatorId, '§c只有管理员才能使用全服广播')
            except Exception as e:
                print '[zec] laba deny notify error err={}'.format(e)
            return
        try:
            # args[0] 是 Command enum（ze_laba），args[1] 才是消息本体
            message = str(args['args'][1].get('value') or '').strip()
        except Exception:
            message = ''
        if not message:
            args['return_msg_key'] = 'Zombies Escape Command:ze_laba executes successfully'
            return
        playerName = ''
        try:
            playerName = _SafeText(CF.CreateName(operatorId).GetName())
        except Exception:
            playerName = ''
        # 自动拼接：玩家游戏名（zeId:xxxxxxx）: 消息
        text = '§e{}（ZEID:{}）§a发送全服消息§f: {}'.format(
            playerName, self._ZeidFromUid(uid), _SafeText(message))
        print '[zec] laba from uid={} zeid={} text={}'.format(uid, self._ZeidFromUid(uid), message)
        self._LabaShow(text)
        # 云端信箱只有联机大厅才有：非联机大厅在本房间播完就结束，
        # 不再往 uid=0 公共存储写，免得每次广播都刷一条写失败日志
        if self._IsLobbyEnv():
            self._PublishLaba(text)
        else:
            print '[zec] laba local only（非联机大厅，跳过云端信箱）'
        args['return_msg_key'] = 'Zombies Escape Command:ze_laba executes successfully'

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

    @Listen('ProjectileDoHitEffectEvent')
    def ProjectileDoHitEffectEvent(self, args):
        if CMD('/scoreboard players test @s player 1 1', args['srcId']) == CMD('/scoreboard players test @s player 1 1', args['targetId']):
            if args['hitTargetType'] == 'ENTITY':
                args['cancel'] = True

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

    def opgive(self, args):
        print args
        playerId = args['playerId']
        CF.CreatePlayer(playerId).SetPermissionLevel(2)
        self._opLevels[playerId] = 2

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