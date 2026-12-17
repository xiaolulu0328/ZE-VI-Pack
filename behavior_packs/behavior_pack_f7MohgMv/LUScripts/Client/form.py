# -*- coding: utf-8 -*-
# 由 ZE_LU_Client 拆出的 mixin：HUD 设置表单界面的打开与回传
import client.extraClientApi as clientApi
from LUScripts.Public import config as DB
from LUScripts.Client.context import CF, PID, levelId, CPS_WINDOW


class FormMixin(object):
    # ==================== HUD 设置表单（JSON UI，/zec gui 弹出）====================

    def _InitForm(self):
        # 注册设置表单界面：数据由客户端本地拼好直接 PushScreen，
        # 不走 RegisterSettingInst（联机大厅下那页按开平 itemId 渲染，没上架就是空白）
        try:
            clientApi.RegisterUI(DB.ModName, DB.FORM_UI_KEY, DB.FORM_UI_CLS, DB.FORM_UI_SCREEN)
        except Exception as e:
            print '[zec] form register ui error err={}'.format(e)

    def _BuildHudForm(self):
        # 表单元素：说明 + 开关（fps/cps/ping/齿轮/切换按钮）+ 重置按钮 + 提交
        flags = self._flags
        form = [
            {'type': 'label', 'text': '左下角状态显示（FPS / CPS / Ping）'},
            {'type': 'toggle', 'tag': 'fps', 'text': '显示 FPS', 'default': bool(flags.get('fps', True))},
            {'type': 'toggle', 'tag': 'cps', 'text': '显示 CPS（左键 | 右键）', 'default': bool(flags.get('cps', True))},
            {'type': 'toggle', 'tag': 'ping', 'text': '显示 Ping', 'default': bool(flags.get('ping', True))},
            {'type': 'toggle', 'tag': 'gear', 'text': '显示左下角设置按钮（关闭后仅可用 /zec gui 打开本页面）', 'default': bool(flags.get('gear', True))},
            {'type': 'label', 'text': '\n触摸屏/准星切换按钮'},
            {'type': 'toggle', 'tag': 'touchVisible', 'text': '显示一键切换按钮', 'default': bool(flags.get('touchVisible', True))},
            {'type': 'button', 'tag': 'resetTouchPos', 'text': '重置切换按钮位置'},
            {'type': 'button', 'tag': 'submit', 'text': '确定'},
        ]
        return form

    def OpenHudForm(self):
        # 重复触发时先关再开，避免叠两个表单
        if self._formOpen:
            try:
                clientApi.PopScreen()
            except Exception:
                pass
            self._formOpen = False
        data = {
            'form': self._BuildHudForm(),
            'title': DB.FORM_TITLE,
            'boardId': 'zec_hud_settings',
        }
        try:
            clientApi.PushScreen(DB.ModName, DB.FORM_UI_KEY, {'data': data, 'client': self})
            self._formNode = clientApi.GetTopScreen()
            self._formOpen = True
        except Exception as e:
            self._formOpen = False
            print '[zec] form push error err={}'.format(e)

    def ZecGuiToggle(self, data=None):
        # 服务端 /zec gui 通过 ServerEvent 总线调到这里，打开设置表单
        self.OpenHudForm()

    def OnFormResult(self, boardId, click, data):
        # 表单关闭回调：把开关写回 _flags 并落盘
        if boardId != 'zec_hud_settings':
            return
        self._formOpen = False
        changed = False
        for key in ('fps', 'cps', 'ping', 'gear', 'touchVisible'):
            if key in data:
                value = bool(data[key])
                if value != self._flags.get(key):
                    changed = True
                self._flags[key] = value
        if changed:
            self._SaveHudFlags()
            self._ApplyFlagsToNodes()
        # 「重置切换按钮位置」按钮：表单会关闭，这里顺带把当前开关状态一起落盘
        if click == 'resetTouchPos':
            self.ResetTouchPos()
        print '[zec] form result click={} data={}'.format(click, data)
