# -*- coding: utf-8 -*-
# 由 ZE_LU_Server 拆出的 mixin：玩家定位、房主移交与踢出
import time
import json
import server.extraServerApi as serverApi
from LUScripts.Public import config as DB
from LUScripts.Server.context import CF, levelId, CMD, INVALID_UID, _SafeText, banblock


class PlayerMixin(object):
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
