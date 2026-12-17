# -*- coding: utf-8 -*-
# 由 ZE_LU_Client 拆出的 mixin：HUD Ping 测速
import client.extraClientApi as clientApi
from LUScripts.Public import config as DB
from LUScripts.Client.context import CF, PID, levelId, CPS_WINDOW


class PingMixin(object):
    def _SchedulePing(self):
        # 用 AddTimer 自调度，而不是 AddRepeatedTimer：客户端侧的循环定时器在不同版本
        # 行为不一致，而 AddTimer 是官方 fpsClientSystem / ClientSystem 明确在用的写法
        try:
            self._pingTimer = CF.CreateGame(levelId).AddTimer(DB.HUD_PING_INTERVAL, self._PingTick)
        except Exception as e:
            self._pingTimer = None
            print '[zec] hud ping schedule error err={}'.format(e)

    # ---------- Ping ----------
    def _PingTick(self):
        # 先排下一次再发包：即使发包抛异常，测速也不会永久停摆
        self._SchedulePing()
        if not self._flags.get('ping', True):
            return
        self._pingSentAt = self._Now()
        self._pingTries += 1
        # print '[zec] ping send tries={} backs={} ms={}'.format(self._pingTries, self._pingBacks, self._pingMs)
        try:
            # 借现有 ClientEvent/ServerEvent 总线：服务端 ZecPingPong 原样回送时间戳
            self.CallServer('ZecPingPong', {'t': self._pingSentAt})
        except Exception as e:
            print '[zec] ping send error err={}'.format(e)

    def ZecPingBack(self, data):
        # 服务端回包：算出往返时间
        self._pingBacks += 1
        # print '[zec] ping back backs={} data={}'.format(self._pingBacks, data)
        try:
            sentAt = float(data.get('t', 0))
        except Exception:
            return
        if sentAt <= 0:
            return
        rtt = (self._Now() - sentAt) * 1000.0
        if rtt < 0 or rtt > 60000:
            return
        # 简单滑动平均，避免数字乱跳
        if self._pingMs < 0:
            self._pingMs = rtt
        else:
            self._pingMs = self._pingMs * 0.7 + rtt * 0.3

    def GetPingMs(self):
        return self._pingMs
