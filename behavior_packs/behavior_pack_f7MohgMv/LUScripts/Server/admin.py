# -*- coding: utf-8 -*-
# 由 ZE_LU_Server 拆出的 mixin：管理员/操作员权限判定
import time
import json
import server.extraServerApi as serverApi
from LUScripts.Public import config as DB
from LUScripts.Server.context import CF, levelId, CMD, INVALID_UID, _SafeText, banblock


class AdminMixin(object):
    # ---------- 非联机大厅：按玩家名的本地管理员名单 ----------
    def _NameKey(self, name):
        # 名字 -> 比较用的规范键：统一 utf-8 bytes、去空格、小写
        # py2 坑：GetName() 可能返回 unicode，直接 str() 遇到中文名会炸
        try:
            if isinstance(name, unicode):
                name = name.encode('utf-8')
            return str(name or '').strip().lower()
        except Exception:
            return ''

    def _AdminNameSet(self):
        # config.ADMIN_NAMES -> 规范化名字集合，首次用到时构建并缓存
        if self._adminNames is None:
            out = set()
            try:
                for item in (getattr(DB, 'ADMIN_NAMES', None) or []):
                    key = self._NameKey(item)
                    if key:
                        out.add(key)
            except Exception as e:
                print '[zec] admin names parse error err={}'.format(e)
            self._adminNames = out
            print '[zec] admin names loaded count={}'.format(len(out))
        return self._adminNames

    def _IsCloudSub(self, sub):
        # 该 /zec 子指令是否属于「只有联机大厅能用」的云端指令
        return str(sub or '').strip().lower() in self.CLOUD_SUBS

    def _BlockCloudSub(self, args, operatorId, sub):
        # 非联机大厅拦云端指令：日志 + 单播原因 + 失败回执，三样都要有
        why = self.CLOUD_SUB_TEXT.get(str(sub).strip().lower(), '云端功能')
        print '[zec] cloud cmd blocked sub={} why={}'.format(sub, why)
        try:
            CF.CreateMsg(operatorId).NotifyOneMessage(
                operatorId, '§c非联机大厅环境不支持 /zec {}：§e{}'.format(sub, why))
        except Exception as e:
            print '[zec] cloud cmd blocked notify error err={}'.format(e)
        args['return_msg_key'] = 'You Not can use this Command'
        args['return_failed'] = True

    # ---------- 操作员（OP）判定 ----------
    # 「操作员」= 房主，或权限等级 >= 2 的玩家。和管理员是两套身份：
    # 管理员来自名单，操作员来自 OP 权限，非联机大厅里两者都可以是本地玩家。
    def _IsOpSub(self, sub):
        # 该子指令是否允许「非管理员的操作员」使用
        return str(sub or '').strip().lower() in self.OP_SUBS

    def _GetPermissionLevel(self, playerId):
        # 实时权限等级；接口不存在时退回本地记账，都没有返回 -1（未知）
        if playerId is None:
            return -1
        try:
            level = CF.CreatePlayer(playerId).GetPermissionLevel()
            if level is not None:
                return int(level)
        except Exception:
            pass
        return int(self._opLevels.get(playerId, -1))

    def _IsOperator(self, playerId):
        if playerId is None:
            return False
        if self._IsHostPlayer(playerId):
            return True
        level = self._GetPermissionLevel(playerId)
        if level >= 2:
            return True
        if level >= 0:
            # 明确知道自己不是 OP
            return False
        # 等级未知（引擎没这个接口、也没抓到权限事件）：
        # 非联机大厅里房间里只有他一个人时，他必然就是房主，按操作员处理。
        # 只在「房间只有 1 人」时生效，多人房间里不会误放权。
        if not self._IsLobbyEnv():
            try:
                players = serverApi.GetPlayerList() or []
            except Exception:
                players = []
            if len(players) == 1 and players[0] == playerId:
                print '[zec] op fallback solo player pid={}'.format(playerId)
                return True
        return False

    def _IsNameAdmin(self, playerId=None, uid=None):
        # 非联机大厅环境：按 config.ADMIN_NAMES 里的玩家名判定管理员
        # 大厅房间一律返回 False —— 那边只认云端 op_config 的 ZEID，两套名单不混用
        if self._IsLobbyEnv():
            return False
        names = self._AdminNameSet()
        if not names:
            return False
        if playerId is None and uid is not None:
            playerId = self._PlayerIdByUid(uid)
        name = self._PlayerNameOf(playerId)
        if not name:
            return False
        hit = self._NameKey(name) in names
        if hit:
            print '[zec] admin by name pid={} name={}'.format(
                playerId, _SafeText(name))
        return hit

    def _IsSuperByZeid(self, uid):
        zeid = self._ZeidFromUid(uid)
        if not zeid:
            return False
        return zeid in (self._opConfig.get('superadmin') or [])

    def _AdminPrefix(self, uid, playerId=None):
        if self._IsSuperByZeid(uid):
            return "§6[§b超级管理员§6]"
        # 本地名单打开超管开关时同样显示超管前缀
        if getattr(DB, 'ADMIN_NAMES_AS_SUPER', False) and self._IsNameAdmin(playerId, uid):
            return "§6[§b超级管理员§6]"
        return "§6[§b管理员§6]"

    def _IsSuperAdmin(self, uid, playerId=None):
        # 超级管理员 = op_config.superadmin 里的 ZEID
        # 非联机大厅：ADMIN_NAMES_AS_SUPER 打开时，本地名单成员也算超管
        if self._IsSuperByZeid(uid):
            return True
        if not getattr(DB, 'ADMIN_NAMES_AS_SUPER', False):
            return False
        return self._IsNameAdmin(playerId, uid)

    def _IsAdmin(self, uid, playerId=None):
        # 普通管理员 = superadmin ∪ admin（云端 ZEID）
        # 非联机大厅 = config.ADMIN_NAMES 里的玩家名
        # 注意：不再把服务器 OP 当作管理员
        if self._IsSuperByZeid(uid):
            return True
        zeid = self._ZeidFromUid(uid)
        if zeid and zeid in (self._opConfig.get('admin') or []):
            return True
        return self._IsNameAdmin(playerId, uid)

    def _ApplyAdminPerm(self, playerId, uid):
        # 进房/授权时统一套用：给权限等级 2 + 管理员前缀
        try:
            CF.CreatePlayer(playerId).SetPermissionLevel(2)
            self._opLevels[playerId] = 2
        except Exception as e:
            print '[zec] admin perm error pid={} err={}'.format(playerId, e)
        try:
            CF.CreateName(playerId).SetPlayerPrefixAndSuffixName(
                self._AdminPrefix(uid, playerId), '§c', '', '§c', '§c')
        except Exception as e:
            print '[zec] admin prefix error pid={} err={}'.format(playerId, e)

    def _IsHostPlayer(self, playerId):
        # 判断某个 playerId 是不是当前房主。
        # 房主的 OP 权限来自「房主身份」而不是管理员名单，两者必须分开处理：
        # 被剥夺管理员时只摘掉管理员特权（前缀/名单身份），房主该有的操作员权限保留。
        if playerId is None:
            return False
        hostId = self._GetHostPlayerId()
        return hostId is not None and hostId == playerId

    def _RevokeAdminPerm(self, uid):
        playerId = self._PlayerIdByUid(uid)
        if playerId is None:
            return False
        # 房主被剥夺管理员时保留操作员权限：房主的 OP 来自房主身份而非管理员名单，
        # 一起降到 0 会让他没法管理自己开的房间（踢人/改设置），这不是「剥夺管理员」的本意。
        # 管理员特权（前缀）仍然摘掉，所以这里只补 OP、不回挂前缀。
        if self._EnsureHostPerm(playerId):
            return True
        try:
            CF.CreatePlayer(playerId).SetPermissionLevel(0)
            self._opLevels[playerId] = 0
        except Exception as e:
            print '[zec] admin revoke perm error pid={} err={}'.format(playerId, e)
        try:
            CF.CreateName(playerId).SetPlayerPrefixAndSuffixName('', '§f', '', '§f', '§f')
        except Exception as e:
            print '[zec] admin revoke prefix error pid={} err={}'.format(playerId, e)
        return True

    def _EnsureHostPerm(self, playerId):
        # 房主的操作员权限来自房主身份，与管理员名单无关。
        # 被剥夺管理员后这里只清掉管理员前缀，权限等级保持房主应有的 OP，
        # 否则房主会失去管理房间（踢人、改设置）的能力。
        if not self._IsHostPlayer(playerId):
            return False
        try:
            CF.CreatePlayer(playerId).SetPermissionLevel(2)
            self._opLevels[playerId] = 2
        except Exception as e:
            print '[zec] host perm error pid={} err={}'.format(playerId, e)
        try:
            CF.CreateName(playerId).SetPlayerPrefixAndSuffixName('', '§f', '', '§f', '§f')
        except Exception:
            pass
        print '[zec] host keep op pid={}'.format(playerId)
        return True

    def _AdminAnnounceKey(self, zeid, label):
        # 去重键必须带上「变的到底是什么」：
        # 之前只用 zeid 当键，于是 60 秒内「先授予再剥夺」时，
        # 剥夺被当成「同一件事的重复公告」直接吞掉，两个房间都看不到提示。
        return '{}|{}'.format(zeid, label)

    def _AnnounceAdminChange(self, playerId, uid, wasSuper, wasAdmin, isSuper, isAdmin, forceLabel=None):
        # 在本房间公告一次管理员身份变更，同一件事只公告一次
        zeid = self._ZeidFromUid(uid)
        if not zeid:
            return False
        # 先判定「这次到底发生了哪种迁移」，没有任何迁移就直接返回。
        # forceLabel：指令本身知道自己干了什么，本地名单没来得及同步时
        # （比如刚 add 完立刻 remove，本地 _opConfig 还是旧的）靠快照推断会得出
        # 「什么都没变」，于是发起房间也不公告。这种情况由调用方直接指定标签。
        label = forceLabel or ''
        if not label:
            if isSuper and not wasSuper:
                label = 'super-add'
            elif isAdmin and not wasAdmin:
                label = 'admin-add'
            elif wasSuper and not isSuper:
                label = 'super-remove'
            elif wasAdmin and not isAdmin:
                label = 'admin-remove'
        if not label:
            return False
        key = self._AdminAnnounceKey(zeid, label)
        now = int(time.time())
        last = self._adminAnnounced.get(key)
        if last and now - last < DB.ADMIN_ANNOUNCE_GAP:
            return False
        self._adminAnnounced[key] = now
        try:
            playerName = _SafeText(CF.CreateName(playerId).GetName())
        except Exception:
            playerName = 'ZEID:' + zeid
        if label == 'super-add':
            CMD('/say §e{}§f(ZEID:{}) 已被设为 §b超级管理员'.format(playerName, zeid))
        elif label == 'admin-add':
            CMD('/say §e{}§f(ZEID:{}) 已被授予 §b管理员§f 权限'.format(playerName, zeid))
        elif label == 'super-remove':
            CMD('/say §e{}§f(ZEID:{}) 已被移出 §c超级管理员'.format(playerName, zeid))
        else:
            CMD('/say §e{}§f(ZEID:{}) 的管理员权限已被 §c剥夺'.format(playerName, zeid))
        print '[zec] admin announce pid={} zeid={} label={} was_super={} is_super={} was_admin={} is_admin={}'.format(
            playerId, zeid, label, wasSuper, isSuper, wasAdmin, isAdmin)
        return True

    def _RefreshOnlineAdminPerm(self, prev=None):
        # 云端名单变化后调用：逐个在线玩家对一遍当前名单，该给的给、该收的收
        # prev 是变化前的名单：拿它和当前名单比对，只有「本次变更里身份真的变了」的人
        # 才在本房间公告。这样超管在 A 房间改名单，被改的玩家在 B 房间时，
        # B 房间自己轮询到名单变化也会给他公告 —— 等价于「跨存档显示」，
        # 而且不需要额外的跨房间通道（SDK 也没有这个接口）。
        prevSuper = list((prev or {}).get('superadmin') or [])
        prevAdmin = list((prev or {}).get('admin') or [])
        curSuper = list(self._opConfig.get('superadmin') or [])
        curAdmin = list(self._opConfig.get('admin') or [])
        try:
            players = serverApi.GetPlayerList() or []
        except Exception as e:
            print '[zec] admin refresh get players error err={}'.format(e)
            return
        for playerId in players:
            try:
                uid = CF.CreateHttp(levelId).GetPlayerUid(playerId)
            except Exception:
                uid = None
            # 非联机大厅拿不到真实 uid，但本地名单（ADMIN_NAMES）仍然要生效，
            # 所以这里只挡「uid 完全取不到」，不挡 INVALID_UID。
            if uid is None:
                continue
            if self._IsAdmin(uid, playerId):
                self._ApplyAdminPerm(playerId, uid)
            elif self._IsHostPlayer(playerId):
                # 云端名单里没有这个人，但他是房主：操作员权限保留，只摘管理员前缀。
                # 房主的 OP 来自房主身份，不是管理员名单，一起降掉会让房主失去管理房间的能力。
                self._EnsureHostPerm(playerId)
            elif self._IsOperator(playerId):
                # 不在名单里、也不是房主，但确实被授过 OP：保留操作员权限，只清管理员前缀。
                # 否则每次刷新都会把手动给的操作员打回普通玩家，本地 tag 指令就用不了了。
                try:
                    CF.CreatePlayer(playerId).SetPermissionLevel(2)
                    self._opLevels[playerId] = 2
                except Exception as e:
                    print '[zec] admin refresh keep op error pid={} err={}'.format(playerId, e)
                try:
                    CF.CreateName(playerId).SetPlayerPrefixAndSuffixName('', '§f', '', '§f', '§f')
                except Exception:
                    pass
            else:
                # 既不在名单里也不是房主：降回普通权限并清前缀
                try:
                    CF.CreatePlayer(playerId).SetPermissionLevel(0)
                except Exception as e:
                    print '[zec] admin refresh perm error pid={} err={}'.format(playerId, e)
                try:
                    CF.CreateName(playerId).SetPlayerPrefixAndSuffixName('', '§f', '', '§f', '§f')
                except Exception:
                    pass
            # 只对「本次变更涉及的人」公告，避免每次轮询都刷一遍
            if prev is None:
                continue
            zeid = self._ZeidFromUid(uid)
            if not zeid:
                continue
            wasSuper = zeid in prevSuper
            wasAdmin = wasSuper or (zeid in prevAdmin)
            isSuper = zeid in curSuper
            isAdmin = isSuper or (zeid in curAdmin)
            self._AnnounceAdminChange(playerId, uid, wasSuper, wasAdmin, isSuper, isAdmin)
        print '[zec] admin refresh done players={}'.format(len(players))

    def opgive(self, args):
        print args
        playerId = args['playerId']
        CF.CreatePlayer(playerId).SetPermissionLevel(2)
        self._opLevels[playerId] = 2
