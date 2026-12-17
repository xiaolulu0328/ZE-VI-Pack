# -*- coding: utf-8 -*-
from common.mod import Mod
from LUScripts.Public.config import ModName
import server.extraServerApi as serverApi
import client.extraClientApi as clientApi
@Mod.Binding(name = ModName, version ='0.0.1')
class Main(object):
    @Mod.InitServer()
    def ServerInit(self):
        serverApi.RegisterSystem(ModName, 'ZE_LU_serverSystem', ModName+'.ZE_LU_serverSystem.ZE_LU_serverSystem')
    @Mod.DestroyServer()
    def ServerDestroy(self):
        pass
    @Mod.InitClient()
    def ClientInit(self):
        clientApi.RegisterSystem(ModName, 'ZE_LU_clientSystem', ModName+'.ZE_LU_clientSystem.ZE_LU_clientSystem')
        # 可拖动按钮模块（方案 A：沿用官方命名，多模组共享实例互相避让）
        if not clientApi.GetSystem('sevenstarsDraggableButton', 'DraggableButtonClient'):
            clientApi.RegisterSystem('sevenstarsDraggableButton', 'DraggableButtonClient',
                                     ModName + '.Public.draggableButton.DraggableButtonClient')
    @Mod.DestroyClient()
    def ClientDestroy(self):
        pass
