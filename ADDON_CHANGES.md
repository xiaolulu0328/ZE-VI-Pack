# ZE 生化大逃杀 Addon 变更说明

**对比基线**：`7dd239453d1f417099024c8d682fb0bb`（世界名 `ZE生化大逃杀17开发测试(1)`）
**当前版本**：`8d6ebf5a561c4d6faa34b53569e80fff`（世界名 `ZE生化大逃杀13旧版：长征2`）

> 「旧 / 基线」= 前者，「新 / 当前」= 后者。两个工程是不同的世界存档，**不要按世界名里的版本号判断新旧**，方向以本文定义为准。

---

## 0. 一句话总结

这一版把原来**五个各自为政的脚本包**（LUScripts + FPSRenderScript + ZecHudScript + ZeProjectileScript + gvlccCustomProjectile）**合并成一个 LUScripts 包**：服务端脚本 243 → 2350 行，新增**管理员云端名单、ZEID 匿名编号、全服封禁、全服广播、HUD（FPS/CPS/Ping）、触摸模式切换、客户端自绘设置表单**；指令函数层从 `command_block_minecart + 临时计分板` 的旧触发器模型整体**重构成命名假玩家计分板**，并完成 **1.21 引擎语法迁移**。

代价集中在三处：① `functions/MapSelect/` 整目录被删，却留下 **12 处活引用**（其中 2 处还是这一版才启用的），关卡演出因此悬空；② 战斗侧连掉两块 —— **`main_weapon` 双武器机制删除 + 经验瓶子弹判伤脚本未迁移**，人类整局只剩一把不造成伤害的经验瓶；③ **天气系统实际失效**：`storm` 的唯一写入点随 `MapSelect` 消失，所有暴风雪/暴风雨档位成死代码（神器文本已同步简化，说明作者知道）。另外旧封禁记录不再被读取。

---

## 1. 变更规模

| 维度 | 基线 | 当前 | 说明 |
| --- | --- | --- | --- |
| 文件总数（不含 `db/`、`*.pyc`） | 478 | 435 | 新增 16 / 删除 59 / 修改 99 / 未变 320 |
| `.py` 脚本 | 31 个 · 2045 行 | 9 个 · 3724 行 | 文件数砍掉 2/3，代码量翻倍，全挤进 LUScripts |
| `.mcfunction` | 116 个 · 4911 行 | 94 个 · 2070 行 | 删除 22 个（其中 `MapSelect/` 整目录 21 个），修改 79 个 |
| `ui/*.json` | 6 个 · 1310 行 | 6 个 · 2940 行 | 4 个旧界面删除，4 个新界面加入 |
| 服务端方法数 | ~20 | 96 | 见 §4 |
| 客户端方法数 | 9 | 43 | 见 §5 |

---

## 2. 工程与打包层

### 2.1 清单文件

| 项目 | 基线 | 当前 |
| --- | --- | --- |
| 清单文件名 | `pack_manifest.json`（530 B） | `manifest.json`（454 B） |
| 行为包 header uuid | `2b0aa171-da74-4bba-868e-4556cc1eda1f` | `7a5a107a-f525-443b-ae4c-4250c57053a3` |
| 行为包 module uuid | `70f80d54-…` | `8cf46771-c822-4765-8668-825723c1c82e` |
| 资源包 header uuid | `947f5cdb-…` | `d28ca4f2-583a-47f5-802e-8d4b29f5859a` |
| 资源包 module uuid | `246db82d-…` | `068a4be0-d322-476a-bf4a-87d138a113bb` |
| 版本号 | `0.0.1` | `0.0.2` |
| `min_engine_version` | `1.18.0` | **`1.21.0`** |
| `format_version` | 1 | 2 |
| 描述 | 「谦让之竞技梦想制作」 | 空 |
| `modMain.py` 的 `@Mod.Binding(version=…)` | `0.0.1` | `0.0.1`（**未跟清单一起升到 0.0.2**，暂未观察到此不一致的影响） |

`world_behavior_packs.json` / `world_resource_packs.json` 已同步换成新 `pack_id` + `0.0.2`。**两包 UUID 全换**：老存档里旧包仍在，升级时会出现新旧包并存，需要先移除旧包。

### 2.2 编辑器 / 工作区元数据

- `studio.json`：`EditVersion` 3.7.0.261205 → 3.10.0.473838；`Account` 空 → `mshcm0328@163.com`；`UserName` → `玩游戏的小陆陆`；`EditName` `ZE生化大逃杀17-2` → `ZE生化大逃杀VI Pack`；`CodeEnable` false → **true**；`StudioPort` 9681 → 9415。
- `work.mcscfg`：**测试世界规则从全关改为全开** —— `TestDaylightCycle` / `TestMobSpawn` / `TestMobGriefing` / `TestEntitiesDropLoot` / `TestWeatherCycle` 全部 false → true，`TestRandomTickSpeed` 0 → 1，新增 `TestRenderEngine: 0`。本地测试的手感会和线上不同，调试时注意。
- `level.dat` / `level.dat_old`：二进制变更，2995 B → 4631 B。
- `.mcdev.json`：17 行精简格式 → 61 行完整格式，新增 `experiment_options`（5 项全 false）、`auto_hot_reload_ui/shader/materials/particles`、`mcp_server_config`(`localhost:19133`)、`window_style`、`skin_info`、`debug_options`、`mcdev_tools.game_debugger`；旧的 `game_executable_path` 字段消失。
- `.mcs/settings.json`：`ShortItemSettings` 从指向**不存在的** `resource_pack_FpsLu` 改为 `resource_pack_o0zdVKIg` 的 `ui`/`models`/`textures` + `behavior_pack_f7MohgMv\Presets`。
- `db/presets.json`：42 行的 ZecHud UI 预设实例数组 → `[]`。
- `Presets/ZecHud.preset`：`objId` 变化、`preLoad`/`previewEnable` true → false、`uiNodeScreen` `zechudfast.main` → `"."`，但 `uiNodeModulePath` 仍指向**已删除**的 `ZecHudScript\uiScript\NeteaseScreenNode`（见 §11 P2）。

---

## 3. 脚本架构重构

### 3.1 五个包 → 一个包

| 包 | 基线内容 | 当前状态 |
| --- | --- | --- |
| `LUScripts` | 5 文件 378 行 | **唯一保留**，8 个源码文件 3724 行 |
| `FPSRenderScript` | FPS 显示（6 文件，含 `moveableButton.py` 11 978 B） | 删除 → `ZecHudUi.py`（客户端 `GetFps()` 直取，旧的 FPS 服务端半截无对应实现） |
| `ZecHudScript` | 引擎原生「服务端表单」三件套 + 可拖动按钮（7 文件，`ServerFormServerSystem.py` 13 858 B） | 删除 → 客户端自绘：`zec_form` + `ZecFormUi.py`；入口改 gear 按钮 / `H` 键 / `/zec gui` |
| `ZeProjectileScript` | 经验瓶子弹命中判定（Bresenham 直线穿点 + `AddEntityTickEventWhiteList('minecraft:xp_bottle')`） | 删除 → **无对应实现**（见 §9.9） |
| `gvlccCustomProjectile` | `gvlcc:main_weapon` 使用音效 + `main_weapon_lianshe` 连射接口 | 删除 → **无对应实现**（物品侧 `custom_item_type: projectile_item` 声明仍在 json，无需脚本） |

两份 `moveableButton.py`（11 978 B / 11 959 B，几乎同源）**合并**为 `LUScripts/draggableButton.py`，框架内部 `_version = 3`，并在文件末尾用 `system.__class__ = DraggableButtonClient` 做旧副本热替换。

### 3.2 系统注册名与通信命名空间

```python
# 旧 (modMain.py)
serverApi.RegisterSystem(ModName, 'ServerSystem', ModName + '.ZE_LU_serverSystem.ServerSystem')
clientApi.RegisterSystem(ModName, 'ClientSystem', ModName + '.ZE_LU_clientSystem.ClientSystem')

# 新
serverApi.RegisterSystem(ModName, 'ZE_LU_serverSystem', ModName + '.ZE_LU_serverSystem.ZE_LU_serverSystem')
clientApi.RegisterSystem(ModName, 'ZE_LU_clientSystem', ModName + '.ZE_LU_clientSystem.ZE_LU_clientSystem')
# 新增：共享可拖动按钮系统（先判空再注册，便于多模组共用）
if not clientApi.GetSystem('sevenstarsDraggableButton', 'DraggableButtonClient'):
    clientApi.RegisterSystem('sevenstarsDraggableButton', 'DraggableButtonClient',
                             ModName + '.draggableButton.DraggableButtonClient')
```

类名同步改：`ServerSystem` → `ZE_LU_serverSystem`，`ClientSystem` → `ZE_LU_clientSystem`；双端事件的命名空间参数也换成同名（`ZE_LU_serverSystem.py:145`、`ZE_LU_clientSystem.py:57`）。旧代码里任何仍写 `'ServerSystem'` / `'ClientSystem'` 的 `NotifyToClient/NotifyToServer` 会**静默收不到**（旧的 `ZecHudScript/ServerFormServerSystem.py:83` 就是这样失效的）。基线靠 `uiName.py` 的全局 `Client = clientApi.GetSystem(DB.ModName, 'ClientSystem')` 取句柄，该文件已删除。

---

## 4. 服务端新增功能（`ZE_LU_serverSystem.py`，243 → 2350 行）

### 4.1 管理员体系（云端名单）

| 机制 | 实现 |
| --- | --- |
| 名单来源 | `op_config`（平台下发的**只读**种子）`OP_CONFIG_KEY` + 本图可写副本 `zecOpConfig` `OP_WRITE_KEY` |
| 为什么两个键 | `op_config` 调 `LobbySetStorageAndUserItem` 恒返回 None（日志 `LobbySetStorageAndUserItem should be int!!!`），故另开可写键 |
| 结构 | `{'superadmin': [ZEID…], 'admin': [ZEID…]}` |
| 刷新 / 重试 | 30 s 刷新、5 次读重试、2 次写重试（`OP_CONFIG_REFRESH` / `OP_CONFIG_RETRY` / `OP_CONFIG_SAVE_RETRY`） |
| 解析容错 | `_ParseOpConfig` 返回 None 时**保留上一份本地名单**，绝不当成空名单（否则会瞬间全员撤权） |
| 本地名单 | `ADMIN_NAMES`（玩家名，大小写/空格不敏感，中文名走 utf-8 bytes）；`ADMIN_NAMES_AS_SUPER` 决定是否算超管 |
| 环境判定 | `_IsLobbyEnv()`：`CF.CreateHttp(levelId) is not None`；`ADMIN_ENV_MODE` 可强制 `local` / `lobby` |
| 权限落地 | 进房 `_ApplyAdminPerm`、`PlayerPermissionChangeServerEvent`、周期 `_RefreshOnlineAdminPerm` |
| 房主例外 | 房主被剥夺管理员时只摘前缀、保留 OP（`_IsHostPlayer` / `_EnsureHostPerm`） |
| 公告去重 | `_AdminAnnounceKey` 带「变更内容」（`zeid|admin-add`），修掉旧逻辑 60 s 内「先授予再剥夺」第二次公告被吞的 bug |

### 4.2 ZEID（对外匿名编号）

`z = ((uid * 2654435761) & 0xFFFFFFFF) ^ 0x7E1D5A3B`，base36 补 7 位 + 1 位校验，共 8 位；`_ModInverse` 反解，因此 ZEID 可逆算出 uid。**公告、封禁、指令参数一律只用 ZEID，不把 uid 打到公屏**。要求 `ZEID_KEY` 为奇数才构成双射。

### 4.3 封禁体系（房间级 ban + 全服 forbid）

- **房间级 ban**：`ExtraData` 键 `zecBanState` / `zecBanUntil` / `zecBanRoom`，带时长与房间号，只对本房间生效，跨房间记录自动忽略；超管不可被封。
- **全服 forbid**：权威数据放 uid=0 公共存储的 `zecForbidList`（实测单玩家维度键写不进），另有单玩家键 `zecForbid`、`ExtraData`、进程内 `_forbidCache`（60 s）三级兜底；**「云端没记录」只当未知，不当放行**。
- **跨房间变化信标**：SDK 无跨房间广播接口，用 uid=0 里的序号 + 8 s 轮询（`zecForbidPing`）触发，修掉「A 房间封了、B 房间没反应」。
- **在线巡检**：每秒 `_RecheckAllOnline`，到期自动解封并清键。
- **时长解析**：`_ReadBanArgs` / `_UntilFromArgs` / `_UnitSeconds` / `_UnitLabel`，支持 `second / minute / hour / day / week / month / year`；剩余时间用 `_FormatLeft` 展示。

### 4.4 全服广播 `/ze_laba`

`_DoLabaCommand` → `_PublishLaba` 写 `zecLaba` 键，`_LoadLaba` 5 s 轮询拉取 → `_LabaShow` 展示。非联机大厅环境跳过云端信箱，只打日志。

### 4.5 非联机大厅降级

- 云端指令（`admin / forbid / forbidzeid / unforbid / zeid`）被 `_BlockCloudSub` 拦下，单播中文原因 + 返回失败。
- 所有 `CF.CreateHttp(levelId).GetPlayerUid(...)` 换成 `_UidOf(playerId)`（无组件返回 0）。**这是修掉一个必崩点**：旧代码在非大厅环境 `CreateHttp` 为 `None`，`.GetPlayerUid` 直接 `AttributeError`，表现成「脚本层无响应」。

### 4.6 操作员放行（与管理员解耦）

`OP_SUBS = ('chapter','difficulty','chaplock','difflock','start','preload','skilldrop')`，`_IsOperator()`：

1. 房主 → 是；
2. 权限等级 ≥ 2 → 是；
3. 权限等级 ≥ 0 → 否；
4. 等级未知（`-1`）且非联机大厅且房内只有他一人 → 是（单机房主兜底）。

权限等级来源三重：`CreatePlayer().GetPermissionLevel()`（引擎不一定有）→ 权限变更事件记账 `self._opLevels` → 授权动作（`_ApplyAdminPerm` / `opgive` / `_EnsureHostPerm`）主动写入。

### 4.7 其它新增方法

踢人/移主 `_KickByCommand` / `_KickPlayerSafe` / `_KickWithHostCheck`（防踢房主）/ `_TransferHost`；存储 `_StorageRead(Multi)` / `_StorageWrite(Multi)` / `_UidVariants`（多键兼容旧数据）/ `_StorageOk` / `_StorageBrief`；解析 `_TargetPlayers`（`@s`/`@a`/`@r` 与名字）；测速 `ZecPingPong`。

> HUD 的**开关状态不存在服务端**，由客户端本地存档 `zec_hud_cfg` 保存；服务端只负责 ping 回包。

---

## 5. 客户端脚本（`ZE_LU_clientSystem.py`，68 → 468 行）

| 模块 | 方法（行号） |
| --- | --- |
| HUD | `_LoadHudFlags`(109) `_SaveHudFlags`(129) `_InitHud`(135) `_ApplyFlagsToNodes`(287) `ToggleHudFlag`(379) |
| 设置入口 | `_BindSettingsButton`(151) `_OnSettingsButton`(165) `OpenHudForm`(324) `OnFormResult`(359) `ZecGuiToggle`(345) `OnKeyPressInGame`(350) |
| 触摸/准星 | `_InitTouch`(174) `_ApplyTouchVisible`(190) `ResetTouchPos`(200) `_LoadTouchMode`(210) `_SaveTouchMode`(222) `_GetOperationComp`(228) `_ApplyControlMode`(235) `IsTouchMode`(254) `ToggleControlMode`(257) |
| 表单 | `_InitForm`(300) `_BuildHudForm`(308) |
| CPS | `_Now`(389) `_PushClick`(394) `_CountClicks`(402) `LeftClickDownEvent`(410) `RightClickDownEvent`(415) `GetCps`(418) |
| Ping | `_SchedulePing`(278) `_PingTick`(422) `ZecPingBack`(436) `GetPingMs`(455) |
| 生命周期 | `Destroy`(458) |

要点：

- `UiInitFinished`(69) 不再注册 `ServerFormMod` / `zmqy_server_form`，改为 `_InitHud` + `_InitForm` + `_InitTouch`，并弹三条左下角提示（其中「PC 端可使用 H 键」对应键码 `'72'`，一致）。
- 设置表单 boardId `zec_hud_settings`，元素 8 个（说明 + fps/cps/ping/gear/touchVisible 五个开关 + resetTouchPos + submit）。
- Ping：客户端发 `{'t':本地时间}`，服务端原样回，RTT 用 `0.7*旧 + 0.3*新` 滑动平均；自调度用 `CreateGame.AddTimer` 而非 `AddRepeatedTimer`（后者行为不一致）。
- CPS 窗口 `CPS_WINDOW = 1.0` 秒；移动端 `TapBeforeClientEvent` 与 `LeftClickBeforeClientEvent` 共用回调（两者互斥，都进左键桶）。
- 触摸模式通过操作组件 `SetControlMode(0/1)` + `SetControlModeLock` 落地，状态存 `zecTouchMode`，`TOUCH_MODE_LOCK` 可禁止玩家切换。
- **残留**：`ZecMusicEvent`(82-86) 仍监听并 `PlayCustomMusic`，但服务端已不再发这个事件（见 §11 P1-1）。

---

## 6. UI 资源

### 6.1 `_ui_defs.json`

```diff
- cold.json, zechudfast.json, zmqy_server_form.json, FPSRender.json, netease_editor_template_namespace.json
+ zec_hud.json, zec_touch.json, zec_form.json, netease_editor_template_namespace.json
```

### 6.2 界面明细

| 文件 | 规模 | 说明 |
| --- | --- | --- |
| `ui/zec_hud.json` | 85 行 | `namespace: zec_hud`；`hud_label`（bottom_left，smooth + 阴影）、`settings_button`（20×20，`$pressed_button_name: button.zec_hud_settings`，三段 alpha 0.85/1.0/0.6）+ `settings_img`（14×14，`textures/ui/gear`）、`main`（`force_render_below`）。**对比旧 `zechudfast.json`：旧的 13×16 是可拖动 glyph 按钮（`is_handle_button_move_event`），新版改成「文本行 + 固定齿轮」，不再可拖。** |
| `ui/zec_touch.json` | 92 行 | `namespace: zec_touch`；`touch_button`（36×36，bottom_right，`is_handle_button_move_event`，`$pressed_button_name: button.zec_touch_toggle`）+ `touch_img`（28×28，`toggle_off`）+ `label`（200×20，右对齐，`mode_text` 挂按钮左上偏移 `"0.0%-206.0px"`） |
| `ui/zec_form.json` | 965 行 · 56 487 B | **是 `zmqy_server_form.json` 的改名（相似度 99%）**，实质只改了两处：`$scrolling_content` → `zec_form.scroll_view`、namespace 与内部引用改名。所以表单框架仍是旧的，只是数据不再过服务端 |
| `ui/netease_chat_screen.json` | 1630 行 · 51 163 B | `namespace: netease_chat`，引擎原生聊天界面的**整份同名覆盖**（与 `vanilla_netease/ui/netease_chat_screen.json` 仅差一个空行），**未列入 `_ui_defs.json`**，靠同名覆盖加载；文件内无自定义控件、无 `zec`/`gvlcc` 标记 |

`zec_touch.json` 的按钮与文字全部使用 `anchor_from = anchor_to = "top_left"` + 运行时 `ZecTouchUi._PinLabel()` 显式 `SetPosition`（取 `GetSize` 宽度后按 `-width-6` 摆放），以规避不同引擎版本的锚点语义差异。

### 6.3 删除界面

`ui/cold.json`、`ui/FPSRender.json`、`ui/zechudfast.json`、`ui/zmqy_server_form.json`。

### 6.4 UI 脚本

| 文件 | 行数 | 关键点 |
| --- | --- | --- |
| `draggableButton.py` | 269 | `AddDraggableButton(path, callBack, customKey, moveParent=False)`；注册键 `(id(ui), realPath)`；`touchEvent==0/3` 未移动则触发业务回调、否则存档；`==1` 起长按 1 s 计时；`==6` 移出。含 `_InitOriginCollisionBox`/`_InitCollisionBox`/`_GetSafeArea`/`_IsColliding`/`_CorrectButtonPos`/`_GetCollisionPos`/`_CorrectPosAndSave` 避让、`_OnScreenSizeChanged(After)` 与 `_OnPlayerStateChanged` 重排；`Update` 里长按到位后 `SetDeviceVibrate(20)` 并提示「松开手指完成按钮位置调整」 |
| `ZecHudUi.py` | 138 | 左下角一行 FPS/CPS/Ping，`REFRESH_EVERY = 3` 帧（约 10 Hz）；`ApplyFlags` / `SetGearVisible` / `_AnyOn`（三开关全关则整行隐藏）；`_Label`/`_SetText`/`_SetVisible` 带控件缓存与同值跳过 |
| `ZecFormUi.py` | 166 | `Create`(32) 运行时询 `GetScrollViewContentPath()`（带兜底硬路径）；`_AddElement`(51) 按 `label/image/button/button_img/toggle/input/slider/progress` 克隆 `z_<type>` 模板并重命名 `__INDEX__<i>`；`GetFormData`(96) 回收 toggle/input/slider；`_Notify`(119) 从 path 解析 `__INDEX__N` 得 tag，`PopScreen` 后回调 `client.OnFormResult` |
| `ZecTouchUi.py` | 168 | `Create`(32)：取 JSON 默认位 → `_MigratePosSchema` → `AddDraggableButton('/touch_button', self._OnToggle, 'zec_touch')` → 刷标签/贴图 → `_PinLabel`；`_MigratePosSchema`(80) 用 `zec_touch_pos_schema`（现 v2）丢弃过期存档；`_OnToggle`(95) 调 `client.ToggleControlMode()`；`RefreshSprite`(127) 切 `toggle_on|toggle_off`；`RefreshLabel`(146) 文案「§7模式: §f准星 / §a触摸屏」 |

---

## 7. 音频资源

`sound_definitions.json` 新增 `ui.toast.challenge_complete`（category `ui`、`load_on_low_memory: true`、`stream: true`，指向 `sounds/ZE/ui-toast-challenge_complete-1`），配套新增 `sounds/ZE/ui-toast-challenge_complete-1.ogg` 与 `sounds/ZE/AT.ogg`。服务端 `ZE_LU_serverSystem.py:914` 的 `/playsound ui.toast.challenge_complete @a` 依赖这条定义。

---

## 8. 指令接口变化

### 8.1 `/zec`（`netease_commands/gvlcc_zec.json`，170 行）

顶层：`permission_level: "any"`、`requires_cheats: true`（同旧）。

| 参数组 | 内容 | 变化 |
| --- | --- | --- |
| `args0` | `chapter / difficulty / chaplock / difflock` + `type` | 同旧 |
| `args1` | `ban / forbid` + 玩家 + **`times`**(int, 默认 1) + **`unit`**(second…year, 默认 day) | **新增时长参数** |
| `args2` | `start / preload / skilldrop / gui` | 新增 `gui` |
| `args3` | `music` + 曲目 | 声明保留，**服务端处理分支已删**（见 §11） |
| `args4` | `skin` + `knife / blackhole` + 变量 | 同旧 |
| `args5` | `forbidzeid / unforbid` + ZEID + 时长 | **全新** |
| `args6` | `zeid` + 玩家 | **全新** |
| `args7` | `admin` + `add / remove` + ZEID | **全新** |

### 8.2 新增 `/ze_laba`（`netease_commands/gvlcc_zelaba.json`，20 行）

```json
{ "name": "ze_laba", "args": [ Command{ze_laba}, message(str) ],
  "description": "全服广播（仅管理员）",
  "permission_level": "admin", "requires_cheats": true }
```

服务端 `ze_laba` 先于 `/zec` 闸口处理（`ZE_LU_serverSystem.py:2033`），权限二次校验在 `_DoLabaCommand`(1996)。⚠️ 指令层权限是 `admin`（比 `/zec` 的 `any` 严）+ 需开作弊，非房主/未开作弊可能叫不出来；若希望由脚本自己判管理员，把 `permission_level` 降为 `any` 更稳。

---

## 9. 指令函数（mcfunction）改动

116 → 94 个文件，79 个有内容变化。其中 **192 处是纯语法等价改写**（`execute` 新旧语法一一对应），其余为实际逻辑/数值改动。

### 9.1 1.21 引擎语法迁移（机械改动）

| 旧写法 | 新写法 |
| --- | --- |
| `execute @a ~~~ cmd` | `execute as @a at @s run cmd` |
| `execute @e ~~-300~ cmd` | `execute as @e at @s positioned ~~-300~ run cmd` |
| `execute @s ~1~2~ detect ~~~ blue_ice 2 setblock ~~~ air 0 destroy` | `execute positioned ~1~2~ if block ~~~ blue_ice run setblock ~~~ air destroy` |
| `setblock ~5~2~-2 blue_ice 2 keep` | `setblock ~5~2~-2 blue_ice keep`（1.21 移除方块 data 值） |
| `fill … stained_glass 3` / `stained_glass 13` | `fill … light_blue_stained_glass` / `green_stained_glass`（ID 扁平化） |
| `summon gvlcc:ice ~-3~~` | `summon gvlcc:ice ~-3~~ 0 0`（补朝向） |
| `summon armor_stand ~~~ name fire` | `summon armor_stand fire ~ ~ ~` |
| `scoreboard player set …` | `scoreboard players set …`（修拼写） |
| `execute @e[type=command_block_minecart] 1603 5 3 gamemode 2 @a[r=150]` | 删除 |

### 9.2 触发器体系重构：命令方块矿车 → 命名假玩家计分板

本次最大的结构性改动。旧逻辑用 `@e[type=command_block_minecart,scores={temp=N}]` 当寄存器，再 `execute … scores={temp=1}` 分支；新逻辑把状态写进假玩家的 `date` 目标，直接 `execute if score X date matches N` 判定。

| 旧寄存器 | 新计分项 | 用途 |
| --- | --- | --- |
| `temp` | `DDArank date` | DDA 进度 0–7（>8 钳到 8，<0 钳到 0） |
| `tempb` | `allplayer date` | 在场人数（`..1` 等待、`2..` 可开局） |
| `temp` | `storm date` | 暴风雪 / 暴风雨状态（0 / 1..） |
| `temp` | `GAME date` / `GAMECHASE date` / `GAMEOVER date` / `t date` | 游戏阶段与大门口倒计时 |
| `temp` | `chapter date` | 当前关卡 |
| `temp` | `skilldrop date` | 神器掉落开关计数 |
| `tempf` / `tempp` | 大量被删（场景动画、季风号等） | 已废弃逻辑 |
| `temp`（wind） | **`tempc`**（重命名，避免与实体 `temp` 冲突） | 风神器朝向判定 |
| — | `grenade / fire / ice / superzombie mapargs` | 各神器/怪物的强化等级，发物资按级给 |

清理动作：`scoreboard players reset @e[type=command_block_minecart] temp|tempb|tempc|tempd|tempf|tempp|tt|ttt` 全部移除；`second.mcfunction` 的 `§d存活人类 show` / `§2僵尸人数 show` 从 `reset`（删除计分项）改为 `set … 0`（保留），避免 HUD 闪烁。

### 9.3 关卡与难度

| 关卡 | 旧名 | 新名 |
| --- | --- | --- |
| level1 | `NR`（占位）→ 第一关 | 第一关 |
| level2 | EX | 第二关 |
| level3 | AT | EX |
| level4 | Lim | AT |
| level5 | MAX | SP |

⚠️ 关名换了，但 **`chapter` 号没有整体重排**，两者整体错位一格：

- `level5`（`MAX`→`SP`）的目标 chapter 由 6 改成 5；
- `level6` / `level7`（`EX`→`第一关`）的 chapter 由 2 降到 1，播报「切换关卡为 §a第一关」（旧为「§9EX」）—— 于是换图槽 5/6/7 现在分别是「SP / 第一关 / 第一关」；
- `Command/Chaplock/` 下的文件同步改名，但 `chaplock5` 仍写 5，没跟着 chapter 改；`level6` / `level7` 两版都写 `chaplock -1`（取消锁定）。

难度名称与颜色（轮椅/简单/普通/困难/炼狱）、`DDArank` 的 0–7 赋值都未变。

### 9.4 数值调整

| 位置 | 旧 | 新 |
| --- | --- | --- |
| `Skill/…/attribute.mcfunction`（15 处） | `effect @s health_boost 999 0 true` | `… 999 4 true`（amplifier `0..15` → `4..19`，生命上限约 +16 点） |
| 同上（`level ≥ 15`） | `health_boost 999 15` | `health_boost 999 19` |
| `Skill/Humans/water.mcfunction` | `freeze 100 / 75 / 140`（三档） | `100 / 70 / 140`（普通/暴风雪档 **75→70**，草强化仍 140） |
| `Skill/Props/grenade.mcfunction` | 冰冻弹同时按 `chapter=1` / `storm+chapter=2..3` 过滤 | 去掉 `chapter` 过滤，只按 `storm` 三档（`50 / 35 / 70` 数值不变）→ 全关卡生效 |
| `Skill/Humans/ice.mcfunction` | 文案「60 秒」/「50 秒」双分支 | 统一「50 秒」，实际 `cd` 仍按 `storm date` 写 900/960/1000/1100/1200 |
| `Skill/Humans/fire.mcfunction` | `damage @s 0 suicide` | `damage @s 9 override` |
| 全部神器介绍 tellraw | 含「暴风雪期间 45s / 暴风雨期间 60s」 | 统一成单一 CD，删掉天气加成描述 |

> ⚠️ **`storm` 已经是死变量**：全包唯一的 `storm` 写入点原本在 `MapSelect/birchstate`（随目录一起删掉了）。新版只剩两处「写 0」：`functions/second.mcfunction:38` 的 `scoreboard players add storm date 0`（保证计分项存在）和 `GameFlow/Start.mcfunction:8` 对旧 `command_block_minecart` 写 `storm 0` 的残留。**没有任何地方会把 `storm date` 置成 1 / 2**，所以上表所有「暴风雪 / 暴风雨」档位（`freeze` 的 70/140、黑洞的 `storm` 判定、风神的 900/1100/1040 CD 等）都是取不到的分支，实际只有 0 档生效。这也解释了为什么这一版把神器介绍里的天气加成文案统一删掉了——不是文案精简，是功能真的没了。

### 9.5 游戏流程重写（`GameFlow/doortime.mcfunction`）

旧版逐句硬编码「母体僵尸将在 1 秒后出现…10 秒后出现」十行 title，新版改成动态分数：

```mcfunction
execute if score t date matches 0.. run scoreboard players remove t date 1
execute if score GAMECHASE date matches 1.. run scoreboard players add GAMECHASE date -1
execute if score t date matches 1.. run titleraw @a actionbar {"rawtext":[{"text":"§e大门打开倒计时 "},{"score":{"name":"t","objective":"date"}}]}
execute if score GAMECHASE date matches 1.. run titleraw @a actionbar {"rawtext":[{"text":"§c母体僵尸出现倒计时 "},{"score":{"name":"GAMECHASE","objective":"date"}}]}
execute if score GAMECHASE date matches 8 run function GameFlow/DDAprop
execute if score GAMECHASE date matches 0 run function GameFlow/Chase
```

大门与母体僵尸两条倒计时可**同屏叠加**（`t date` + `GAMECHASE date`）。

其它流程改动：

- `GameFlow/doortime.mcfunction`：除了上面那段视觉改造，还**删掉了「开门 +15 表现分」**（旧 `scoreboard players add @a[scores={player=1}] score 15`），并新增 `GAMEOVER date matches 0..` 时 `tag @a add outgame`。
- `GameFlow/Start.mcfunction`：`gamerule dodaylightcycle` 由 `true` 改 `false`（开局不再走昼夜循环；旧版第 151 行重复的一条 `false` 一并删除）；清场命令 `kill @e[type=!command_block_minecart,type=!player]` → `kill @e[type=!player]`（**连命令方块矿车一起清**，因为触发器模型已废）；`chapter` 从矿车计分板改为全局 `scoreboard players add chapter date 0` + `if score chapter date matches ..0 → set 1` 保底。
- `functions/second.mcfunction`：**删除 `main_weapon` 双武器机制**（详见 §9.9）；`HWIN` 判定改为 `execute if score §d存活人类 show matches 0 if score GAME date matches 1 run function GameFlow/ZWin`，`ZWIN` 那段 `tempb`/`temp` 计数全删；火伤害三条改成 `execute at @e[name=fire] positioned ~~-300~ as @a[r=12,scores={player=2}] run damage @s 9 override`；`tickingarea` 5 处 → 3 处。
- `GameFlow/Chase.mcfunction`（85 → 99 行）：存活统计由 `@a[scores={player=1}]`+`tempb` 改为 `@a`+`allplayer date`；母体数量阈值按 `DDArank` 分三档并**扩充了尾部节点**——`0..3`：`2/7/11/16/22/28/35/39`、`4..6`：`2/6/9/11/15/19/23/27/31/35/39`、`7..`：`2/5/8/10/13/16/19/22/25/28/31/34/37/40`；超级母体改读 `superzombie mapargs`（1=坚守者 / 2=凋零 / 3=混合）；`DDArank` 上限 7→8；新增 `clear @a[scores={zombie=5|6}]`、每 tick `function Mechanism/sub/knives`、`title @a actionbar §a<存活人数> §c为母体僵尸`。
- `GameFlow/HWin.mcfunction`：`function MapSelect/chapter` 与 `chapter` 自增被删（换成注释 `#GAME Chapter`）；冰墙清理按色分区——草强化 `fill ~5~-300~5 ~-5~-292~-5 air replace green_stained_glass`、普通 `fill ~3~-300~3 ~-3~-295~-3 air replace light_blue_stained_glass`。
- `GameFlow/ZWin.mcfunction`（13 行）：删掉冰墙 `fill … stained_glass 3`、`camera @a clear`、`inputpermission set @a camera/movement enabled`、`hud @a reset`、`tag @e remove dh`、矿车 `dh -1` —— **新版全库已无 `camera @` / `hud @` 命令**，胜利后不再自动复位镜头与输入权限。
- `GameFlow/Over.mcfunction`：`chaplock` / `difflock` 结算从矿车计分板改为 `chapter date` / `DDArank date`，并**修正 difflock 误用 chaplock 的 bug**（旧 `DDArank date = @e[…] chaplock`，新 `= … difflock`）。
- `tickingarea`：5 处 → 3 处（`-50 1 -179`、`0 0 0`、`-1034 177 482`），旧坐标（`-1903 105 -1619`、`226 38 157`、`350 32 295`、`164 38 298`、`-3799 28 -2774`）全部删除，`debug_d` / `debug_e` 也删除。

### 9.6 物资发放（`GameFlow/DDAprop.mcfunction`、`Mechanism/sub/doorsupply.mcfunction`）

| 文件 | 条件 | 发放 |
| --- | --- | --- |
| `DDAprop` | `DDArank date matches 0` | `ender_pearl 5` → `snowball 3` → `gvlcc:adrenaline 6` → `egg 4` |
| `DDAprop` | `DDArank date matches 1` | `ender_pearl 4` |
| `DDAprop` | `DDArank date matches 4..6` | 追加 `ender_pearl` |
| `doorsupply` | `grenade mapargs 1.. / 2.. / 3..` | `ender_pearl` |
| `doorsupply` | `ice mapargs 4.. / 5.. / 6.. / 7..` | `snowball` |
| `doorsupply` | `fire mapargs 7.. / 8.. / 9.. / 10..` | `egg` |
| `doorsupply` | `DDArank date ..5 / ..3` | `snowball` / `ender_pearl` |

### 9.7 僵尸与感染

- `Mechanism/sub/creeper.mcfunction`：按 `DDArank date` 3 / 5 / 7 给苦力怕 `creeper` 计分 1 / 15 / 35 并打 `creeper_explode`（旧版只有 `tempd=7..` 单一档）。
- `Mechanism/sub/award.mcfunction`：**尸壳 NPC 感染真正生效**——`execute as @a[tag=npc] run scoreboard players set @s death 2` 在旧版是注释，现在实际执行；感染判定从 `@p[r=5.5,…]` 改为 `@e[c=1,type=player,r=5.5,scores={player=2,death=!0}]`（取最近 1 名、排除已死亡目标）；删除「极寒失温」`cold=1400..` 与「星际尘埃」`spacecraft_kill` 分支（见 §9.9）；雷霆段新增 `scoreboard players set @e[type=command_block_minecart] temp 1`，**用途不明，疑为重构残留**。
- `Mechanism/sub/husk.mcfunction`：`event entity @e[type=husk] ageable_grow_up` 删除（尸壳不再长大）。
- `Mechanism/sub/zombies.mcfunction`：删除坚守者（`zombie=6`）的 title/subtitle 提示与 `banzombie6 mapargs` 读取。
- `Skill/Zombies/arrow.mcfunction`、`trident.mcfunction`：删除 `scoreboard players random @s temp 1 30`（1/30 概率引雷）及配套 `lightning` 标签往返逻辑 —— **音爆 / 溺尸技能不再随机召唤闪电**。
- `Mechanism/Player/Death.mcfunction`：删除「桥被炸（`brightkill`）」「被水冲走（`waterkill`）」两种死法文案，统一走 `Revive`；雷霆死亡文案改为 `at @e[type=lightning_bolt] as @a[r=4,…]`。

### 9.8 神器技能

| 神器 | 改动 |
| --- | --- |
| 冰 | 草强化/普通冰墙分开 `fill`：`green_stained_glass` / `light_blue_stained_glass`；`summon gvlcc:ice … 0 0` 补朝向；末尾 `tag @s remove grass` 由 1 次变 2 次（**疑似重复，待确认**） |
| 水 | 冰冻时长 `100/75/140` → `100/70/140`；新增 `particle minecraft:water_drip_particle`；**删除末尾 `tag @s remove grass`** → 草强化不再被水消耗 |
| 火 | `summon armor_stand fire ~ ~ ~` 语法修正；`damage @s 0 suicide` → `damage @s 9 override`；火圈 `storm` 0/1/2 = 200/140/300 tick 不变 |
| 黑洞 | `cd 900/960` 保留；`say ZE18初始化完成` → `say ZE初始化完成`；粒子/音效触发改用 `storm date`（死分支，永远走 0 档） |
| 风 | 朝向判定改用 `tempc`（原 `temp` 与实体计分冲突）；新增 `if block ~ ~-298.5 ~ structure_void → temp 0`；CD 900/1100/1040 不变 |
| 草 | 草球 `40/45/50/55/60s`、加强 `50/55/60/65/70s` 两版完全一致，仅重排 |

### 9.9 被删除的玩法（未迁移）

| 功能 | 原实现 | 现状 |
| --- | --- | --- |
| **`main_weapon` 双武器切换** | `functions/second.mcfunction`：每局 `scoreboard objectives add main_weapon`，按 `main_weapon = 0 / 1` 分别发 `experience_bottle 64` 或 `gvlcc:main_weapon 64`，玩家可切换双武器 | **整套删除**，改为固定 `replaceitem entity @a[scores={player=1}] slot.hotbar 0 experience_bottle 64`。`gvlcc:main_weapon` 现在既没有脚本、局内也无任何途径获得（物资表里没有），物品 json 只剩声明 |
| **经验瓶子弹判伤** | `ZeProjectileScript/serverSystem.py`：`EntityTickServerEvent` 每 tick 记 `oldpos`，Bresenham 穿点 + 垂直距离 ≤ 0.85 判定命中，造成 5 点投掷伤害并 `kill @s` | 只剩 `ProjectileDoHitEffectEvent` 的同阵营免伤判定（`ZE_LU_serverSystem.py:2286-2290`），**命中不掉血**；加上双武器机制也已删除（见上一行），`functions/second.mcfunction` 每局固定发 `experience_bottle 64` —— **人类整局只有一把不造成伤害的经验瓶，普攻等于没有** |
| **主武器音效 / 连射接口** | `gvlccCustomProjectile`：`ServerItemTryUseEvent` 播 `random.bow`、`main_weapon_lianshe`（`PlayerUseItemToPos`） | 全量搜索无 `ServerItemTryUseEvent`、无 `random.bow`。物品侧 `netease_items_beh/gvlcc_main_weapon.json` 的 `custom_item_type: projectile_item` 是引擎声明式配置，仍可用 |
| **极寒失温死亡** | `cold=1400..` → 播报 + `tag @s add npc` | 删除 |
| **雷霆 / 星际 / NPC 系列死法** | `雷` 标签、`spacecraft_kill`、`npc2` 播报 | 删除 |
| **地图场景动画 / 滑索** | `MapSelect/chapterN/animation`、`seven`、`birchstate`、`zipline` | 目录已删（见 §9.10） |
| **`functions/moment.mcfunction` 的大段演出** | 水方块传送（`-1903 355 -1619`）、骑猪点位、`MapSelect/zipline` 滑索、`chapter3/animation` 的 AT 动画、缓降/漂浮坐标判定（`163 38 307` 与 `-1884`/`-1925`/`-3933`/`-3818`/`-3924` 系列）、季风号登录、飞船爆炸（10 条 `playsound random.explode` + `particle huge_explosion` + 锁镜头/移动）、按 `door=10, t=135/105/31` 切昼夜、红/蓝免伤标签、`function Skill/Props/grass` | 全部删除（161 行 → 69 行），只留技能介绍与少量杂项；`function MapSelect/moment` 反被启用（见 §9.10） |
| **随机刀剑 12 档** | `Mechanism/sub/knives.mcfunction` 整段注释 | 删除 |
| **经验瓶计数** | — | **新增** `execute as @e[type=xp_bottle] run scoreboard players add @s tempf 1` |

### 9.10 `functions/MapSelect/` 整目录删除 —— 仍有 12 处活引用 ⚠️

`MapSelect/` 整目录（21 个文件：`chapter`、`birchstate`、`seven`、`zipline`、`zwin`、`moment`，加 `chapter1`–`chapter7` 下的 `birchstate`/`seven`，以及 `chapter3/animation/{moment,second,start,test}`）已全部删除，但工程里仍留着 **12 处未注释的调用**：

| 文件:行 | 调用 |
| --- | --- |
| `functions/GameFlow/HWin.mcfunction:15` | `function MapSelect/chapter` |
| `functions/GameFlow/ZWin.mcfunction:9` | `function MapSelect/zwin` |
| `functions/GameFlow/Start.mcfunction:113` | `function MapSelect/birchstate` |
| `functions/GameFlow/Start.mcfunction:116-122` | `execute if score chapter date matches 1..7 run function MapSelect/chapterN/birchstate`（7 条） |
| `functions/moment.mcfunction:4` | `function MapSelect/moment` |
| `functions/second.mcfunction:1` | `function MapSelect/seven` |

另有 14 处已注释、暂无影响：`moment.mcfunction:5-11` 与 `second.mcfunction:3-9` 的 `chapterN/{moment,seven}`。

两点要注意：

1. **`moment.mcfunction:4` 与 `second.mcfunction:1` 在旧版是注释状态，这一版被主动启用** —— 说明作者本意是「关卡逻辑外置成另一个包」，但那份包不在本工程里。上线前必须确认它是否随工程一起发布；若没有，这 12 处调用全都会落空。
2. 落空的后果不是崩服，而是引擎报 `Failed to execute 'function' … MapSelect/…`：**关卡场景选取（`Start`/`birchstate`）、开局演出（`moment`/`second`）、胜利结算收尾（`HWin`/`ZWin`）都会静默少一段**，表现为「换关了但地图还是旧场景」「赢了但状态没重置」。

---

## 10. `config.py` 配置项变化（29 → 142 行）

### 10.1 删除

```python
wl = [2160777871, 3040234234, 2796752198, 2147621696, 4294967295]   # 白名单硬编码
anwl = [2983220143, 2147669539]
banplayer = [3042923802]
```

保留：`ModName`、`banMessage`。

### 10.2 新增（按功能分组）

| 分组 | 配置项（行号 → 默认值） |
| --- | --- |
| 房间 ban | `BAN_STATE_KEY`(15)→`zecBanState`、`BAN_UNTIL_KEY`(16)、`BAN_ROOM_KEY`(17) |
| 全服 forbid | `FORBID_KEY`(20)→`zecForbid`、`FORBID_LIST_KEY`(23)→`zecForbidList`、`FORBID_CACHE_MS`(25)→60000、`FORBID_LIST_REFRESH`(27)→30、`FORBID_WRITE_TIMEOUT`(30)→3.0、`FORBID_PING_KEY`(35)、`FORBID_PING_REFRESH`(37)→8、`FORBID_ANNOUNCE_GAP`(99)→60 |
| ZEID | `ZEID_KEY`(44)→2654435761、`ZEID_MASK`(45)→`0x7E1D5A3B` |
| 管理员 | `OP_CONFIG_KEY`(61)→`op_config`、`OP_WRITE_KEY`(62)→`zecOpConfig`、`OP_CONFIG_REFRESH`(64)→30、`OP_CONFIG_RETRY`(66)→5、`OP_CONFIG_SAVE_RETRY`(68)→2、`ADMIN_ANNOUNCE_GAP`(74)→60、`ADMIN_NAMES`(83)→`['玩游戏的小陆陆']`、`ADMIN_NAMES_AS_SUPER`(89)→`True`、`ADMIN_ENV_MODE`(94)→`auto` |
| 广播 | `LABA_KEY`(104)→`zecLaba`、`LABA_REFRESH`(106)→5 |
| HUD | `HUD_CFG_NAME`(110)、`HUD_UI_KEY`(112)、`HUD_UI_SCREEN`(114)、`HUD_UI_CLS`(116)、`HUD_PING_INTERVAL`(118)→2.0、`HUD_DEFAULT_FPS/CPS/PING`(120-122)→True |
| 表单 | `FORM_UI_KEY`(126)、`FORM_UI_SCREEN`(127)、`FORM_UI_CLS`(128)、`FORM_TITLE`(129)→`HUD 显示设置` |
| 触摸 | `TOUCH_UI_KEY`(133)、`TOUCH_UI_SCREEN`(134)、`TOUCH_UI_CLS`(135)、`TOUCH_MODE_CFG_KEY`(137)、`TOUCH_MODE_DEFAULT`(138)→False、`TOUCH_MODE_LOCK`(140)→False、`TOUCH_VISIBLE_DEFAULT`(142)→True |

> 当前存档里 `ADMIN_NAMES = ['玩游戏的小陆陆']`、`ADMIN_NAMES_AS_SUPER = True` —— 开发调试配置，发布前需清空。

---

## 11. 必须处理的回归风险

### P0（功能失效 / 线上事故）

1. **`MapSelect/` 残留 12 处活引用**（§9.10），其中 `moment.mcfunction:4` 与 `second.mcfunction:1` 是这一版**从注释改成启用**的。要么把外置的关卡包一起发布，要么删掉这 12 行。
2. **云端名单拉不到时本地名单也不生效**：`_IsNameAdmin` 判定为联机大厅时直接返回 False，而 `ADMIN_ENV_MODE='auto'` 靠 `CreateHttp` 是否为 None 判环境。若线上房间能拿到 `CreateHttp` 但 `op_config` / `zecOpConfig` 尚未写入，则 `_IsAdmin` 恒 False → **所有管理指令失效**。上线前必须在目标房间确认日志里有 `superadmin=[...]`。
3. **人类没有任何能造成普攻伤害的武器**（§9.9）：`main_weapon` 双武器机制被删，`functions/second.mcfunction` 固定每局发 `experience_bottle 64`，而经验瓶的 tick 判伤脚本（`ZeProjectileScript`）也没迁移 —— **投出去不掉血**。要么把判伤逻辑移植进 `ZE_LU_serverSystem`，要么把主武器发回来。
4. **老存档封禁记录失效**：旧版用 `ExtraData` 的 `ban` / `chatBan`，新版读 `zecBanState` / `zecBanUntil` / `zecBanRoom`，旧键完全不读；且 `ban` 语义从「无时长（疑似永久）」变成「带时长 + 房间号、仅本房间生效」→ 从旧版带过来的被封玩家会被自动放行，需要重新封。

### P1（行为变化，需确认是否符合预期）

5. **`/zec music` 变成静默空转**：指令 json 仍有 `args3`（`gvlcc_zec.json:63-75`），客户端仍监听 `ZecMusicEvent`（`ZE_LU_clientSystem.py:82-86`），但服务端 `music` 分支已删 —— 玩家会看到「执行成功」却没有任何效果。要么补回分支，要么把 `args3` 与客户端监听一起删掉。
6. **`/zec` 入口权限语义变了**：旧版是 `GetPlayerOperation() == 2`（服务端 OP 天然可管），新版是「云端名单 ∪ 7 个本地 tag 子指令的操作员」。靠 OP 身份管事但不在名单里的人，`ban / forbid / skin` 会直接失败 → 上线前要把现有管理员逐个写进 `zecOpConfig`。
7. **`/ze_laba` 权限为 `admin` + `requires_cheats`**：非房主 / 未开作弊可能叫不出指令。
8. **天气系统实际已失效**（§9.4 末）：`storm` 唯一写入点随 `MapSelect/birchstate` 删除，`storm date` 永远停在 0，暴风雪/暴风雨的所有档位都是死分支。神器介绍里的天气加成文案已经同步删掉，若这一版确实不打算再做天气，那只是死代码；若还想要，必须在关卡包里补回写入点。
9. **`level6` / `level7` 的 `chapter6` 播报变成「第一关」**（§9.3），且 `level5` 的 chapter 从 6 改成 5、`level6/7` 从 2 降到 1，**关名与 chapter 号整体错位一格**，文案错。
10. **`health_boost` 全面提升**（amplifier `0..15` → `4..19`，生命上限约 +16 点）：人类更耐打，僵尸节奏需重新平衡（母体阈值表已同步扩充）。
11. **开局 `dodaylightcycle=false` + 按 `door/t` 切昼夜的逻辑被删**：恒为白天，依赖昼夜的机制彻底不会触发。
12. **冰冻相关数值**：水神器普通/暴风雪档 `75 → 70`（略削），草强化不再被水消耗（略强）；`grenade` 的冰冻弹取消了 `chapter` 过滤（全关卡生效）；音爆 / 溺尸技能不再随机引雷。
13. **包 UUID 全换**：老存档会新旧包并存，升级流程必须写明「先移除旧包」。
14. **演出与机关被大幅削平**：飞船爆炸、季风号登录、滑索、缓降/漂浮、开门逐秒播报、`+15` 表现分、胜利后的 `camera`/`inputpermission`/`hud` 复位全部删除。若这些只是"暂时下线"，需要单独记录，否则下次想恢复时无从对照。

### P2（清理项）

15. `Presets/ZecHud.preset:31` 的 `uiNodeModulePath` 仍指向已删的 `ZecHudScript\uiScript\NeteaseScreenNode`，且 `uiNodeScreen` 被改成 `"."` —— 编辑器里再放置该预设会解析失败。要么删预设，要么改指向 `LUScripts.ZecHudUi.ZecHudScreen`。
16. `ui/netease_chat_screen.json` 是原生界面整份覆盖（51 KB），若只为改一处入口，建议改回增量 patch。
17. `modMain.py` 的 `@Mod.Binding(version='0.0.1')` 与清单 `0.0.2` 不一致。
18. **旧计分残留**：`GameFlow/Start.mcfunction:8` 仍对 `command_block_minecart` 写 `storm 0`；`Mechanism/sub/award.mcfunction` 新增 `set @e[type=command_block_minecart] temp 1` 用途不明；`moment.mcfunction` 的 `tempf` 计数（`xp_bottle`）没有消费方。
19. `GameFlow/Chase.mcfunction` 每 tick 调 `function Mechanism/sub/knives`，但 `knives.mcfunction` 现在只剩注释 —— 等于每 tick 空跑一次。
20. `Skill/Humans/ice.mcfunction` 末尾 `tag @s remove grass` 出现两次，疑为重复（不影响结果，但说明有行级粘贴痕迹）。
21. 常驻轮询合计：`FORBID_LIST_REFRESH` 30s、`FORBID_PING_REFRESH` 8s、`OP_CONFIG_REFRESH` 30s、`LABA_REFRESH` 5s，其中 `/ze_laba` 每 5 秒读一次 uid=0 存储属最频繁的一条，需实测开销。

---

## 12. 验收清单

- [ ] `/zec gui` 能打开 HUD 设置面板；FPS / CPS / Ping 数值正常刷新；三个开关全关时整行隐藏、齿轮仍可用
- [ ] PC 端 `H` 键能打开面板，聊天界面打开时不误触发
- [ ] 触屏：手机端点按钮能切换控制方式，按钮可拖动、重启后位置保留、文字贴在按钮左侧
- [ ] `/zec start`：开局物资正确（经验瓶 64、神器、物资按 `DDArank` 梯度）
- [ ] 大门倒计时与母体僵尸倒计时**同屏显示**且数字递减
- [ ] 一局结束能自动进入下一局（`GAMEOVER date` → `GameFlow/Start`）
- [ ] `/zec chapter 3` / `/zec chaplock 2` / `/zec difflock 5`：播报名与实际一致（重点看 level6、level7）
- [ ] `/zec ban <玩家> 10 minute`：重进被拦、10 分钟后自动解封、`/zec unforbid` 可提前解除
- [ ] `/zec zeid <玩家>` 得到的 ZEID 用 `/zec forbidzeid <ZEID> 1 day` 能封同一人（验证编解码可逆）
- [ ] `/zec admin add <ZEID>`：联机大厅生效，非大厅被拦并提示改用 `ADMIN_NAMES`
- [ ] 非管理员执行 `/zec start`：操作员（房主/OP）成功，普通玩家失败且提示正确
- [ ] `/zec music` 是否还有效果（预期：无）—— 决定补回还是下线
- [ ] 人类普攻：把经验瓶投到僵尸身上是否掉血（预期：不掉 → 先确认这是设计还是漏迁）
- [ ] 冰神器：冰墙为浅蓝玻璃（普通）/ 绿色玻璃（草强化）、队友抬头可传送、`freeze` 为 `100/70/140`
- [ ] 火神器：`damage 9 override` 不再被免伤挡住；苦力怕按 `DDArank` 3/5/7 强化为 1/15/35
- [ ] 母体数量是否按 `DDArank` 三档阈值递增（重点看新增的 35/39、31/35/39、34/37/40 尾部节点）
- [ ] 胜利后镜头与输入权限是否需要手动恢复（预期：不再自动复位，`camera` / `inputpermission` / `hud` 命令已全删）
- [ ] **日志里是否还有 `Failed to execute 'function' … MapSelect`**（P0 项验证）

---

## 附录：本文的比对方法

- `git -c core.safecrlf=false diff --no-index --ignore-cr-at-eol -- <旧目录> <新目录>`（两个工程都不是 git 仓库，仅用 `--no-index`）。
- 对 79 个 `.mcfunction` 做了语法归一化（把 `execute @x ~~~ cmd` 归一成 `execute as @x at @s run cmd`），先剔除 192 条纯语法改写，再按「去数字/去颜色码」的签名归并，得到 92 条系统性改动 + 362 条一次性改动，逐条人工核对后归纳成 §9。
- 脚本层按「函数级」而非行级比对（行级 diff 在整体重写后几乎全是删增），再用全量 grep 核查被删包名的残留引用。
