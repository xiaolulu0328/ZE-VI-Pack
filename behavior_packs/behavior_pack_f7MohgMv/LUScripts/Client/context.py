# -*- coding: utf-8 -*-
# 客户端各 mixin 共用的引擎句柄与常量
import client.extraClientApi as clientApi
from LUScripts.Public import config as DB

CF = clientApi.GetEngineCompFactory()
PID = clientApi.GetLocalPlayerId()
levelId = clientApi.GetLevelId()

# CPS 统计窗口（秒）：只统计最近 1 秒内的点击次数
CPS_WINDOW = 1.0
