# -*- coding: utf-8 -*-
# 由 ZE_LU_Client 拆出的 mixin：触摸屏/准星操作切换按钮
import client.extraClientApi as clientApi
from LUScripts.Public import config as DB
from LUScripts.Client.context import CF, PID, levelId, CPS_WINDOW


class TouchMixin(object):
    # ==================== 一键切换 触摸屏 / 准星 操作 ====================

    def _InitTouch(self):
        # 读取上次保存的模式并应用，然后创建可拖动切换按钮 UI
        self._LoadTouchMode()
        self._ApplyControlMode()
        try:
            clientApi.RegisterUI(DB.ModName, DB.TOUCH_UI_KEY, DB.TOUCH_UI_CLS, DB.TOUCH_UI_SCREEN)
            self._touchNode = clientApi.CreateUI(DB.ModName, DB.TOUCH_UI_KEY, {
                'isHud': 1,
                'client': self,
            })
            print '[zec] touch ui created node={}'.format(self._touchNode)
            # 创建后立即套用显隐开关（_InitHud 先于 _InitTouch 执行，_flags 已加载）
            self._ApplyTouchVisible()
        except Exception as e:
            print '[zec] touch init error err={}'.format(e)

    def _ApplyTouchVisible(self):
        # 一键切换按钮的显隐跟随设置开关
        node = self._touchNode
        if node is None:
            return
        try:
            node.SetVisible(bool(self._flags.get('touchVisible', True)))
        except Exception as e:
            print '[zec] touch apply visible error err={}'.format(e)

    def ResetTouchPos(self):
        # 重置一键切换按钮的位置到默认锚点（设置表单的「重置位置」按钮调用）
        if self._touchNode is None:
            return
        try:
            self._touchNode.ResetPosition()
            CF.CreateTextNotifyClient(levelId).SetLeftCornerNotify(u'[ZecHud] 切换按钮位置已重置')
        except Exception as e:
            print '[zec] touch reset pos error err={}'.format(e)

    def _LoadTouchMode(self):
        try:
            data = CF.CreateConfigClient(levelId).GetConfigData(DB.TOUCH_MODE_CFG_KEY)
            # GetConfigData 直接返回存进去的值（bool），做一次类型兜底
            if isinstance(data, bool):
                self._touchMode = data
            elif data is None:
                self._touchMode = DB.TOUCH_MODE_DEFAULT
        except Exception as e:
            print '[zec] touch load config error err={}'.format(e)
            self._touchMode = DB.TOUCH_MODE_DEFAULT

    def _SaveTouchMode(self):
        try:
            CF.CreateConfigClient(levelId).SetConfigData(DB.TOUCH_MODE_CFG_KEY, bool(self._touchMode))
        except Exception as e:
            print '[zec] touch save config error err={}'.format(e)

    def _GetOperationComp(self):
        try:
            return CF.CreateOperation(levelId)
        except Exception as e:
            print '[zec] touch CreateOperation error err={}'.format(e)
            return None

    def _ApplyControlMode(self):
        # 官方 API：SetControlMode(mode) 0=摇杆并点击互动(触摸屏)
        #                              1=摇杆并瞄准十字线(准星)
        # 没有 GetControlMode / 模式变更事件，故用本地 _touchMode 记录状态。
        comp = self._GetOperationComp()
        if comp is None:
            return
        mode = 0 if self._touchMode else 1
        try:
            ok = comp.SetControlMode(mode)
            print '[zec] SetControlMode mode={} ok={}'.format(mode, ok)
        except Exception as e:
            print '[zec] SetControlMode error err={}'.format(e)
        if DB.TOUCH_MODE_LOCK:
            try:
                comp.SetControlModeLock(True)
            except Exception as e:
                print '[zec] SetControlModeLock error err={}'.format(e)

    def IsTouchMode(self):
        return bool(self._touchMode)

    def ToggleControlMode(self):
        self._touchMode = not self._touchMode
        self._SaveTouchMode()
        self._ApplyControlMode()
        # 刷新按钮旁的模式文字 + 开关贴图
        if self._touchNode is not None:
            try:
                self._touchNode.RefreshLabel()
            except Exception as e:
                print '[zec] touch refresh label error err={}'.format(e)
            try:
                self._touchNode.RefreshSprite()
            except Exception as e:
                print '[zec] touch refresh sprite error err={}'.format(e)
        state = u'触摸屏' if self._touchMode else u'准星'
        print '[zec] control mode switched to {}'.format(state)
        try:
            CF.CreateTextNotifyClient(levelId).SetLeftCornerNotify(u'[ZecHud] 操作模式: {}'.format(state))
        except Exception:
            pass
