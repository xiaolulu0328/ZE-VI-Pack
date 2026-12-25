# -*- coding: utf-8 -*-
"""HUD 设置表单界面。

思路来自官方「服务端表单」那套 JSON UI（zec_form.json 里的 ten 种元素模板 +
scroll_view 容器），但**不再经过服务端**：
表单数据由客户端系统自己拼好，PushScreen 直接弹，关闭时把数据回传给客户端系统，
由客户端系统自己写 ConfigClient 并刷新 HUD。
"""
import client.extraClientApi as clientApi

ScreenNode = clientApi.GetScreenNodeCls()
ViewBinder = clientApi.GetViewBinderCls()

# 标题控件路径与滚动列表路径，对应 zec_form.json 里的结构
TITLE_PATH = '/panel/bg/label'
SCROLL_VIEW_PATH = 'panel/bg/scroll_view/'
STACK_PANEL_PATH = '{}/stack_panel'


class ZecFormScreen(ScreenNode):
    def __init__(self, namespace, name, param):
        ScreenNode.__init__(self, namespace, name, param)
        self.mPlayerId = clientApi.GetLocalPlayerId()
        self.mLevelId = clientApi.GetLevelId()
        self.data = param.get('data', {})
        self.client = param.get('client', None)     # 客户端 System 实例
        self.form = self.data.get('form', [])       # 表单元素列表
        self.title = self.data.get('title', '')     # 表单标题
        self.boardId = self.data.get('boardId', '') # 表单唯一 Id
        self.stackPanelPath = STACK_PANEL_PATH

    def Create(self):
        # 滚动列表的实际内容路径要运行时问引擎（不同操作方式路径不同）
        try:
            content = self.GetBaseUIControl(SCROLL_VIEW_PATH).asScrollView().GetScrollViewContentPath()
            self.stackPanelPath = STACK_PANEL_PATH.format(content)
        except Exception as e:
            print '[zec] form scroll path error err={}'.format(e)
            self.stackPanelPath = STACK_PANEL_PATH.format('panel/bg/scroll_view/scroll_content/scroll_view/stack_panel')
        try:
            self.GetBaseUIControl(TITLE_PATH).asLabel().SetText(self.title)
        except Exception as e:
            print '[zec] form set title error err={}'.format(e)
        for index, element in enumerate(self.form):
            self._AddElement(element, index)
        print '[zec] form created elements={}'.format(len(self.form))

    def _Path(self, index):
        return '{}/__INDEX__{}/'.format(self.stackPanelPath, index)

    def _AddElement(self, element, index):
        # 从模板 Clone 一份再按类型填值
        typ = element.get('type')
        basePath = '{}/z_{}'.format(self.stackPanelPath, typ)
        newName = '__INDEX__{}'.format(index)
        try:
            self.Clone(basePath, self.stackPanelPath, newName)
        except Exception as e:
            print '[zec] form clone error type={} err={}'.format(typ, e)
            return
        path = self._Path(index)
        self.GetBaseUIControl(path).SetVisible(True)

        try:
            if typ == 'label':
                self.GetBaseUIControl(path + 'label').asLabel().SetText(element.get('text', ''))
            elif typ == 'image':
                self.GetBaseUIControl(path + 'image').asImage().SetSprite(element.get('path', ''))
            elif typ == 'button':
                self.GetBaseUIControl(path + 'button/button_label').asLabel().SetText(element.get('text', ''))
            elif typ == 'button_img':
                self.GetBaseUIControl(path + 'button/button_label').asLabel().SetText(element.get('text', ''))
                self.GetBaseUIControl(path + 'image').asImage().SetSprite(element.get('path', ''))
            elif typ == 'toggle':
                self.GetBaseUIControl(path + 'label').asLabel().SetText(element.get('text', ''))
                self.GetBaseUIControl(path + 'switch_toggle').asSwitchToggle().SetToggleState(bool(element.get('default', False)))
            elif typ == 'input':
                self.GetBaseUIControl(path + 'label').asLabel().SetText(element.get('text', ''))
                self.GetBaseUIControl(path + 'edit_box/centering_panel/clipper_panel/visibility_panel/place_holder_control').asLabel().SetText(element.get('holder', ''))
                self.GetBaseUIControl(path + 'edit_box').asTextEditBox().SetEditText(element.get('default', ''))
            elif typ == 'slider':
                self.GetBaseUIControl(path + 'label').asLabel().SetText(element.get('text', ''))
                start = float(element.get('start', 0))
                end = float(element.get('end', 100))
                default = float(element.get('default', start))
                ratio = 0.0 if end == start else (default - start) / (end - start)
                self.GetBaseUIControl(path + 'slider').asSlider().SetSliderValue(ratio)
            elif typ == 'progress':
                self.GetBaseUIControl(path + 'progress_bar').asProgressBar().SetValue(element.get('value', 0))
                self.GetBaseUIControl(path + 'progress_bar/filled_progress_bar').asImage().SetSpriteColor(element.get('color', (0, 0.6, 1)))
            else:
                print '[zec] form unsupported type={}'.format(typ)
        except Exception as e:
            print '[zec] form fill error type={} err={}'.format(typ, e)

    def GetFormData(self):
        # 把每个有值的元素读成 {tag 或 index: value}
        data = {}
        for index, element in enumerate(self.form):
            typ = element.get('type')
            key = element.get('tag', 'undefined')
            if key == 'undefined':
                key = index
            path = self._Path(index)
            try:
                if typ == 'toggle':
                    data[key] = self.GetBaseUIControl(path + 'switch_toggle').asSwitchToggle().GetToggleState()
                elif typ == 'input':
                    data[key] = self.GetBaseUIControl(path + 'edit_box').asTextEditBox().GetEditText()
                elif typ == 'slider':
                    ratio = self.GetBaseUIControl(path + 'slider').asSlider().GetSliderValue()
                    start = element.get('start', 0)
                    end = element.get('end', 100)
                    data[key] = start + int(round((end - start) * ratio))
            except Exception as e:
                print '[zec] form read error index={} err={}'.format(index, e)
        return data

    def _Notify(self, click):
        data = self.GetFormData()
        try:
            clientApi.PopScreen()
        except Exception as e:
            print '[zec] form pop error err={}'.format(e)
        if self.client is not None:
            try:
                self.client.OnFormResult(self.boardId, click, data)
            except Exception as e:
                print '[zec] form callback error err={}'.format(e)

    @ViewBinder.binding(ViewBinder.BF_ButtonClickUp, '#CloseButtonClick')
    def CloseButtonClick(self, args):
        # 关闭按钮 = 提交（开关是即时生效的，关窗即保存）
        self._Notify(-1)

    @ViewBinder.binding(ViewBinder.BF_ButtonClickUp, '#ButtonClick')
    def ButtonClick(self, args):
        path = args.get('ButtonPath', '')
        index = -1
        if '__INDEX__' in path:
            try:
                index = int(path.split('__INDEX__')[1].split('/')[0])
            except Exception:
                index = -1
        tag = 'undefined'
        if 0 <= index < len(self.form):
            tag = self.form[index].get('tag', 'undefined')
        self._Notify(index if tag == 'undefined' else tag)

    def Update(self):
        # 引擎每帧调用，只用来刷滑动条旁边的数值文字
        for index, element in enumerate(self.form):
            if element.get('type') != 'slider':
                continue
            try:
                path = self._Path(index)
                ratio = self.GetBaseUIControl(path + 'slider').asSlider().GetSliderValue()
                start = element.get('start', 0)
                end = element.get('end', 100)
                value = start + int(round((end - start) * ratio))
                self.GetBaseUIControl(path + 'label').asLabel().SetText(element.get('text', '').format(value=value))
            except Exception:
                pass

    def Destroy(self):
        print '[zec] form destroyed'