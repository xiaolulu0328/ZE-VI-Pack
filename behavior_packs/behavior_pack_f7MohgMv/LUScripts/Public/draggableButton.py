# -*- coding: utf-8 -*-
# 作者：7stars
# pylint: disable=no-name-in-module
import client.extraClientApi as clientApi
from mod.client.ui import draggableButton# 必须写成mod.client，否则registry不互通
ScreenNode = clientApi.GetScreenNodeCls()
CF = clientApi.GetEngineCompFactory()
PID = clientApi.GetLocalPlayerId()
BP = '/variables_button_mappings_and_controls/safezone_screen_matrix/inner_matrix/safezone_screen_panel/root_screen_panel'
ConfigComp = CF.CreateConfigClient(clientApi.GetLevelId())
GetConfigData, SetConfigData = ConfigComp.GetConfigData, ConfigComp.SetConfigData

def GetNearestPos(posList, pos):
    return min(posList, key=lambda x: (x[0]-pos[0])**2+(x[1]-pos[1])**2)

def GetBoxFromRect(rect):# 将矩形从(x, y, w, h)转换为(x1, y1, x2, y2)
    return (rect[0], rect[1], rect[0]+rect[2], rect[1]+rect[3])

class DraggableButton(ScreenNode):
    def __init__(self, namespace, name, param):
        ScreenNode.__init__(self, namespace, name, param)
        self._client = clientApi.GetSystem('sevenstarsDraggableButton', 'DraggableButtonClient')
    # 获取保存的按钮位置，可重写以对接自己的获取方式
    # customKey str 存储按钮位置的统一key，建议设为mod名字
    # path      str 按钮路径，如果继承了base_screen需要加上BP
    def GetSavedButtonPos(self, customKey, path):
        return GetConfigData(customKey, True).get(path)
    # 设置保存的按钮位置，可重写以对接自己的保存方式
    # customKey str   存储按钮位置的统一key，建议设为mod名字
    # path      str   按钮路径，如果继承了base_screen需要加上BP
    # pos       tuple 控件位置，是相对于父控件的位置
    def SetSavedButtonPos(self, customKey, path, pos):
        savedPos = GetConfigData(customKey, True)
        savedPos[path] = pos
        SetConfigData(customKey, savedPos, True)
    # 注册可拖动按钮
    # path        str      按钮路径，如果继承了base_screen需要加上BP
    # callBack    function 按钮弹起后触发的方法（不包括移动按钮后的弹起）
    # customKey   str      存储按钮位置的统一key，建议设为mod名字
    # moveParent bool     是否同时移动按钮的父控件，默认为False
    def AddDraggableButton(self, path, callBack, customKey, moveParent=False):
        self._client._AddDraggableButton(self, path, callBack, customKey, moveParent)
    # 子类重写Destroy时须先调用本方法移除已销毁节点
    def Destroy(self):
        client = self._client
        entryKeys = [entryKey for entryKey, ui in client._draggableUiNodes.iteritems() if ui is self]
        for entryKey in entryKeys:
            del client._draggableUiNodes[entryKey]
            del client._draggableWidgets[entryKey]
        client._delayFunc[:] = [pair for pair in client._delayFunc if pair[1] not in entryKeys]

class DraggableButtonClient(clientApi.GetClientSystemCls()):
    _version = 3# 版本更新为原地换类，不重跑__init__，后续新增实例属性须在方法内getattr兜底或接管处补setattr
    def __init__(self, namespace, systemName):
        super(DraggableButtonClient, self).__init__(namespace, systemName)
        EN, ESN = clientApi.GetEngineNamespace(), clientApi.GetEngineSystemName()
        self.ListenForEvent(EN, ESN, 'ScreenSizeChangedClientEvent', self, self._OnScreenSizeChanged)
        self.ListenForEvent(EN, ESN, 'HudButtonChangedClientEvent', self, self._OnScreenSizeChangedAfter)
        self.ListenForEvent(EN, ESN, 'OnGroundClientEvent', self, self._OnPlayerStateChanged)
        self.ListenForEvent(EN, ESN, 'StartRidingClientEvent', self, self._OnPlayerStateChanged)
        self.ListenForEvent(EN, ESN, 'EntityStopRidingEvent', self, self._OnPlayerStateChanged)
        self._moveTimer = 0          # 用于按钮长按计时
        self._tempPos = ()           # 按钮按下时的位置
        self._tempOffset = ()        # 按下位置相对于按钮左上角位置
        self._lastPos = ()           # 拖动时上一帧的位置
        self._delayFunc = []         # 延迟一帧执行的函数
        self._draggableWidgets = {}  # 保存可拖动按钮和对应的customKey
        self._draggableUiNodes = {}  # 保存可拖动按钮所在的UI节点
        self._originCollisionBox = []# 可见的原生按钮区域
        self._collisionBox = []      # 正在拖动的按钮以外的已扩展区域

    def _AddDraggableButton(self, ui, path, callBack, customKey, moveParent):
        realPath = path.rpartition('/')[0] if moveParent else path
        # 不同模组的UI树可能存在相同控件路径，注册键须带节点id避免互相覆盖
        entryKey = (id(ui), realPath)
        self._draggableWidgets[entryKey] = customKey
        self._draggableUiNodes[entryKey] = ui
        if len(self._draggableUiNodes)==1:
            self._InitOriginCollisionBox()
        savedPos = ui.GetSavedButtonPos(customKey, realPath)
        if savedPos:
            ui.SetPosition(realPath, tuple(savedPos))
            self._delayFunc += ((self._InitCollisionBox, entryKey), (self._CorrectButtonPos, entryKey))
        def ButtonHandler(args):
            touchEvent = args['TouchEvent']
            # 鼠标按下后，若移出按钮，只有一次回调，所以当拖动区域大于按钮区域，拖动可能会不顺畅
            if touchEvent in (0, 3):# TouchUp、TouchCancel
                self._lastPos = ()
                if self._moveTimer>0 or ui.GetGlobalPosition(realPath)==self._tempPos:
                    self._moveTimer = 0
                    callBack(args)
                else:
                    self._CorrectPosAndSave(entryKey)
            elif touchEvent==1:# TouchDown
                self._moveTimer = 30  # 长按1秒后触发拖动
                self._tempPos = ui.GetGlobalPosition(realPath)
                self._tempOffset = (args['TouchPosX']-self._tempPos[0], args['TouchPosY']-self._tempPos[1])
                self._lastPos = self._tempPos
                self._InitOriginCollisionBox()
                self._InitCollisionBox(entryKey)
            elif touchEvent==4 and self._moveTimer==0:# TouchMove
                self._CorrectButtonPos(entryKey, (args['TouchPosX']-self._tempOffset[0], args['TouchPosY']-self._tempOffset[1]))
            elif touchEvent==6 and self._moveTimer>0:# TouchMoveOut
                self._moveTimer = 32767
        ui.AddTouchEventHandler(path, ButtonHandler, {'isSwallow': True})

    def _InitOriginCollisionBox(self):
        self._originCollisionBox, b = [], 'binding.area.move_'# 简写b防止变量名太长导致行太长
        areas = draggableButton._getAvoidAreas()
        # 补齐ascend按钮和方向键外圈边距
        if b+'left' in areas:# 方向键模式
            # 合并盒已覆盖四个方向键，从areas移除避免重复入盒
            areas = [area for area in areas if not area[:18]==b]+['binding.area.ascend']
            # 方向键外面有一圈15像素不可触控，合并成外扩盒
            left, up, right, down = map(clientApi.GetOriginAreaOffset, (b+'left', b+'up', b+'right', b+'down'))
            self._originCollisionBox.append((-15+left[0], -15+up[1], 15+right[2], 15+down[3]))
        self._originCollisionBox += (off for off in map(clientApi.GetOriginAreaOffset, areas) if off!=(.0, .0, .0, .0))
        # 添加网易控件
        uiNodeList = draggableButton.DraggableButton._drag_button_registry
        if uiNodeList:
            for entryType, screenOrUiDef, controlPath in uiNodeList[0]._drag_avoid_list:
                avoidRect = None
                if entryType=='control':
                    avoidRect = draggableButton._getRectFromControl(screenOrUiDef, controlPath)
                elif entryType=='ui':
                    avoidUi = clientApi.GetUI(screenOrUiDef)
                    avoidRect = draggableButton._getRectFromControlObj(avoidUi.GetBaseUIControl(controlPath)) if avoidUi else None
                if avoidRect:
                    self._originCollisionBox.append(GetBoxFromRect(avoidRect))
        self._originCollisionBox += (GetBoxFromRect(panelRect)
            for uiNode in uiNodeList
            for panelRect in (draggableButton._getRectFromControlObj(getattr(uiNode, '_drag_panel', None)),)
            if panelRect)# 第二个for是用来避免if重复求值
        # 添加安全区
        offset, size = self._GetSafeArea(next(self._draggableUiNodes.itervalues()))
        self._originCollisionBox += (
        (-32768, -32768, 32767, offset[1]),
        (-32768, -32768, offset[0], 32767),
        (-32768, offset[1]+size[1], 32767, 32767),
        (offset[0]+size[0], -32768, 32767, 32767))

    def _InitCollisionBox(self, entryKey):
        size = self._draggableUiNodes[entryKey].GetSize(entryKey[1])
        if not size:
            return
        halfW, halfH = size[0]/2, size[1]/2
        collisionBox = [GetBoxFromRect(ui.GetGlobalPosition(path)+otherSize)
            for (nodeId, path), ui in self._draggableUiNodes.iteritems()
            if (nodeId, path)!=entryKey
            for otherSize in (ui.GetSize(path),)
            if otherSize and otherSize!=(0, 0)]
        self._collisionBox = tuple((c[0]-halfW, c[1]-halfH, c[2]+halfW, c[3]+halfH)for c in collisionBox+self._originCollisionBox)

    def _GetSafeArea(self, ui):
        saved = ui.screen_name, ui.component_path
        ui.screen_name, ui.component_path = 'hud.hud_screen', BP
        posAndSize = ui.GetGlobalPosition(''), ui.GetSize('')
        ui.screen_name, ui.component_path = saved
        return posAndSize

    def _IsColliding(self, x, y):
        return any(c[0]<x<c[2]and c[1]<y<c[3]for c in self._collisionBox)

    def _CorrectButtonPos(self, entryKey, pos=None):
        ui = self._draggableUiNodes[entryKey]
        if not pos: pos = ui.GetGlobalPosition(entryKey[1])
        size = ui.GetSize(entryKey[1])
        halfW, halfH = size[0]/2, size[1]/2
        # 将pos变换到按钮中心点
        pos = (pos[0]+halfW, pos[1]+halfH)
        # 如果新位置和其他按钮碰撞
        colliding = self._IsColliding(pos[0], pos[1])
        if colliding:
            if self._lastPos:# 获取两帧之间的碰撞点
                pos = self._GetCollisionPos((self._lastPos[0]+halfW, self._lastPos[1]+halfH), pos)
                if len(pos)==4:# 如果有碰撞点，则获取碰撞点和投影点的碰撞点
                    pos = self._GetCollisionPos(pos[:2], pos[2:])[:2]
            else:# 如果没有上次位置，就从四个方向，选一个最短的非碰撞区域移动过去
                safePos, safeSize = self._GetSafeArea(ui)
                safeArea = (safePos[0]+halfW, safePos[1]+halfH, safePos[0]+safeSize[0]-halfW, safePos[1]+safeSize[1]-halfH)
                # 将终点位置规范到安全区内
                pos = tuple(min(max(pos[n], safeArea[n]), safeArea[n+2])for n in(0, 1))
                # 获取从四个方向挪过来的碰撞点，并过滤掉有碰撞的起点
                posList = tuple(self._GetCollisionPos(p, pos)for p in((safeArea[0], pos[1]),
                    (pos[0], safeArea[1]), (safeArea[2], pos[1]), (pos[0], safeArea[3]))
                    if not self._IsColliding(*p))
                if posList: pos = GetNearestPos(posList, pos)
            # 由于某种原因，可能是浮点数误差，有时候计算结果依然会有碰撞，需要再次检测
            colliding = self._IsColliding(pos[0], pos[1])
        if not colliding:
            # 将pos变换回按钮左上角
            self._lastPos = (pos[0]-halfW, pos[1]-halfH)
            ui.SetGlobalPosition(entryKey[1], self._lastPos)
        return ui.GetPosition(entryKey[1])

    # 获取从pos到newPos的碰撞点和投影点，没有碰撞点则返回终点
    def _GetCollisionPos(self, pos, newPos):
        x1, y1 = pos
        x2, y2 = newPos
        det1 = x1*y2-y1*x2
        collisionPos = []
        xMin, xMax, yMin, yMax = min(x1, x2), max(x1, x2), min(y1, y2), max(y1, y2)
        for x3, y3, x4, y4 in self._collisionBox:
            # 剔除不可能发生碰撞的矩形
            if(x2<x1 and x3>=x1)or(x2>x1 and x4<=x1)or(y2<y1 and y3>=y1)or(y2>y1 and y4<=y1): continue
            # 遍历矩形的四个边的两个端点和目标点在边上的投影点
            for x5, y5, x6, y6, px, py in((x3,y3,x4,y3,x2,y3),(x3,y3,x3,y4,x3,y2),(x3,y4,x4,y4,x2,y4),(x4,y3,x4,y4,x4,y2)):
                # 使用公式计算两直线交点
                divisor = (x1-x2)*(y5-y6)-(y1-y2)*(x5-x6)
                # 除数为0说明平行或反向所以没有交点
                if not divisor: continue
                det2 = x5*y6-y5*x6
                x7 = (det1*(x5-x6)-(x1-x2)*det2)/divisor
                y7 = (det1*(y5-y6)-(y1-y2)*det2)/divisor
                # 碰撞点必须在线段上，且必须在矩形上，且不能在其他矩形内部，且单向移动时不能在端点上
                if xMin-1e-6<x7<xMax+1e-6 and yMin-1e-6<y7<yMax+1e-6\
                and x3-1e-6<x7<x4+1e-6 and y3-1e-6<y7<y4+1e-6\
                and(not any(e[0]+1e-6<x7<e[2]-1e-6 and e[1]+1e-6<y7<e[3]-1e-6 for e in self._collisionBox))\
                and(((x5!=x7 or y5!=y7)and(x6!=x7 or y6!=y7))or(x2!=x1 and y2!=y1)):
                    collisionPos.append((x7, y7, px, py))
        return GetNearestPos(collisionPos, newPos)if collisionPos else newPos

    def _CorrectPosAndSave(self, entryKey, fromSaved=False):
        ui = self._draggableUiNodes[entryKey]
        if not ui.GetSize(entryKey[1]):
            return# 节点已移除时GetSize返回None，直接返回防止Updata报错
        #事件纠正以保存位置为基准：重建后的当前实际位置可能是引擎回填的临时值，按它纠正并存档会使漂移逐次累积
        #存档是相对父控件的本地坐标，不能直接当全局坐标传给_CorrectButtonPos（手机端父控件有全局偏移，
        #会被SetGlobalPosition换算回本地时减掉，导致每次落地向左漂移该偏移量），须先SetPosition还原成实际位置再纠正
        if fromSaved:
            savedPos = ui.GetSavedButtonPos(self._draggableWidgets[entryKey], entryKey[1])
            if savedPos:
                ui.SetPosition(entryKey[1], tuple(savedPos))
        ui.SetSavedButtonPos(self._draggableWidgets[entryKey], entryKey[1], self._CorrectButtonPos(entryKey))

    def _OnScreenSizeChanged(self, args):
        self._delayFunc.append((self._OnScreenSizeChangedAfter, args))

    def _OnScreenSizeChangedAfter(self, args):
        if not self._draggableUiNodes:
            return
        self._lastPos = ()
        self._InitOriginCollisionBox()
        for entryKey in self._draggableWidgets:
            self._InitCollisionBox(entryKey)
            #按住按钮期间以当前位置为基准，避免与拖动中的位置打架
            self._CorrectPosAndSave(entryKey, not self._moveTimer)

    def _OnPlayerStateChanged(self, args):
        if (args.get('id') or args.get('actorId'))!=PID: return
        self._delayFunc.append((self._OnScreenSizeChangedAfter, args))

    def Updata(self):
        for func, arg in self._delayFunc:
            func(arg)
        del self._delayFunc[:]
        if 0<self._moveTimer<32767:
            self._moveTimer -= 1
            if self._moveTimer==0:
                CF.CreateDevice(PID).SetDeviceVibrate(20)
                try:
                    clientApi.GetSystem('Minecraft', 'pet')._ShowPetToast('松开手指完成按钮位置调整')
                except:
                    CF.CreateGame(PID).SetTipMessage('你正在拖动按钮')

# 旧版副本可能已经被其他模组加载，需要更新为本副本新版
system = clientApi.GetSystem('sevenstarsDraggableButton', 'DraggableButtonClient')
if system and getattr(system, '_version', 0)<DraggableButtonClient._version:
    system.__class__ = DraggableButtonClient