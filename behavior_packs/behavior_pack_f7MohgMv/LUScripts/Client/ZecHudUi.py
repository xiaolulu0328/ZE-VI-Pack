# -*- coding: utf-8 -*-
# HUD：屏幕底部横向一行显示 FPS / CPS / Ping
# 控件路径：/hud（对应 ui/zec_hud.json 里的单个 label）
import client.extraClientApi as clientApi
from LUScripts.Public import config as DB

ScreenNode = clientApi.GetScreenNodeCls()
CF = clientApi.GetEngineCompFactory()
levelId = clientApi.GetLevelId()

# 30 帧/秒，每 3 帧刷一次文本 ≈ 10Hz，够看又不吃性能
REFRESH_EVERY = 3
# 三段之间的分隔符
SEP = u' §8| §r'


def _RefreshEvery():
    # 兜底：REFRESH_EVERY 若被改成 None / 0 / 非数字，取模会抛
    # TypeError: unsupported operand type(s) for %: 'int' and 'NoneType'
    # 或 ZeroDivisionError，每帧刷屏。这里统一夹到 [1, 60]。
    try:
        v = int(REFRESH_EVERY)
    except (TypeError, ValueError):
        return 3
    if v < 1:
        return 1
    if v > 60:
        return 60
    return v


class ZecHudScreen(ScreenNode):
    def __init__(self, namespace, name, param):
        ScreenNode.__init__(self, namespace, name, param)
        param = param or {}
        self.client = param.get('client')
        self.flags = param.get('flags') or {}
        self._labels = {}
        self._visible = {}
        self._lastText = {}
        self._tick = 0
        self._gameComp = None
        try:
            self._gameComp = CF.CreateGame(levelId)
        except Exception as e:
            print '[zec] hud CreateGame error err={}'.format(e)

    # ---------- 控件获取 ----------
    def _Label(self, key):
        if key in self._labels:
            return self._labels[key]
        path = '/{}'.format(key)
        try:
            ctrl = self.GetBaseUIControl(path)
            if ctrl is None:
                return None
            label = ctrl.asLabel()
        except Exception as e:
            print '[zec] hud get control {} error err={}'.format(key, e)
            return None
        self._labels[key] = label
        return label

    def _SetText(self, key, text):
        if self._lastText.get(key) == text:
            return
        label = self._Label(key)
        if label is None:
            return
        try:
            label.SetText(text)
            self._lastText[key] = text
        except Exception as e:
            print '[zec] hud set text {} error err={}'.format(key, e)

    def _SetVisible(self, key, visible):
        visible = bool(visible)
        if self._visible.get(key) == visible:
            return
        try:
            ctrl = self.GetBaseUIControl('/{}'.format(key))
            if ctrl is None:
                return
            ctrl.SetVisible(visible)
            self._visible[key] = visible
        except Exception as e:
            print '[zec] hud set visible {} error err={}'.format(key, e)

    # ---------- 开关 ----------
    def ApplyFlags(self, flags):
        self.flags = flags or {}
        # 只有单独一行的 HUD：三个开关全关时才整行隐藏
        self._SetVisible('hud', self._AnyOn())
        # 齿轮按钮显隐跟 gear 开关走
        self.SetGearVisible(bool(self.flags.get('gear', True)))

    def SetGearVisible(self, visible):
        # 齿轮按钮独立于 HUD 文本行：关闭后只留 /zec gui 入口
        self._SetVisible('settings_button', bool(visible))

    def _AnyOn(self):
        return bool(self.flags.get('fps', True)
                    or self.flags.get('cps', True)
                    or self.flags.get('ping', True))

    # ---------- 生命周期 ----------
    def Create(self):
        print '[zec] hud created'
        self.ApplyFlags(self.flags)

    def Update(self):
        self._tick += 1
        if self._tick % _RefreshEvery():
            return

        parts = []

        if self.flags.get('fps', True):
            fps = 0.0
            try:
                fps = float(self._gameComp.GetFps())
            except Exception as e:
                print '[zec] hud GetFps error err={}'.format(e)
            parts.append(u'§bFPS §f{}'.format(int(round(fps))))

        if self.flags.get('cps', True):
            left, right = 0, 0
            if self.client is not None:
                try:
                    left, right = self.client.GetCps()
                except Exception as e:
                    print '[zec] hud GetCps error err={}'.format(e)
            # 左键 | 右键
            parts.append(u'§aCPS §f{} §7| §f{}'.format(left, right))

        if self.flags.get('ping', True):
            ms = -1
            if self.client is not None:
                try:
                    ms = self.client.GetPingMs()
                except Exception as e:
                    print '[zec] hud GetPing error err={}'.format(e)
            if ms is None or ms < 0:
                parts.append(u'§ePing §7--')
            else:
                parts.append(u'§ePing §f{}ms'.format(int(ms)))

        self._SetVisible('hud', bool(parts))
        if parts:
            self._SetText('hud', SEP.join(parts))

    def Destroy(self):
        print '[zec] hud destroyed'
