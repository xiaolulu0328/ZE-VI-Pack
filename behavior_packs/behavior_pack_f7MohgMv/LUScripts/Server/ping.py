# -*- coding: utf-8 -*-
# 由 ZE_LU_Server 拆出的 mixin：HUD Ping 测速往返
import time
import json
import server.extraServerApi as serverApi
from LUScripts.Public import config as DB
from LUScripts.Server.context import CF, levelId, CMD, INVALID_UID, _SafeText, banblock


class PingMixin(object):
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
