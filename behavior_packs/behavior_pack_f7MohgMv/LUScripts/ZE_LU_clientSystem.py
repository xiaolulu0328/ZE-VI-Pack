# -*- coding: utf-8 -*-
import client.extraClientApi as clientApi
from LUScripts.Public import config as DB
from LUScripts.Client.context import CF, PID, levelId, CPS_WINDOW
from LUScripts.Client.core import CoreMixin
from LUScripts.Client.hud import HudMixin
from LUScripts.Client.touch import TouchMixin
from LUScripts.Client.form import FormMixin
from LUScripts.Client.ping import PingMixin
from LUScripts.Client.cps import CpsMixin

eventList = []
def Listen(funcOrStr=None, EN=clientApi.GetEngineNamespace(), ESN=clientApi.GetEngineSystemName(), priority=0):
    def binder(func):
        eventList.append((EN, ESN, funcOrStr if isinstance(funcOrStr, str)else func.__name__, func, priority))
        return func
    return binder(funcOrStr)if callable(funcOrStr)else binder

banblock = ["minecraft:chest","minecraft:trapped_chest",
             "minecraft:ender_chest","minecraft:barrel",
             "minecraft:hopper",
             "minecraft:dispenser","minecraft:dropper",
             "minecraft:furnace","minecraft:blast_furnace",
             "minecraft:smoker","minecraft:anvil",
             "minecraft:smithing_table"]

class ZE_LU_clientSystem(CoreMixin, HudMixin, TouchMixin, FormMixin, PingMixin, CpsMixin, clientApi.GetClientSystemCls()):
    def __init__(self, namespace, systemName):
        print ZE_LU_clientSystem,'clientsyslu'
        super(ZE_LU_clientSystem, self).__init__(namespace, systemName)
        for EN, ESN, eventName, callback, priority in eventList:
            self.ListenForEvent(EN, ESN, eventName, self, callback, priority)

        self.inf = False

        # ===== HUD：FPS / CPS / Ping =====
        self._hudNode = None                     # ZecHudScreen 实例
        self._pingTimer = None
        self._leftClicks = []                    # 左键点击时间戳列表
        self._rightClicks = []                   # 右键点击时间戳列表
        self._pingMs = -1                        # 最近一次测得的往返延迟（毫秒）
        self._pingSentAt = 0.0                   # 上一次发包的本地时间
        self._pingTries = 0                      # 发包次数（诊断用）
        self._pingBacks = 0                      # 回包次数（诊断用）
        self._formNode = None                    # ZecFormScreen 实例（HUD 设置表单）
        self._formOpen = False
        self._baseTopUI = None                   # 主界面（无弹窗）时的栈顶 UI 名基准，用于 H 键拦截
        # ===== 一键切换 触摸屏 / 准星 操作（可拖动按钮）=====
        self._touchNode = None                   # ZecTouchScreen 实例
        self._touchMode = DB.TOUCH_MODE_DEFAULT  # True=触摸屏(mode 0)，False=准星(mode 1)
        self._flags = {
            'fps': DB.HUD_DEFAULT_FPS,
            'cps': DB.HUD_DEFAULT_CPS,
            'ping': DB.HUD_DEFAULT_PING,
            'gear': True,   # 左下角齿轮按钮开关（只影响按钮显隐，不影响 /zec gui）
            'touchVisible': DB.TOUCH_VISIBLE_DEFAULT,  # 一键切换按钮显隐
        }
    # modMain.py 里服务端注册名是 'ZE_LU_serverSystem'（不是模板的 'ServerSystem'），
    # 填错会导致 NotifyToClient('ServerEvent', ...) 永远收不到，整个双端通信静默失效。
    @Listen('ServerEvent', DB.ModName, 'ZE_LU_serverSystem')
    def OnGetServerEvent(self, args):
        getattr(self, args['funcName'])(*args.get('args', ()), **args.get('kwargs', {}))
    @Listen('UiInitFinished')
    def UiInitFinished(self, args):
        for i in banblock:
            clientApi.GetEngineCompFactory().CreateBlockUseEventWhiteList(clientApi.GetLevelId()).AddBlockItemListenForUseEvent("{}:0".format(i))
        self._InitHud()
        self._InitForm()
        self._InitTouch()

        comp = clientApi.GetEngineCompFactory().CreateTextNotifyClient(levelId)
        comp.SetLeftCornerNotify("[ZecHud] 使用/zec gui或点击按钮打开表单")
        if clientApi.GetPlatform() == 0:
            comp.SetLeftCornerNotify("[ZecHud] PC端可使用H键打开表单")
        comp.SetLeftCornerNotify("[ZecHud] Mod by 玩游戏的小陆陆")

    @Listen("ZecMusicEvent")
    def ZecMusicEvent(self, args):
        print 'music'
        clientApi.GetEngineCompFactory().CreateBlockInfo(levelId).SetBlockRenderDistance(160)
        clientApi.GetEngineCompFactory().CreateCustomAudio(levelId).PlayCustomMusic(str(args['args'][1]['value']), (1,1,1), 1, 1, False, PID)

    @Listen('ClientBlockUseEvent')
    def ClientBlockUseEvent(self, args):
        args['cancel'] = True

    @Listen('TapBeforeClientEvent')
    @Listen('LeftClickBeforeClientEvent')
    def LeftClickBeforeClientEvent(self, args):
        # 触摸屏（TapBefore）也计 CPS：Tap 事件只在移动端/F11 触发，
        # 与 PC 左键事件互斥，直接都塞左键桶
        self._PushClick(self._leftClicks)
        comp = clientApi.GetEngineCompFactory().CreatePlayerView(PID)
        persp = comp.GetPerspective()
        if persp != 0:
            args['cancel'] = True
            CF.CreateTextNotifyClient(levelId).SetLeftCornerNotify("§c第三人称攻击已禁用")

    @Listen('OnKeyPressInGame')   # PC 端按键事件：key 为 str 键码（KeyBoardType 枚举），isDown '1'/'0'
    def OnKeyPressInGame(self, args):
        # PC 端按 H 键（KEY_H = 72）打开设置表单；仅按下沿触发，弹起忽略
        if str(args.get('key')) != '72' or str(args.get('isDown')) != '1':
            return
        # 只在游戏主界面（没有打开任何界面）时响应：
        # 聊天(chat_screen/netease_chat)、背包、箱子、暂停等界面的 screenName 都不是 hud_screen
        screenName = str(args.get('screenName') or '')
        if screenName not in ('hud_screen', ''):
            return
        # 通过 PushScreen 打开的界面（包括本 mod 的设置表单）还在栈上时不重复打开
        try:
            if clientApi.GetTopScreen() is not None:
                return
        except Exception:
            pass
        # 原生界面兜底：记录第一次在主界面按 H 时的栈顶 UI 名作为基准，
        # 之后栈顶变了（打开了背包/箱子/暂停等）就不触发
        try:
            topUI = clientApi.GetTopUI() or ''
            if self._baseTopUI is None:
                self._baseTopUI = topUI
            elif topUI != self._baseTopUI:
                return
        except Exception:
            pass
        # 能走到这里说明当前栈是空的，同步一次状态，避免 _formOpen 残留
        self._formOpen = False
        self.OpenHudForm()

    @Listen('LeftClickBeforeClientEvent')
    def LeftClickDownEvent(self, args):
        # CPS 按按下沿计（Before 事件在按下瞬间触发；Release 要等松手才算）
        self._PushClick(self._leftClicks)

    @Listen('RightClickBeforeClientEvent')
    def RightClickDownEvent(self, args):
        self._PushClick(self._rightClicks)

    def Destroy(self):
        if self._pingTimer is not None:
            try:
                CF.CreateGame(levelId).CancelTimer(self._pingTimer)
            except Exception as e:
                print '[zec] hud cancel timer error err={}'.format(e)
            self._pingTimer = None
        self._hudNode = None
        self._formNode = None
        self._formOpen = False
        self._baseTopUI = None
        self._touchNode = None
