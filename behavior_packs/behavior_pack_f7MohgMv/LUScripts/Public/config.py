# -*- coding: utf-8 -*-
_P = __file__.replace('\\', '/')
ModName = _P.rstrip('/').rsplit('/', 3)[-3] if '/' in _P else _P.rsplit('.', 3)[-3]
def CreateEventData(funcName, args, kwargs):
    data = {'funcName': funcName}
    if args:data['args'] = args
    if kwargs:data['kwargs'] = kwargs
    return data

banMessage = [
    '§'
]

# ===== /zec ban / forbid 封禁数据键 =====
# ban 分支：存玩家 ExtraData（本房间封禁，随存档持久化）
BAN_STATE_KEY = 'zecBanState'
BAN_UNTIL_KEY = 'zecBanUntil'
BAN_ROOM_KEY = 'zecBanRoom'
# forbid 分支：存联机大厅云端 SimpleDataStorage（全专区封禁）
# 单玩家维度键：uid 存自己的解封时间戳
FORBID_KEY = 'zecForbid'
# 房间维度键（uid=0 公共存储）：JSON 字符串 {ZEID: 解封时间戳}，作为全服封禁清单镜像
# 单玩家接口在部分环境拿不到数据（返回 404 页面）时，用这份清单做权威备份
FORBID_LIST_KEY = 'zecForbidList'
# 云端封禁结果内存缓存时间（毫秒），避免每次进房都打一次网络
FORBID_CACHE_MS = 60 * 1000
# 房间级封禁清单刷新间隔（秒）
FORBID_LIST_REFRESH = 30
# 云端写入确认超时（秒）：超过这个时间还没收到上传回调，就不再等，按失败处理
# 需求：必须等云端返回上传成功才踢人，避免「人踢了但云端没保存」导致重进漏封
FORBID_WRITE_TIMEOUT = 3.0

# ===== 全服广播：forbidzeid 成功后通知所有在线房间重新校验 =====
# 跨房间唯一可用通道是联机大厅 uid=0 公共存储（各区房间共享同一槽位）
# 写一个带自增序号的信标，其他房间轮询到序号变化即视为收到广播
FORBID_PING_KEY = 'zecForbidPing'
# 信标轮询间隔（秒）：越小越实时，但大厅接口有频率限制，别低于 5
FORBID_PING_REFRESH = 8

# ===== ZEID：uid 经可逆混淆算出的封禁编号 =====
# 算法：z = ((uid * ZEID_KEY) & 0xFFFFFFFF) ^ ZEID_MASK
#       正文 = base36(z) 左补 0 到 7 位，末尾再加 1 位校验字符，共 8 位
# 反解：uid = ((base36解码(正文) ^ ZEID_MASK) * ZEID_KEY 在 2^32 上的逆元) & 0xFFFFFFFF
# ZEID_KEY 必须是奇数，否则不是双射、反解会丢信息
ZEID_KEY = 2654435761
ZEID_MASK = 0x7E1D5A3B

# ===== 管理员名单：改由联机大厅 uid=0 云端下发 =====
# 云端取值形如：
#   {'superadmin': ['ZEID1', 'ZEID2'], 'admin': ['ZEID3']}
# 超级管理员只能用 admin 分支增删普通管理员；普通管理员不能碰 admin 分支
# 本地不再保留任何 uid 硬编码名单（原 wl / anwl 已移除）
#
# 两个 key 分工（实测决定）：
#   op_config   —— 平台/后台下发键，地图侧只读。拿它当初始种子：
#                  后台预置了 superadmin，服主就能用 /zec admin 加人。
#                  实测对这个 key 调 LobbySetStorageAndUserItem 恒回 None（写不进去），
#                  日志证据：`storage op_config miss uid=0(int) resp=None`
#                  ＋ `LobbySetStorageAndUserItem should be int!!!` 之后无任何回调。
#   zecOpConfig —— 地图自己的可写键，/zec admin 的增删结果落在这里。
#                  与 zecForbidList 同一 uid=0 槽位，实测写入成功。
OP_CONFIG_KEY = 'op_config'
OP_WRITE_KEY = 'zecOpConfig'
# op_config 轮询间隔（秒），与封禁清单同一节奏即可
OP_CONFIG_REFRESH = 30
# op_config 拉取失败时的重试间隔（秒）
OP_CONFIG_RETRY = 5
# op_config 保存失败后的重试次数（网关偶发不收，重试几次再判定失败）
OP_CONFIG_SAVE_RETRY = 2

# ===== 管理员变更的本房间公告去重间隔（秒）=====
# 执行者所在房间在执行瞬间就公告（写云端成功后立刻 /say）；
# 被授权者可能在别的房间，那个房间靠 op_config 轮询发现名单变化后自行公告。
# 同一房间可能先收到指令回执又收到轮询结果，用这个间隔避免重复刷屏。
ADMIN_ANNOUNCE_GAP = 60

# ===== 管理员名单（非联机大厅）：按玩家名判定 =====
# 两套名单各管一段，互不干扰：
#   联机大厅房间   —— 仍走云端 op_config 的 ZEID 名单（上面那套），本列表不参与
#   非联机大厅环境 —— 单机存档 / 本地开房 / 开发调试，云端通道拿不到数据，
#                     改用本列表按「玩家名」判定管理员
# 列表里写玩家名（游戏内显示的昵称），大小写不敏感，前后空格自动去掉。
# 例：ADMIN_NAMES = ['Steve', '小明']
ADMIN_NAMES = [
    '玩游戏的小陆陆',
    'Steve',
]
# 本地名单成员是否同时算超级管理员（能用 /zec admin 等超管指令）。
# 默认 False：非大厅环境没有云端存储，/zec admin 的写入必然失败，
# 给了超管身份也用不了；名单成员只拿管理员权限（OP 2 + 管理员前缀）。
ADMIN_NAMES_AS_SUPER = True
# 环境判定方式：
#   'auto'  自动探测（默认）—— CreateHttp 拿不到组件即视为非联机大厅
#   'local' 强制按非联机大厅处理，本地名单一定生效（本地测试用）
#   'lobby' 强制按联机大厅处理，本地名单一定不生效
ADMIN_ENV_MODE = 'auto'

# ===== 封禁变更的本房间公告去重间隔（秒）=====
# 执行者所在房间在封禁成功时立刻 /say；被封者若在别的房间，
# 那个房间轮询到清单/信标变化后自行踢人并补一条公告。
FORBID_ANNOUNCE_GAP = 60

# ===== /ze_laba 全服广播 =====
# 跨房间唯一可用通道仍是联机大厅 uid=0 公共存储 + 轮询
# （SDK 没有 LobbyBroadcast / LobbySendMsg / LobbyGetAllRoom 之类的接口）
LABA_KEY = 'zecLaba'
# 广播轮询间隔（秒）：要比封禁信标更实时，但也别低于大厅接口限频
LABA_REFRESH = 5

# ===== HUD：FPS / CPS / Ping 左下角常驻显示 =====
# 本地配置文件（客户端存档配置），configName 只允许字母数字下划线
HUD_CFG_NAME = 'zec_hud_cfg'
# RegisterUI / CreateUI 用的 uiKey
HUD_UI_KEY = 'zec_hud'
# uiScreenDef：uiJson 里的 namespace.screenName
HUD_UI_SCREEN = 'zec_hud.main'
# ScreenNode 类路径：Scripts文件夹名.文件名.类名
HUD_UI_CLS = 'LUScripts.Client.ZecHudUi.ZecHudScreen'
# ping 探测间隔（秒）
HUD_PING_INTERVAL = 2.0
# 三个开关的默认值（首次进入时的默认显示状态）
HUD_DEFAULT_FPS = True
HUD_DEFAULT_CPS = True
HUD_DEFAULT_PING = True

# ===== 设置表单（JSON UI + PushScreen，不走 RegisterSettingInst）=====
# 表单界面：克隆 zec_form.json 里的元素模板拼出来的滚动表单
FORM_UI_KEY = 'zec_form'
FORM_UI_SCREEN = 'zec_form.main'
FORM_UI_CLS = 'LUScripts.Client.ZecFormUi.ZecFormScreen'
FORM_TITLE = 'HUD 显示设置'

# ===== 一键切换 触摸屏 / 准星 操作（可拖动按钮）=====
# 控制模式：0=摇杆并点击互动(触摸屏)，1=摇杆并瞄准十字线(准星)
TOUCH_UI_KEY = 'zec_touch'
TOUCH_UI_SCREEN = 'zec_touch.main'
TOUCH_UI_CLS = 'LUScripts.Client.ZecTouchUi.ZecTouchScreen'
# 本地配置键：记录当前是否已切到触摸屏（True=触摸屏，False=准星）
TOUCH_MODE_CFG_KEY = 'zecTouchMode'
TOUCH_MODE_DEFAULT = False   # 默认准星模式（关闭时是准星）
# 是否锁定控制模式（锁定后玩家无法在设置界面再改，避免状态不同步）
TOUCH_MODE_LOCK = False
# 切换按钮默认是否显示（可在设置表单里隐藏，状态随 HUD 开关一起落盘）
TOUCH_VISIBLE_DEFAULT = True

# ===== 经验瓶子弹判伤（移植自旧 ZeProjectileScript）=====
XP_BOTTLE_TYPE = 'minecraft:xp_bottle'
# 判伤目标：最近的人类玩家（player=2 = 人类）
XP_BOTTLE_TARGET_SELECTOR = '@p[scores={player=2}]'
# 命中阈值：目标（脚上方 1 格）到子弹本 tick 位移线段的最短距离 <= 该值判定命中
XP_BOTTLE_HIT_RADIUS = 0.85
# 命中伤害（点）
XP_BOTTLE_DAMAGE = 5
# 记录子弹上一帧位置的 ExtraData 键（沿用旧脚本的写法）
XP_BOTTLE_OLD_POS_KEY = 'oldpos'
