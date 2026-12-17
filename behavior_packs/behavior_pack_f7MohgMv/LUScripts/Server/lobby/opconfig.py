# -*- coding: utf-8 -*-
# 由 ZE_LU_Server 拆出的 mixin：联机大厅 op_config 管理员名单同步
import time
import json
import server.extraServerApi as serverApi
from LUScripts.Public import config as DB
from LUScripts.Server.context import CF, levelId, CMD, INVALID_UID, _SafeText, banblock


class OpConfigMixin(object):
    def _ParseOpConfig(self, value):
        # 兼容两种云端写法：JSON 字符串，或直接是 dict
        # 返回 None 表示「这份值不可信」——调用方必须保留旧名单，不能当成空名单
        # 返回 {'superadmin': [...], 'admin': [...]}（含两个空 list）表示「云端明确说没有」
        cfg = {'superadmin': [], 'admin': []}
        if isinstance(value, basestring):
            try:
                value = json.loads(value)
            except Exception as e:
                print '[zec] op_config json error err={}'.format(e)
                return None
        if not isinstance(value, dict):
            return None
        cfg['superadmin'] = self._ZeidList(value.get('superadmin'))
        cfg['admin'] = self._ZeidList(value.get('admin'))
        return cfg

    def _LoadOpConfig(self):
        # 轮询名单：一次读两个键，拿不到就保留上一份本地名单，绝不清空
        #   OP_WRITE_KEY（zecOpConfig）—— 地图自己写的，有就以它为准
        #   OP_CONFIG_KEY（op_config）  —— 平台预置的种子，只在可写键没有时兜底
        if not self._IsLobbyEnv():
            # 非联机大厅：管理员改由 config.ADMIN_NAMES 判定，不再轮询云端
            return
        def callback(data, used=None):
            if not self._StorageOk(data):
                print '[zec] op_config no resp resp={}'.format(self._StorageBrief(data))
                return
            gotWrite = None
            gotSeed = None
            for item in (data.get('entity') or {}).get('data', []):
                key = item.get('key')
                if key == DB.OP_WRITE_KEY:
                    gotWrite = item.get('value')
                elif key == DB.OP_CONFIG_KEY:
                    gotSeed = item.get('value')
            if gotWrite is None and gotSeed is None:
                print '[zec] op_config key absent，保留本地名单 super={} admin={}'.format(
                    len(self._opConfig.get('superadmin') or []),
                    len(self._opConfig.get('admin') or []))
                return
            cfg = None
            source = ''
            if gotWrite is not None:
                cfg = self._ParseOpConfig(gotWrite)
                source = DB.OP_WRITE_KEY
                if cfg is None:
                    print '[zec] op_config write-key unparsable，尝试平台种子'
            if cfg is None and gotSeed is not None:
                cfg = self._ParseOpConfig(gotSeed)
                source = DB.OP_CONFIG_KEY
            if cfg is None:
                # 两个键都在但都解析不了（脏数据 / 非 dict / 坏 JSON）：同样不清空
                print '[zec] op_config unparsable，保留本地名单 super={} admin={}'.format(
                    len(self._opConfig.get('superadmin') or []),
                    len(self._opConfig.get('admin') or []))
                return
            oldSuper = list(self._opConfig.get('superadmin') or [])
            oldAdmin = list(self._opConfig.get('admin') or [])
            self._opConfig = cfg
            self._opConfigLoaded = True
            changed = (oldSuper != cfg['superadmin']) or (oldAdmin != cfg['admin'])
            print '[zec] op_config loaded super={} admin={} changed={} from={}'.format(
                len(cfg['superadmin']), len(cfg['admin']), changed, source)
            if changed:
                # 名单变了：在线玩家的权限跟着刷新，不用等他们重新进房
                # 被移出名单的人立刻降权 + 清前缀；新进名单的人立刻提权
                # 传入旧名单，用来判断「这个人在本次变更里身份有没有变」，变了就在本房间公告
                self._RefreshOnlineAdminPerm({'superadmin': oldSuper, 'admin': oldAdmin})

        self._StorageReadMulti(self._UidVariants(0),
                               [DB.OP_WRITE_KEY, DB.OP_CONFIG_KEY],
                               callback, tag='op_config-load')

    def _SaveOpConfig(self, cfg, done=None, _retry=0):
        # 回写 op_config（uid=0 公共存储），成功后同步内存名单
        payload = {'superadmin': list(cfg.get('superadmin') or []),
                   'admin': list(cfg.get('admin') or [])}

        # value 必须是字符串：同一个 uid=0 槽位，forbid 清单写 json.dumps(...) 字符串
        # 能拿到 `forbid list set ok`，而 op_config 早期直接把 dict 塞进去，回调恒为 None
        # （日志 `[zec] op_config save failed resp=None`）。网关不接受 dict 值。
        try:
            text = json.dumps(payload)
        except Exception as e:
            print '[zec] op_config dump error err={}'.format(e)
            if done is not None:
                done(False)
            return

        def getter():
            return [{'key': DB.OP_WRITE_KEY, 'value': text}]

        # 回调可能永远不来（网关丢包）：到点按失败收尾并重试，避免指令永久无响应
        state = {'done': False}

        def settle(ok):
            if state['done']:
                return False
            state['done'] = True
            if done is not None:
                done(ok)
            return True

        def callback(data):
            ok = self._StorageWriteOk(data)
            if ok:
                parsed = self._ParseOpConfig(text)
                if parsed is not None:
                    self._opConfig = parsed
                    self._opConfigLoaded = True
                print '[zec] op_config saved super={} admin={}'.format(
                    len(self._opConfig['superadmin']), len(self._opConfig['admin']))
                settle(True)
                return

            print '[zec] op_config save failed resp={} retry={}'.format(
                self._StorageBrief(data), _retry)
            if _retry < DB.OP_CONFIG_SAVE_RETRY:
                # 网关偶发不收：隔一会儿重来，别让一次抖动就判定管理员操作失败。
                # 先把自己标成已收尾（但不回调 done），否则本轮的写超时定时器
                # 稍后醒来会再排一条重试链，重试次数翻倍、done 也可能被叫两次。
                state['done'] = True
                delay = 1.0 + 0.5 * _retry
                try:
                    CF.CreateGame(levelId).AddTimer(
                        delay, lambda: self._SaveOpConfig(cfg, done, _retry + 1))
                    return
                except Exception as e:
                    print '[zec] op_config retry timer error err={}'.format(e)
            settle(False)

        def on_multi(data, used):
            # _StorageWriteMulti 只在成功时给有效 data；全形态失败时给 (None, None)
            if data is None:
                print '[zec] op_config save unavailable（uid=0 各形态均失败）'
                callback(None)
                return
            callback(data)

        # 写入同样跑一遍 uid 形态自适应（int 0 / str '0'），和封禁通道保持一致
        self._StorageWriteMulti(self._UidVariants(0), getter, on_multi, tag='op_config')

        # 写入超时兜底：回调一直不来也要给出明确失败，并在预算内重试
        def on_timeout():
            if state['done']:
                return
            print '[zec] op_config save timeout retry={}'.format(_retry)
            callback(None)

        try:
            CF.CreateGame(levelId).AddTimer(DB.FORBID_WRITE_TIMEOUT, on_timeout)
        except Exception as e:
            print '[zec] op_config save timeout timer error err={}'.format(e)

    def _MutateOpConfig(self, zeid, adding, done=None):
        # 读-改-写：先拉最新云端名单，再改，避免覆盖别处的改动
        zeid = str(zeid or '').strip().lower()
        if not zeid:
            if done is not None:
                done(False, 'invalid')
            return

        def apply(base):
            cfg = {'superadmin': list(base.get('superadmin') or []),
                   'admin': list(base.get('admin') or [])}
            admins = [z for z in cfg['admin'] if z != zeid]
            if adding:
                admins.append(zeid)
            cfg['admin'] = admins
            return cfg

        def finish(ok, reason=''):
            if done is not None:
                done(ok, reason)

        # 收尾只许走一次：读回调、读超时兜底、写回调都可能先到
        state = {'wrote': False}

        def abort(reason):
            # 读不到云端名单就绝不能写：本地名单通常是空的，
            # 拿它当基底回写会直接把云端 superadmin 覆盖成空，超管把自己关在门外。
            if state['wrote']:
                return
            state['wrote'] = True
            print '[zec] op_config mutate abort zeid={} adding={} reason={}'.format(
                zeid, adding, reason)
            finish(False, reason)

        def start_write(base, how):
            if state['wrote']:
                return
            state['wrote'] = True
            print '[zec] op_config mutate write zeid={} adding={} base_super={} base_admin={} via={}'.format(
                zeid, adding, len(base.get('superadmin') or []),
                len(base.get('admin') or []), how)
            self._SaveOpConfig(apply(base), finish)

        def callback(data, used=None):
            if self._StorageOk(data):
                base = self._opConfig
                for item in (data.get('entity') or {}).get('data', []):
                    key = item.get('key')
                    if key == DB.OP_WRITE_KEY:
                        # 可写键优先：它才是 /zec admin 的权威结果
                        parsed = self._ParseOpConfig(item.get('value'))
                        if parsed is not None:
                            base = parsed
                        else:
                            print '[zec] op_config write-key read unparsable'
                        break
                if base is self._opConfig:
                    for item in (data.get('entity') or {}).get('data', []):
                        if item.get('key') == DB.OP_CONFIG_KEY:
                            parsed = self._ParseOpConfig(item.get('value'))
                            if parsed is not None:
                                base = parsed
                                print '[zec] op_config mutate base from 平台种子'
                            break
                start_write(base, 'cloud')
                return
            print '[zec] op_config read before write no resp resp={}'.format(
                self._StorageBrief(data))
            abort('read-fail')

        print '[zec] op_config mutate start zeid={} adding={}'.format(zeid, adding)
        # 读两个键：先看地图可写键，没有再用平台种子兜底。
        # 注意：_StorageReadMulti 不返回成功/失败，最终结论只由 callback 决定
        self._StorageReadMulti(self._UidVariants(0),
                               [DB.OP_WRITE_KEY, DB.OP_CONFIG_KEY],
                               callback, tag='op_config-read')
        # 读超时兜底：回调一直不来就明确失败，别让指令永远无响应
        try:
            CF.CreateGame(levelId).AddTimer(
                DB.FORBID_WRITE_TIMEOUT,
                lambda: abort('read-timeout'))
        except Exception as e:
            print '[zec] op_config read timeout timer error err={}'.format(e)

    def _VerifyLobbyByUid(self):
        # 复核：CreateHttp 能拿到组件并不能证明是联机大厅 —— 非联机大厅也可能有这个组件，
        # 但那时房内**所有**玩家的 GetPlayerUid 都是 INVALID_UID。
        # 只在有玩家在线时下结论，拿不到 uid（异常）的一律不下结论，下次再试。
        try:
            players = serverApi.GetPlayerList() or []
        except Exception:
            return
        if not players:
            return
        try:
            httpComp = CF.CreateHttp(levelId)
        except Exception:
            httpComp = None
        if httpComp is None:
            self._lobbyEnv = False
            self._lobbyEnvVerified = True
            print '[zec] admin env downgrade to local（CreateHttp 不可用）'
            return
        known = 0
        real = 0
        for pid in players:
            try:
                u = httpComp.GetPlayerUid(pid)
            except Exception:
                continue
            known += 1
            if self._IsRealUid(u):
                real += 1
        if not known:
            return
        self._lobbyEnvVerified = True
        if real == 0:
            self._lobbyEnv = False
            print '[zec] admin env downgrade to local（在线 {} 人全部无云端 uid，判定非联机大厅）'.format(known)
        else:
            print '[zec] admin env confirm lobby（在线 {} 人云端 uid 可用）'.format(known)

    def _IsLobbyEnv(self):
        # 判定是否联机大厅房间，结果缓存（判权是热路径，不能每次建组件）
        #   ADMIN_ENV_MODE='local'/'lobby' 直接按配置走，方便本地测试
        #   'auto' 看 CreateHttp：大厅能拿到组件，单机/本地开房拿到 None
        #          （与 _StorageWrite / _StorageRead 里的判定一致）
        # 注意 auto 的这份判据并不充分：非联机大厅有时也能拿到 CreateHttp，
        # 但那时所有玩家的 uid 都是 INVALID_UID，所以进房后由 _VerifyLobbyByUid 复核降级。
        # 强制模式优先于缓存：改 config 后不必重启也能立刻生效
        mode = str(getattr(DB, 'ADMIN_ENV_MODE', 'auto') or 'auto').strip().lower()
        if mode == 'local':
            if self._lobbyEnv is not False:
                print '[zec] admin env forced local，本地名单生效 count={}'.format(
                    len(self._AdminNameSet()))
            self._lobbyEnv = False
            self._lobbyEnvVerified = True
            return False
        if mode == 'lobby':
            if self._lobbyEnv is not True:
                print '[zec] admin env forced lobby，本地名单不生效'
            self._lobbyEnv = True
            self._lobbyEnvVerified = True
            return True
        if self._lobbyEnvVerified:
            return self._lobbyEnv
        if self._lobbyEnv is not None:
            if self._lobbyEnv:
                self._VerifyLobbyByUid()
            return self._lobbyEnv
        env = False
        try:
            env = CF.CreateHttp(levelId) is not None
        except Exception as e:
            print '[zec] admin env detect error err={}'.format(e)
            env = False
        self._lobbyEnv = env
        print '[zec] admin env detect lobby={} local_names={}'.format(
            env, len(self._AdminNameSet()))
        if env:
            self._VerifyLobbyByUid()
        else:
            self._lobbyEnvVerified = True
        return self._lobbyEnv
