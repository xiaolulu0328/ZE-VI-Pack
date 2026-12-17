# -*- coding: utf-8 -*-
# 由 ZE_LU_Server 拆出的 mixin：ZEID 编号编解码
import time
import json
import server.extraServerApi as serverApi
from LUScripts.Public import config as DB
from LUScripts.Server.context import CF, levelId, CMD, INVALID_UID, _SafeText, banblock


class ZeidMixin(object):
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
