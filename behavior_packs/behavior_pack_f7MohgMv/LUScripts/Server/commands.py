# -*- coding: utf-8 -*-
# 由 ZE_LU_Server 拆出的 mixin：管理命令实现（/zec admin、/ze_laba）
import time
import json
import server.extraServerApi as serverApi
from LUScripts.Public import config as DB
from LUScripts.Server.context import CF, levelId, CMD, INVALID_UID, _SafeText, banblock


class CommandMixin(object):
    def _DoAdminCommand(self, args, uid, operatorId):
        # /zec admin add|remove <ZEID> 的实际逻辑；从事件处理里拆出来，
        # 便于统一 try/except 包裹并留下可定位的日志
        if not self._IsSuperAdmin(uid, operatorId):
            # 明确告诉执行者为什么被拒，而不是静默失败
            why = '你的身份不在超级管理员名单里'
            if not self._ZeidFromUid(uid):
                why = '取不到你的 uid，无法判定身份'
            elif not self._IsLobbyEnv():
                # 非联机大厅没有云端名单，指令写不进去，提前说清楚该改哪里
                why = '非联机大厅环境没有云端名单，请改 config.py 的 ADMIN_NAMES'
            elif not self._opConfigLoaded:
                why = '云端 op_config 还未拉到（名单为空），请稍后重试'
            print '[zec] admin denied uid={} zeid={} loaded={} why={}'.format(
                uid, self._ZeidFromUid(uid), self._opConfigLoaded, why)
            try:
                CF.CreateMsg(operatorId).NotifyOneMessage(
                    operatorId, '§c无权使用 admin：§e{}'.format(why))
            except Exception, e:
                print '[zec] admin denied notify error err={}'.format(e)
            args['return_msg_key'] = 'You Not can use this Command'
            args['return_failed'] = True
            return

        action = 'add'
        targetZeid = ''
        try:
            action = str(args['args'][1].get('value') or 'add').strip().lower()
        except Exception, e:
            print '[zec] admin read action error err={}，按 add 处理'.format(e)
            action = 'add'
        try:
            targetZeid = str(args['args'][2].get('value') or '').strip().lower()
        except Exception, e:
            print '[zec] admin read zeid error err={}'.format(e)
            targetZeid = ''

        targetUid = self._UidFromZeid(targetZeid)
        if not targetZeid or targetUid is None:
            print '[zec] admin bad zeid={}'.format(repr(targetZeid))
            CF.CreateMsg(operatorId).NotifyOneMessage(
                operatorId, '§c无效的 ZEID：§e{}'.format(targetZeid or '(空)'))
            args['return_msg_key'] = 'You Not can use this Command'
            args['return_failed'] = True
            return

        targetZeid = self._ZeidFromUid(targetUid)
        # 超级管理员名单只能通过云端手改，指令不能增删 superadmin
        if targetZeid in (self._opConfig.get('superadmin') or []):
            print '[zec] admin target is superadmin zeid={}'.format(targetZeid)
            CF.CreateMsg(operatorId).NotifyOneMessage(
                operatorId, '§cZEID:{} 是超级管理员，需在云端 op_config 手动修改'.format(targetZeid))
            args['return_msg_key'] = 'You Not can use this Command'
            args['return_failed'] = True
            return

        adding = (action != 'remove')

        # 变更前的名单快照：onDone 里用它算「这次到底变了什么」，避免名字/身份判断错
        prevSuper = list(self._opConfig.get('superadmin') or [])
        prevAdmin = list(self._opConfig.get('admin') or [])
        wasSuper = targetZeid in prevSuper
        wasAdmin = wasSuper or (targetZeid in prevAdmin)
        # 指令只改 admin 列表：add 之后必在 admin 里，remove 之后必不在（超管身份不经指令变更）
        isSuper = wasSuper
        isAdmin = wasSuper or adding
        # 指令自己最清楚发生了什么，别依赖本地名单是否已同步：
        # 刚 add 完立刻 remove、或本地名单还没轮询到最新状态时，
        # 用快照对比会得出「什么都没变」，导致发起房间也不公告。
        announceLabel = 'admin-add' if adding else 'admin-remove'
        if wasSuper:
            # 超管身份不经指令变更，本来就不该有迁移；这里清空避免误报
            announceLabel = ''

        def onDone(ok, reason=''):
            if ok:
                CF.CreateMsg(operatorId).NotifyOneMessage(
                    operatorId, '§a已{}管理员：§bZEID:{}'.format(
                        '授予' if adding else '剥夺', targetZeid))
                # 执行者所在房间当场公告；同一件事的公告时间会记进 _adminAnnounced，
                # 之后本房间轮询到名单变化时不会再重复刷一遍
                self._AnnounceAdminChange(
                    self._PlayerIdByUid(targetUid), targetUid,
                    wasSuper, wasAdmin, isSuper, isAdmin, forceLabel=announceLabel)
                if adding:
                    # 在线就立刻提权并挂前缀，不用等下次进房
                    pid = self._PlayerIdByUid(targetUid)
                    if pid is not None:
                        self._ApplyAdminPerm(pid, targetUid)
                else:
                    self._RevokeAdminPerm(targetUid)
                print '[zec] admin {} ok zeid={} adder={} label={}'.format(
                    action, targetZeid, self._ZeidFromUid(uid), announceLabel)
            else:
                CF.CreateMsg(operatorId).NotifyOneMessage(
                    operatorId, '§c操作失败（云端未确认）：§bZEID:{} reason={}'.format(
                        targetZeid, reason or 'unknown'))
                print '[zec] admin {} failed zeid={} reason={}'.format(
                    action, targetZeid, reason)

        self._MutateOpConfig(targetZeid, adding, onDone)
        args['return_msg_key'] = 'Zombies Escape Command:admin executes successfully'

    def _DoLabaCommand(self, args):
        # /ze_laba <消息>：仅管理员；向所有在线房间广播
        # 1) 本房间立即播放 title/subtitle/聊天栏
        # 2) 写 uid=0 公共存储 DB.LABA_KEY 信箱，其他房间轮询到新序号后同样播放
        operatorId = args['origin']['entityId']
        uid = self._UidOf(operatorId)
        if not self._IsAdmin(uid, operatorId):
            print '[zec] laba denied uid={}'.format(uid)
            args['return_msg_key'] = 'You Not can use this Command'
            args['return_failed'] = True
            try:
                CF.CreateMsg(operatorId).NotifyOneMessage(operatorId, '§c只有管理员才能使用全服广播')
            except Exception as e:
                print '[zec] laba deny notify error err={}'.format(e)
            return
        try:
            # args[0] 是 Command enum（ze_laba），args[1] 才是消息本体
            message = str(args['args'][1].get('value') or '').strip()
        except Exception:
            message = ''
        if not message:
            args['return_msg_key'] = 'Zombies Escape Command:ze_laba executes successfully'
            return
        playerName = ''
        try:
            playerName = _SafeText(CF.CreateName(operatorId).GetName())
        except Exception:
            playerName = ''
        # 自动拼接：玩家游戏名（zeId:xxxxxxx）: 消息
        text = '§e{}（ZEID:{}）§a发送全服消息§f: {}'.format(
            playerName, self._ZeidFromUid(uid), _SafeText(message))
        print '[zec] laba from uid={} zeid={} text={}'.format(uid, self._ZeidFromUid(uid), message)
        self._LabaShow(text)
        # 云端信箱只有联机大厅才有：非联机大厅在本房间播完就结束，
        # 不再往 uid=0 公共存储写，免得每次广播都刷一条写失败日志
        if self._IsLobbyEnv():
            self._PublishLaba(text)
        else:
            print '[zec] laba local only（非联机大厅，跳过云端信箱）'
        args['return_msg_key'] = 'Zombies Escape Command:ze_laba executes successfully'
