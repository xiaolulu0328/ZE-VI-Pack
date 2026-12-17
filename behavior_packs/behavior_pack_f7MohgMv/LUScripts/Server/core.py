# -*- coding: utf-8 -*-
# 由 ZE_LU_Server 拆出的 mixin：服务端事件发送封装
import time
import json
import server.extraServerApi as serverApi
from LUScripts.Public import config as DB
from LUScripts.Server.context import CF, levelId, CMD, INVALID_UID, _SafeText, banblock


class CoreMixin(object):
    def CallClient(self, playerId, funcName, *args, **kwargs):
        self.NotifyToClient(playerId, 'ServerEvent', DB.CreateEventData(funcName, args, kwargs))

    def CallAllClient(self, funcName, *args, **kwargs):
        self.BroadcastToAllClient('ServerEvent', DB.CreateEventData(funcName, args, kwargs))
