# -*- coding: utf-8 -*-
# 一键切换「触摸屏 / 准星」操作的可拖动按钮 UI。
# 继承可拖动按钮模块（方案 A：sevenstarsDraggableButton），
# 在 Create() 里注册按钮；长按可拖动，位置跨存档保存。
from LUScripts.Public.draggableButton import DraggableButton as ScreenNode
from LUScripts.Public import draggableButton as DBTN
from LUScripts.Public import config as DB

BTN_PATH = '/touch_button'
LABEL_PATH = '/touch_button/mode_text'   # 文字作为按钮子控件，随按钮一起拖动
# 三个状态态图片子控件（都在按钮内，切换贴图让开关状态一眼可见）
IMG_PATHS = ('/touch_button/default', '/touch_button/hover', '/touch_button/pressed')
CUSTOM_KEY = 'zec_touch'   # 位置存储 key
# 位置存档版本：升级后自动清掉旧版拖出来的偏移位置，回到 JSON 默认锚点
POS_SCHEMA_KEY = 'zec_touch_pos_schema'
POS_SCHEMA_VERSION = 2
SPRITE_TOUCH = 'textures/ui/toggle_on'   # 触摸屏（开）
SPRITE_CROSSHAIR = 'textures/ui/toggle_off'  # 准星（关）


class ZecTouchScreen(ScreenNode):
    def __init__(self, namespace, name, param):
        ScreenNode.__init__(self, namespace, name, param)
        param = param or {}
        self.client = param.get('client')
        self._label = None
        self._lastText = None
        self._sprites = None
        self._defaultPos = None       # 按钮在 JSON 里的默认本地坐标（重置位置用）
        self._defaultLabelPos = None  # 文字子控件默认偏移（重置位置用）

    def Create(self):
        # 在可拖动模块应用存档位置前，先记下 JSON 默认位置，供「重置位置」用
        try:
            self._defaultPos = self.GetPosition(BTN_PATH)
        except Exception as e:
            print '[zec] touch read default pos error err={}'.format(e)
        # 文字子控件的默认偏移也记下，重置时一起归位
        try:
            self._defaultLabelPos = self.GetPosition(LABEL_PATH)
        except Exception as e:
            print '[zec] touch read default label pos error err={}'.format(e)
        # 版本迁移：旧版（文字未跟随时）拖出来的偏移位置一律清掉，回默认锚点
        # 必须放在记录默认位置之后、注册可拖动按钮之前
        self._MigratePosSchema()
        # 注册为可拖动按钮：短按=切换模式，长按拖动=改位置
        self.AddDraggableButton(BTN_PATH, self._OnToggle, CUSTOM_KEY)
        self.RefreshLabel()
        self.RefreshSprite()
        # 运行时把文字钉到按钮左侧（不依赖 JSON 锚点语义）
        self._PinLabel()
        # 诊断：打印按钮与文字的初始位置，便于确认锚点解析结果
        self._LogPositions('create')

    def _PinLabel(self):
        # 文字框 200x20，右对齐：把它的左上角放在按钮左侧 6px 处 → 文字右端贴住按钮左边
        try:
            lsize = self.GetSize(LABEL_PATH)
            width = lsize[0] if lsize else 200
            self.SetPosition(LABEL_PATH, (-width - 6.0, 8.0))
            print '[zec] touch pin label width={}'.format(width)
        except Exception as e:
            print '[zec] touch pin label error err={}'.format(e)

    def _LogPositions(self, tag):
        try:
            bpos = self.GetPosition(BTN_PATH)
        except Exception as e:
            bpos = 'err:{}'.format(e)
        try:
            lpos = self.GetPosition(LABEL_PATH)
        except Exception as e:
            lpos = 'err:{}'.format(e)
        try:
            lsize = self.GetSize(LABEL_PATH)
        except Exception as e:
            lsize = 'err:{}'.format(e)
        print '[zec] touch pos tag={} btn={} label={} label_size={}'.format(tag, bpos, lpos, lsize)

    def _MigratePosSchema(self):
        # 首次升级或版本变化时，删除旧的位置存档，避免历史拖动残留导致偏移
        try:
            ver = DBTN.GetConfigData(POS_SCHEMA_KEY, True)
            if ver == POS_SCHEMA_VERSION:
                return
            saved = DBTN.GetConfigData(CUSTOM_KEY, True)
            if isinstance(saved, dict) and BTN_PATH in saved:
                del saved[BTN_PATH]
                DBTN.SetConfigData(CUSTOM_KEY, saved, True)
                print '[zec] touch pos schema migrate: cleared old saved pos'
            DBTN.SetConfigData(POS_SCHEMA_KEY, POS_SCHEMA_VERSION, True)
        except Exception as e:
            print '[zec] touch pos schema migrate error err={}'.format(e)

    def _OnToggle(self, args):
        if self.client is not None:
            self.client.ToggleControlMode()

    def SetVisible(self, visible):
        # 显示/隐藏整个切换按钮（含跟随的文字子控件）
        try:
            ctrl = self.GetBaseUIControl(BTN_PATH)
            if ctrl is not None:
                ctrl.SetVisible(bool(visible))
        except Exception as e:
            print '[zec] touch set visible error err={}'.format(e)

    def ResetPosition(self):
        # 清掉可拖动模块保存的位置存档，并把按钮挪回 JSON 默认位置。
        # 存档 key 与 AddDraggableButton 的 customKey/path 保持一致（moveParent=False → realPath=BTN_PATH）
        try:
            saved = DBTN.GetConfigData(CUSTOM_KEY, True)
            if isinstance(saved, dict) and BTN_PATH in saved:
                del saved[BTN_PATH]
                DBTN.SetConfigData(CUSTOM_KEY, saved, True)
        except Exception as e:
            print '[zec] touch reset pos clear save error err={}'.format(e)
        if self._defaultPos is not None:
            try:
                self.SetPosition(BTN_PATH, tuple(self._defaultPos))
                print '[zec] touch reset pos to {}'.format(self._defaultPos)
            except Exception as e:
                print '[zec] touch reset pos set error err={}'.format(e)
        # 文字子控件一起归位（文字是按钮子控件，跟随按钮移动；这里把它的相对偏移也复原）
        self._PinLabel()

    def RefreshSprite(self):
        # 贴图随模式切换：触摸屏=on，准星=off（按钮三态图片一起换）
        sprite = SPRITE_TOUCH if (self.client is not None and self.client.IsTouchMode()) else SPRITE_CROSSHAIR
        if self._sprites is None:
            self._sprites = []
            for path in IMG_PATHS:
                try:
                    ctrl = self.GetBaseUIControl(path)
                    self._sprites.append(ctrl.asImage() if ctrl is not None else None)
                except Exception as e:
                    print '[zec] touch sprite get error path={} err={}'.format(path, e)
                    self._sprites.append(None)
        for img in self._sprites:
            if img is not None:
                try:
                    img.SetSprite(sprite)
                except Exception as e:
                    print '[zec] touch sprite set error err={}'.format(e)

    def RefreshLabel(self):
        # 按钮旁的小字提示当前模式：ON=触摸屏 / OFF=准星
        text = u'§7模式: §f准星'
        if self.client is not None and self.client.IsTouchMode():
            text = u'§7模式: §a触摸屏'
        if self._label is None:
            try:
                ctrl = self.GetBaseUIControl(LABEL_PATH)
                self._label = ctrl.asLabel() if ctrl is not None else None
            except Exception as e:
                print '[zec] touch label error err={}'.format(e)
                return
        if self._label is None or self._lastText == text:
            return
        try:
            self._label.SetText(text)
            self._lastText = text
        except Exception as e:
            print '[zec] touch set label error err={}'.format(e)

    def Destroy(self):
        # 基类负责撤销可拖动按钮注册（含延迟队列）
        ScreenNode.Destroy(self)
