# -*- coding: utf-8 -*-
import client.extraClientApi as clientApi
import config as DB
CF = clientApi.GetEngineCompFactory()
PID = clientApi.GetLocalPlayerId()
levelId = clientApi.GetLevelId()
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

# CPS 统计窗口（秒）：只统计最近 1 秒内的点击次数
CPS_WINDOW = 1.0

class ZE_LU_clientSystem(clientApi.GetClientSystemCls()):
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
    def CallServer(self, funcName, *args, **kwargs):
        self.NotifyToServer('ClientEvent', DB.CreateEventData(funcName, args, kwargs))
    def CallClient(self, playerId, funcName, *args, **kwargs):
        if playerId==PID:return getattr(self, funcName)(*args, **kwargs)
        self.CallServer('CallClient', playerId, funcName, *args, **kwargs)
    def CallAllClient(self, funcName, *args, **kwargs):
        self.CallServer('CallAllClient', funcName, *args, **kwargs)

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

    def config(self, args):
        print args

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

    def _SchedulePing(self):
        # 用 AddTimer 自调度，而不是 AddRepeatedTimer：客户端侧的循环定时器在不同版本
        # 行为不一致，而 AddTimer 是官方 fpsClientSystem / ClientSystem 明确在用的写法
        try:
            self._pingTimer = CF.CreateGame(levelId).AddTimer(DB.HUD_PING_INTERVAL, self._PingTick)
        except Exception as e:
            self._pingTimer = None
            print '[zec] hud ping schedule error err={}'.format(e)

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

    def ToggleHudFlag(self, key):
        # 切换单个开关，落盘并立刻刷新 HUD（保留给程序化调用）
        if key not in ('fps', 'cps', 'ping'):
            return
        self._flags[key] = not bool(self._flags.get(key, True))
        self._SaveHudFlags()
        self._ApplyFlagsToNodes()
        print '[zec] hud flag {} = {}'.format(key, self._flags[key])

    # ---------- CPS ----------
    def _Now(self):
        # 客户端没有 time 模块的时代也能用，但本项目容器里 time 可用
        import time
        return time.time()

    def _PushClick(self, bucket):
        now = self._Now()
        bucket.append(now)
        # 顺手裁掉窗口外的旧记录，避免列表无限增长
        limit = now - CPS_WINDOW
        while bucket and bucket[0] < limit:
            bucket.pop(0)

    def _CountClicks(self, bucket):
        now = self._Now()
        limit = now - CPS_WINDOW
        while bucket and bucket[0] < limit:
            bucket.pop(0)
        return len(bucket)

    @Listen('LeftClickBeforeClientEvent')
    def LeftClickDownEvent(self, args):
        # CPS 按按下沿计（Before 事件在按下瞬间触发；Release 要等松手才算）
        self._PushClick(self._leftClicks)

    @Listen('RightClickBeforeClientEvent')
    def RightClickDownEvent(self, args):
        self._PushClick(self._rightClicks)

    def GetCps(self):
        return self._CountClicks(self._leftClicks), self._CountClicks(self._rightClicks)

    # ---------- Ping ----------
    def _PingTick(self):
        # 先排下一次再发包：即使发包抛异常，测速也不会永久停摆
        self._SchedulePing()
        if not self._flags.get('ping', True):
            return
        self._pingSentAt = self._Now()
        self._pingTries += 1
        # print '[zec] ping send tries={} backs={} ms={}'.format(self._pingTries, self._pingBacks, self._pingMs)
        try:
            # 借现有 ClientEvent/ServerEvent 总线：服务端 ZecPingPong 原样回送时间戳
            self.CallServer('ZecPingPong', {'t': self._pingSentAt})
        except Exception as e:
            print '[zec] ping send error err={}'.format(e)

    def ZecPingBack(self, data):
        # 服务端回包：算出往返时间
        self._pingBacks += 1
        # print '[zec] ping back backs={} data={}'.format(self._pingBacks, data)
        try:
            sentAt = float(data.get('t', 0))
        except Exception:
            return
        if sentAt <= 0:
            return
        rtt = (self._Now() - sentAt) * 1000.0
        if rtt < 0 or rtt > 60000:
            return
        # 简单滑动平均，避免数字乱跳
        if self._pingMs < 0:
            self._pingMs = rtt
        else:
            self._pingMs = self._pingMs * 0.7 + rtt * 0.3

    def GetPingMs(self):
        return self._pingMs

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
