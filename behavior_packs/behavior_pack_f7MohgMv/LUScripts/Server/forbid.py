# -*- coding: utf-8 -*-
# 由 ZE_LU_Server 拆出的 mixin：封禁/解禁（ban / forbid）业务逻辑
import time
import json
import server.extraServerApi as serverApi
from LUScripts.Public import config as DB
from LUScripts.Server.context import CF, levelId, CMD, INVALID_UID, _SafeText, banblock


class ForbidMixin(object):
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
