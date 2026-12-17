# -*- coding: utf-8 -*-
# 服务端各 mixin 共用的引擎句柄、常量与工具函数
import time
import json
import server.extraServerApi as serverApi
from LUScripts.Public import config as DB

CF = serverApi.GetEngineCompFactory()
levelId = serverApi.GetLevelId()
CMD = CF.CreateCommand(levelId).SetCommand

banblock = ["minecraft:chest","minecraft:trapped_chest",
             "minecraft:ender_chest","minecraft:barrel",
             "minecraft:hopper",
             "minecraft:dispenser","minecraft:dropper",
             "minecraft:furnace","minecraft:blast_furnace",
             "minecraft:smoker","minecraft:anvil",
             "minecraft:smithing_table"]

# 非联机大厅（单机 / 本地开房）里，GetPlayerUid 对所有玩家都返回 0xFFFFFFFF。
# 它不是「某个玩家的 uid」，而是「没有云端 uid」的哨兵值：
# 拿它去调 LobbyGetStorage 只会得到 `LobbyGetStorage uid should be int!!`
# （py2 里 4294967295 是 long，引擎按 int 校验直接拒），并且回调恒为空。
# 所以凡是 uid 维度的云端操作，先过 _IsRealUid 这道闸。
INVALID_UID = 4294967295

def _SafeText(value):
    # py2 坑：把玩家名塞进 bytes 格式串（'... {}'.format(name)）时，
    # 如果 name 是 unicode，str.format 会先用 ascii 编码它 —— 中文名直接抛
    # UnicodeEncodeError。GetName() 在不同环境下可能给 unicode 也可能给 utf-8 bytes，
    # 这里统一转成 bytes，两者都能安全参与格式化。
    if isinstance(value, unicode):
        try:
            return value.encode('utf-8')
        except Exception:
            return repr(value)
    return value
