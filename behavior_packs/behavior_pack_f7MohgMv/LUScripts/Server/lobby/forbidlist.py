# -*- coding: utf-8 -*-
# 由 ZE_LU_Server 拆出的 mixin：联机大厅封禁名单广播与同步
import time
import json
import server.extraServerApi as serverApi
from LUScripts.Public import config as DB
from LUScripts.Server.context import CF, levelId, CMD, INVALID_UID, _SafeText, banblock


class ForbidListMixin(object):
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
