# -*- coding: utf-8 -*-
# 经验瓶子弹判伤（移植自旧 ZeProjectileScript/serverSystem.py）
# 事件监听方法（@Listen）在 ZE_LU_serverSystem.py 里，具体判定逻辑放这里，
# 通过 ProjectileMixin 混入 ZE_LU_serverSystem。
import server.extraServerApi as serverApi
from LUScripts.Public import config as DB
from LUScripts.Public import geometry as GEO
from LUScripts.Server.context import CF, levelId, CMD


class ProjectileMixin(object):
    # 经验瓶子弹每 tick 判定是否命中人类玩家（原 EntityTickServerEvent 的函数体）
    def _HandleProjectileTick(self, args):
        if args.get('identifier') != DB.XP_BOTTLE_TYPE:
            return
        entityId = args['entityId']
        entitycomp = CF.CreateExtraData(entityId)
        oldpos = entitycomp.GetExtraData(DB.XP_BOTTLE_OLD_POS_KEY)
        comp = CF.CreatePos(entityId)
        pos = comp.GetPos()
        if oldpos is None:
            oldpos = pos
        entitycomp.SetExtraData(DB.XP_BOTTLE_OLD_POS_KEY, pos)

        # 命中目标：最近的人类玩家（player=2）
        comp1 = CF.CreateEntityComponent(entityId)
        Targetlist = comp1.GetEntitiesBySelector(DB.XP_BOTTLE_TARGET_SELECTOR)
        if Targetlist == []:
            return
        Target = Targetlist[0]
        zpos = CF.CreatePos(Target).GetPos()
        # 目标脚上方 1 格到子弹本 tick 位移线段的最短距离 <= 阈值即算命中
        if GEO.perpendicular_distance(GEO.add_pos(zpos, y=1), pos, oldpos) <= DB.XP_BOTTLE_HIT_RADIUS:
            compHunt = CF.CreateHurt(Target)
            compHunt.Hurt(DB.XP_BOTTLE_DAMAGE,
                          serverApi.GetMinecraftEnum().ActorDamageCause.Projectile,
                          CF.CreateBulletAttributes(entityId).GetSourceEntityId(),
                          entityId)
            CMD('/kill @s', entityId)

    # 抛射物生成时记下初始位置，作为第一条位移线段的起点（原 SpawnProjectileServerEvent）
    def _HandleProjectileSpawn(self, args):
        entityId = args['spawnerId']
        comp = CF.CreatePos(entityId)
        pos = GEO.add_pos(GEO.round_coordinate(comp.GetPos()), y=1.5)
        entitycomp = CF.CreateExtraData(entityId)
        entitycomp.SetExtraData(DB.XP_BOTTLE_OLD_POS_KEY, pos)

    # 命中效果触发时补一次判定（原 ProjectileDoHitEffectEvent）
    def _HandleProjectileHitEffect(self, args):
        comp = CF.CreateEngineType(args['id'])
        engineType = comp.GetEngineTypeStr()
        if engineType == DB.XP_BOTTLE_TYPE:
            self._HandleProjectileTick({
                'entityId': args['id'],
                'identifier': engineType
            })
