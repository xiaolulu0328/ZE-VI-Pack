# -*- coding: utf-8 -*-
# 由 ZE_LU_Client 拆出的 mixin：CPS 点击统计
import client.extraClientApi as clientApi
from LUScripts.Public import config as DB
from LUScripts.Client.context import CF, PID, levelId, CPS_WINDOW


class CpsMixin(object):
    # ---------- CPS ----------
    def _Now(self):
        # 客户端没有 time 模块的时代也能用，但本项目容器里 time 可用
        import time
        return time.time()

    def _PushClick(self, bucket):
        now = self._Now()
        bucket.append(now)
        # 顺手裁掉窗口外的旧记录，避免列表无限增长
        limit = now - CPS_WINDOW
        while bucket and bucket[0] < limit:
            bucket.pop(0)

    def _CountClicks(self, bucket):
        now = self._Now()
        limit = now - CPS_WINDOW
        while bucket and bucket[0] < limit:
            bucket.pop(0)
        return len(bucket)

    def GetCps(self):
        return self._CountClicks(self._leftClicks), self._CountClicks(self._rightClicks)
