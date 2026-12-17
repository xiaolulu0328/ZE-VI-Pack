# -*- coding: utf-8 -*-
# 由 ZE_LU_Server 拆出的 mixin：联机大厅云存储通道封装
import time
import json
import server.extraServerApi as serverApi
from LUScripts.Public import config as DB
from LUScripts.Server.context import CF, levelId, CMD, INVALID_UID, _SafeText, banblock


class StorageMixin(object):
    # ---------- 联机大厅存储通道封装 ----------
    # 统一入口：orderId 一律传 None（非购买类写入传空串 '' 会被网关判成非法订单，
    # 直接返回 404 页面——这就是日志里那两段 <title>404 Page Not Found</title> 的来源）

    def _StorageOk(self, data):
        # 判定一次云端响应是否真的是有效数据，而不是 HTML 错误页
        if not isinstance(data, dict) or not data:
            return False
        if 'entity' not in data:
            return False
        return True

    def _StorageWriteOk(self, data):
        # 写接口的成功判定：除结构正确外还要看返回码
        # code: 0 成功 / 2 数据冲突 / 5 订单冲突（官方 lobbyGoodsServerSystem 的说明）
        if not self._StorageOk(data):
            return False
        try:
            code = data.get('code', 0)
        except Exception:
            code = 0
        if code in (None, 0):
            return True
        print '[zec] storage write code={} resp={}'.format(code, self._StorageBrief(data))
        return False

    def _StorageBrief(self, data):
        # 日志里只留 200 字，避免把整页 HTML 打进日志
        try:
            return repr(data)[:200]
        except Exception:
            return '<unrepr>'

    def _StorageWrite(self, uid, getter, callback):
        # 闸口：uid 非 0 且不是真实 uid 时，引擎会打 `LobbySetStorageAndUserItem
        # should be int!!!` 并永不回调，这里直接按失败返回，交给上层降级。
        if uid != 0 and not self._IsRealUid(uid):
            return False
        try:
            httpComp = CF.CreateHttp(levelId)
        except Exception as e:
            print '[zec] CreateHttp failed err={}'.format(e)
            return False
        if httpComp is None:
            print '[zec] CreateHttp None（非联机大厅环境）'
            return False
        try:
            httpComp.LobbySetStorageAndUserItem(callback, uid, None, getter)
            return True
        except Exception as e:
            print '[zec] storage write error uid={}({}) err={}'.format(
                repr(uid), type(uid).__name__, e)
            return False

    def _StorageRead(self, uid, keys, callback):
        # 同上：无云端 uid 的查询只会换来一句 `LobbyGetStorage uid should be int!!`，
        # 直接不发，让调用方走 room-list / 本地兜底。
        if uid != 0 and not self._IsRealUid(uid):
            return False
        try:
            httpComp = CF.CreateHttp(levelId)
        except Exception as e:
            print '[zec] CreateHttp failed err={}'.format(e)
            return False
        if httpComp is None:
            print '[zec] CreateHttp None（非联机大厅环境）'
            return False
        try:
            httpComp.LobbyGetStorage(callback, uid, keys)
            return True
        except Exception as e:
            print '[zec] storage read error uid={}({}) err={}'.format(
                repr(uid), type(uid).__name__, e)
            return False

    # ---------- uid 归一 ----------
    # 引擎侧对 uid 有硬校验：传字符串会直接在调用阶段被拒，
    # 日志为 `LobbySetStorageAndUserItem should be int!!!`，而且**不会回调**，
    # 结果就是整轮流程白等到超时（表现为「只打了一次 miss 就静默」）。
    # 所以这里不再试字符串形态，统一归一到 int；不是合法数字的直接返回空表（调用方按失败处理）。
    def _UidVariants(self, uid):
        try:
            if isinstance(uid, basestring):
                text = uid.strip()
                if not text.isdigit():
                    print '[zec] storage uid not int: {}({})'.format(repr(uid), type(uid).__name__)
                    return []
                u = int(text)
            else:
                u = int(uid)
        except Exception as e:
            print '[zec] storage uid normalize error uid={} err={}'.format(repr(uid), e)
            return []
        # uid=0 是房间维度公共槽位（op_config / 封禁清单 / 广播信箱），永远合法；
        # 玩家维度必须是真实 uid，非联机大厅的 4294967295 直接跳过，别让引擎刷报错。
        if u != 0 and not self._IsRealUid(u):
            print '[zec] storage skip uid={}（非联机大厅无云端 uid）'.format(u)
            return []
        return [u]

    def _StorageWriteMulti(self, uids, getter, callback, tag='write'):
        # 依次尝试每种 uid 形态；全部失败时回 (None, None)
        state = {'i': 0}

        def step():
            i = state['i']
            if i >= len(uids):
                callback(None, None)
                return
            state['i'] = i + 1
            u = uids[i]

            def cb(data):
                if self._StorageWriteOk(data):
                    print '[zec] storage {} ok uid={}({})'.format(
                        tag, repr(u), type(u).__name__)
                    callback(data, u)
                    return
                print '[zec] storage {} miss uid={}({}) resp={}'.format(
                    tag, repr(u), type(u).__name__, self._StorageBrief(data))
                step()

            if not self._StorageWrite(u, getter, cb):
                step()

        step()

    def _StorageReadMulti(self, uids, keys, callback, tag='read'):
        state = {'i': 0}

        def step():
            i = state['i']
            if i >= len(uids):
                callback(None, None)
                return
            state['i'] = i + 1
            u = uids[i]

            def cb(data):
                if self._StorageOk(data):
                    print '[zec] storage {} ok uid={}({})'.format(
                        tag, repr(u), type(u).__name__)
                    callback(data, u)
                    return
                print '[zec] storage {} miss uid={}({}) resp={}'.format(
                    tag, repr(u), type(u).__name__, self._StorageBrief(data))
                step()

            if not self._StorageRead(u, keys, cb):
                step()

        step()
