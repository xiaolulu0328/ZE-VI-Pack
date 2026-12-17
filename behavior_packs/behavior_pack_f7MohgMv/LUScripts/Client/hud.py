# -*- coding: utf-8 -*-
# 由 ZE_LU_Client 拆出的 mixin：HUD 显隐配置与节点刷新
import client.extraClientApi as clientApi
from LUScripts.Public import config as DB
from LUScripts.Client.context import CF, PID, levelId, CPS_WINDOW


class HudMixin(object):
    # ==================== HUD：FPS / CPS / Ping ====================

    def _LoadHudFlags(self):
        # 读取本地存档配置里的开关；配置不存在或读坏就用默认值
        flags = {
            'fps': DB.HUD_DEFAULT_FPS,
            'cps': DB.HUD_DEFAULT_CPS,
            'ping': DB.HUD_DEFAULT_PING,
            'gear': True,   # 齿轮按钮默认显示
            'touchVisible': DB.TOUCH_VISIBLE_DEFAULT,
        }
        try:
            data = CF.CreateConfigClient(levelId).GetConfigData(DB.HUD_CFG_NAME)
            if isinstance(data, dict):
                for key in ('fps', 'cps', 'ping', 'gear', 'touchVisible'):
                    if key in data:
                        flags[key] = bool(data[key])
        except Exception as e:
            print '[zec] hud load config error err={}'.format(e)
        self._flags = flags
        return flags

    def _SaveHudFlags(self):
        try:
            CF.CreateConfigClient(levelId).SetConfigData(DB.HUD_CFG_NAME, dict(self._flags))
        except Exception as e:
            print '[zec] hud save config error err={}'.format(e)

    def _InitHud(self):
        self._LoadHudFlags()
        try:
            clientApi.RegisterUI(DB.ModName, DB.HUD_UI_KEY, DB.HUD_UI_CLS, DB.HUD_UI_SCREEN)
            self._hudNode = clientApi.CreateUI(DB.ModName, DB.HUD_UI_KEY, {
                'isHud': 1,
                'flags': dict(self._flags),
                'client': self,
            })
            print '[zec] hud ui created node={}'.format(self._hudNode)
            self._BindSettingsButton()
        except Exception as e:
            print '[zec] hud init error err={}'.format(e)

        self._SchedulePing()

    def _BindSettingsButton(self):
        # HUD 层的齿轮按钮：直接打开设置表单（不依赖官方通用设置页）
        # 齿轮开关关闭时按钮隐藏，但回调仍绑定（/zec gui 的入口不经过这里）
        if self._hudNode is None:
            return
        try:
            button = self._hudNode.GetBaseUIControl('/settings_button').asButton()
            button.AddTouchEventParams({'isSwallow': True})
            button.SetButtonTouchUpCallback(self._OnSettingsButton)
            # 初始显隐跟开关走
            self._hudNode.SetGearVisible(bool(self._flags.get('gear', True)))
        except Exception as e:
            print '[zec] hud settings button bind error err={}'.format(e)

    def _OnSettingsButton(self, args):
        # 齿轮开关关闭时点击无效（按钮此时应已隐藏，这里兜底拦截）
        if not self._flags.get('gear', True):
            print '[zec] gear button disabled, use /zec gui to open settings'
            return
        self.OpenHudForm()

    def _ApplyFlagsToNodes(self):
        # 开关变化后同步刷新 HUD 文本 + 齿轮按钮显隐
        node = self._hudNode
        if node is not None:
            try:
                node.ApplyFlags(self._flags)
            except Exception as e:
                print '[zec] hud apply flags error err={}'.format(e)
        # 一键切换按钮显隐也跟随设置
        self._ApplyTouchVisible()

    def ToggleHudFlag(self, key):
        # 切换单个开关，落盘并立刻刷新 HUD（保留给程序化调用）
        if key not in ('fps', 'cps', 'ping'):
            return
        self._flags[key] = not bool(self._flags.get(key, True))
        self._SaveHudFlags()
        self._ApplyFlagsToNodes()
        print '[zec] hud flag {} = {}'.format(key, self._flags[key])
