# -*- coding: utf-8 -*-
# 由 ZE_LU_Server 拆出的 mixin：跨房间全服广播（/ze_laba）
import time
import json
import server.extraServerApi as serverApi
from LUScripts.Public import config as DB
from LUScripts.Server.context import CF, levelId, CMD, INVALID_UID, _SafeText, banblock


class BroadcastMixin(object):
    # ==================== /ze_laba 全服广播 ====================
    # 跨房间唯一可用通道仍是联机大厅 uid=0 公共存储 + 轮询
    # （SDK 没有 LobbyBroadcast / LobbySendMsg / LobbyGetAllRoom 之类的接口）
    # 发起房间写 {'seq': 毫秒时间戳, 'text': 广播文本} 到 DB.LABA_KEY，
    # 所有房间轮询到新序号就播放 title/subtitle/聊天栏；
    # 发起房间先记下自己的 seq，轮询读到相同序号直接跳过，不会重复播。

    def _LabaShow(self, text):
        # py2 坑：text 若是 unicode（GetName/json.loads 都可能返回 unicode），
        # '/say {}'.format(unicode) 会按 ascii 解码直接抛 UnicodeDecodeError。
        # 统一归一成 utf-8 bytes 再拼格式串。
        if isinstance(text, unicode):
            text = text.encode('utf-8')
        # 本房间播放：title 固定「§e全服广播」，subtitle 放消息正文，聊天栏再补一条
        try:
            CMD('/playsound ui.toast.challenge_complete @a')
            CMD('/title @a subtitle §f{}'.format(text))
            CMD('/title @a title §e全服广播')
        except Exception as e:
            print '[zec] laba title error err={}'.format(e)
        try:
            CMD('/say {}'.format(text))
        except Exception as e:
            print '[zec] laba say error err={}'.format(e)

    def _PublishLaba(self, text):
        seq = int(time.time() * 1000)
        self._labaSeq = seq
        payload = {'seq': seq, 'text': text}

        def getter():
            return [{'key': DB.LABA_KEY, 'value': json.dumps(payload)}]

        def callback(data):
            if not self._StorageOk(data):
                print '[zec] laba publish no resp resp={}'.format(self._StorageBrief(data))
                return
            print '[zec] laba published seq={}'.format(seq)

        if self._StorageWrite(0, getter, callback):
            print '[zec] laba publish seq={}'.format(seq)
        return seq

    def _LoadLaba(self):
        if not self._IsLobbyEnv():
            # 没有云端信箱就标成已就绪，别让 /ze_laba 一直停在「未就绪」
            self._labaReady = True
            return
        def callback(data):
            if not self._StorageOk(data):
                # 网络失败也算完成过一次轮询，避免永远卡在「未就绪」状态
                self._labaReady = True
                return
            self._labaReady = True
            seq = 0
            text = None
            for item in (data.get('entity') or {}).get('data', []):
                if item.get('key') != DB.LABA_KEY:
                    continue
                try:
                    payload = json.loads(item.get('value') or '')
                except Exception:
                    payload = None
                if isinstance(payload, dict):
                    try:
                        seq = int(payload.get('seq') or 0)
                    except Exception:
                        seq = 0
                    text = payload.get('text')
                break
            if seq <= 0 or not text:
                return
            self._labaReady = True
            if self._labaSeq <= 0 and seq <= self._labaBootMs:
                # 开局前就躺在信箱里的旧广播，只记基线不回放
                self._labaSeq = seq
                print '[zec] laba baseline seq={}'.format(seq)
                return
            if seq == self._labaSeq:
                # 自己发的那条，或已经播过的旧广播
                return
            # py2 坑：text 可能是 unicode（json.loads 返回），直接 format/print
            # 会按 ascii 编码炸（'ascii' codec can't encode），先归一 utf-8 bytes
            if isinstance(text, unicode):
                text = text.encode('utf-8')
            print '[zec] laba received seq={} text={}'.format(seq, text)
            self._labaSeq = seq
            self._LabaShow(text)

        self._StorageRead(0, [DB.LABA_KEY], callback)
