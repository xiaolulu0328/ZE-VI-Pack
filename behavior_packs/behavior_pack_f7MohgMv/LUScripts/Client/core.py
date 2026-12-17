# -*- coding: utf-8 -*-
# 由 ZE_LU_Client 拆出的 mixin：客户端事件发送封装
import client.extraClientApi as clientApi
from LUScripts.Public import config as DB
from LUScripts.Client.context import CF, PID, levelId, CPS_WINDOW


class CoreMixin(object):
    def CallServer(self, funcName, *args, **kwargs):
        self.NotifyToServer('ClientEvent', DB.CreateEventData(funcName, args, kwargs))

    def CallClient(self, playerId, funcName, *args, **kwargs):
        if playerId==PID:return getattr(self, funcName)(*args, **kwargs)
        self.CallServer('CallClient', playerId, funcName, *args, **kwargs)

    def CallAllClient(self, funcName, *args, **kwargs):
        self.CallServer('CallAllClient', funcName, *args, **kwargs)

    def config(self, args):
        print args
