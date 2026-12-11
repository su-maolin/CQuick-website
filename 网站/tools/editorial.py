"""Editorial records shared by the homepage, photo wall and season pages."""
from roster import ROSTER

# 指导老师：不来自问卷，单独维护。照片为 assets/spectrum/members/advisor.webp。
ADVISOR = ('advisor', '陶俊俊', '指导老师', '', '一直寻找', '指导老师', True)

# 往届成员：id、姓名、原组别、专业、离队时间（年份，或「更早」）、是否曾任组长。
# 照片为 assets/spectrum/members/<id>.webp 与 <id>-thumb.webp。
# 展示顺序：离队越晚越靠前；同一年组长在前，其余按姓名首字母。
ALUMNI = (
    ('alumni-01', '倪成烽', '机械组', '机械电子工程', '更早', False),
    ('alumni-00', '战队雏形期成员', '', '无法考证的早期队员', '更早', False),
    ('alumni-02', '杨骐宇', ('机械组', '电控组'), '卓越工程师', '更早', False),
)

HERO = (
    ('field', '场边列队', '三台穿黄色球衣的机器人并排站在场边。', 'competition-gallery.html#field', '浏览赛场影像', 'split'),
    ('warmup', '场地联调', '足球停在边线附近，队员在场内观察机器人状态。', 'tech-rd.html', '查看联调过程', 'pulse'),
    ('cup', '2026 中国赛合影', '队员与参赛机器人在 RoboCup 中国赛背景板前合影。', 'competition-events.html', '进入参赛档案', 'shutter'),
)

EXTRA_PHOTOS = {
    'setup': ('场地测试', '队员围在足球机器人测试场地旁'),
    'formation': ('场上交流', '队员在足球场边围绕机器人交流'),
    'parts': ('实验室工位', '桌面摆放机器人零件和调试设备'),
    'repair': ('外场调试', '队员蹲在场地边检查机器人'),
    'fieldwide': ('室内测试场', '室内足球场地、机器人及场边队员'),
    'pair': ('队员协作', '两名队员在工位前查看笔记本电脑'),
    'group': ('场地合影', '多支队伍在足球场内合影'),
}

# Entries without confirmed event provenance stay in descriptive categories.
GALLERY = (
    ('cup', '赛场', '2026 中国机器人大赛暨 RoboCup 机器人世界杯中国赛，队员、校旗与参赛机器人同框。'),
    ('field', '赛场', '三台身穿黄色球衣的机器人在场边排开，足球位于队列左前方。'),
    ('warmup', '联调', '球与机器人靠近白线，队员在场边观察运行情况。'),
    ('setup', '联调', '队员在场地外围观察机器人与球的位置关系。'),
    ('repair', '联调', '队员围在机器人旁检查状态，工位延伸到场地边。'),
    ('fieldwide', '联调', '从场边视角看室内足球场和测试区域。'),
    ('formation', '联调', '队员在球场边围着机器人交流。'),
    ('parts', '实验室', '工作台上摆放电子器件、工具和零件。'),
    ('lab', '实验室', '队员并排坐在工位前，用电脑开展调试。'),
    ('workbench', '实验室', '队员在实验室工位操作设备并检查组件。'),
    ('pair', '实验室', '两位队员在同一工位查看笔记本电脑屏幕。'),
    ('team', '合影', '队员与参赛队伍在机器人足球场合影。'),
    ('group', '合影', '来自不同队伍的队员在足球场内合影。'),
)

CLIPS = (
    ('pitch', '室内场地一瞥', '0:06', '镜头扫过球场白线和场边工位。'),
    ('sideline', '场边准备', '0:07', '队员在室内足球场旁操作电脑和检查设备。'),
    ('workspace', '实验室工位', '0:06', '镜头从实验室入口带过工位、工具和队员。'),
)

SEASON_STORY = (
    ('warmup', '上场前的联调', '机器人、足球与白线进入同一个测试场景。队员从场边观察动作，为整机调试提供直观线索。', 'competition-gallery.html#联调', '看联调影像'),
    ('cup', '2026 RoboCup 中国赛', '中国机器人大赛暨 RoboCup 机器人世界杯中国赛。参赛合影中的三台机器人和重庆大学校旗记录了这次出征。', 'competition-events.html', '打开参赛详情'),
    ('field', '从照片读比赛', '从场边列队到现场合影，沿着照片回看队员、机器人和比赛环境。', 'news-detail.html', '阅读赛场纪实'),
)

ENGINEERING_STORY = (
    ('fieldwide', '先看清场上发生什么', '足球和机器人都在移动。感知环节从场地图像和传感器状态中提取位置线索。', 'tech-vision.html', '查看算法组'),
    ('pair', '把场况变成动作', '结合足球位置、队友分布和场地边界，选择下一步的路线与目标。', 'tech-rd.html#process', '查看研发过程'),
    ('parts', '让整机把动作做出来', '运动控制、供电、结构与执行机构共同决定动作能否稳定完成。', 'tech-control.html', '查看电控组'),
    ('repair', '回到场地验证', '整机联调把识别、指令和机械动作放进同一个场景，暴露单模块测试看不到的问题。', 'technology.html', '打开研发总览'),
)

# Portfolio: display photo, title, season and result, summary, designer ids (ROSTER).
PORTFOLIO = (
    ('k1', 'K1 机器人', '雏形期 · RoboCup 全国第五', '三台 K1 机器人穿着黄色上场马甲在场地边列队，参加 RoboCup 中国赛并获得全国第五名。', ('m82', 'elec-lead', 'm83', 'alumni-01', 'alumni-02')),
    ('torso', '机器人躯干及腿部制作', '雏形期', '早期版本的铝合金躯干框架与腿部连杆，手工加工、直接上场调试，能看到外露的线束和当时的装配方式。', ('alumni-01', 'alumni-02', 'alumni-00')),
)

# Official accounts shown under "关注我们". Avatar is an image path inside
# assets/spectrum/; leave it empty to show the coloured letter instead.
# url empty means the entry has no openable link (WeChat), so it copies `copy`.
FOLLOW = (
    {'platform': '小红书', 'name': 'CQuick 战队', 'handle': '', 'avatar': 'assets/spectrum/avatar-cquick.webp',
     'url': 'https://xhslink.cn/o/9AKu905bosk', 'brand': '#ff2442', 'letter': '小'},
    {'platform': '微信公众号', 'name': 'CQuick 战队', 'handle': '公众号 ID：CQuickzhandui', 'avatar': 'assets/spectrum/avatar-cquick.webp',
     'url': '', 'copy': 'CQuickzhandui', 'brand': '#07c160', 'letter': '微'},
    {'platform': '哔哩哔哩', 'name': 'CQuick 战队', 'handle': '', 'avatar': 'assets/spectrum/avatar-cquick.webp',
     'url': 'https://b23.tv/bg5SUUJ', 'brand': '#fb7299', 'letter': '哔'},
    {'platform': '抖音', 'name': 'CQuick 战队', 'handle': '', 'avatar': 'assets/spectrum/avatar-cquick.webp',
     'url': 'https://v.douyin.com/lq9v-JHxzYk/', 'brand': '#fe2c55', 'letter': '抖'},
)

GROUP_DETAILS = {
    'mechanical': ('从关节、支撑与维修空间出发，把动作要求落实到整机结构。', (
        ('定义结构边界', '明确部件之间的连接、安装顺序和可维护空间。'),
        ('制造与装配', '结合加工条件设计连接件，装配后检查干涉和紧固状态。'),
        ('回到场地检验', '与电控和算法组一起观察落脚、转向和触球时的机械表现。'))),
    'control': ('把上层动作目标转换成执行命令，并从状态反馈里判断动作是否完成。', (
        ('连接执行链路', '理解传感器、控制器和关节之间的数据流。'),
        ('逐步放开动作', '从单关节、单步到连续运动，观察响应与重复性。'),
        ('整机联调', '和算法组核对指令含义，和机械组一起排查运动中的结构约束。'))),
    'hardware': ('给计算、感知与驱动提供稳定的供电和信号连接。', (
        ('梳理接口', '检查供电需求、连接方式和维护空间。'),
        ('验证板卡与线束', '在接入整机前观察供电与信号，排查接线、接口和固定问题。'),
        ('与整机协作', '实际动作会改变电气负载，要在联调中观察系统表现。'))),
    'vision': ('从场地图像走到定位、路径选择与动作指令。', (
        ('感知', '从图像中识别足球、场地边线和其他机器人。'),
        ('选择动作', '结合观察范围、队友位置和场况，规划下一步移动。'),
        ('验证边界', '关注遮挡、光照和视角变化。用真实场地观察判断的稳定性。'))),
    'media': ('负责赛场拍摄、队内平面设计与账号运营，把团队故事和招新信息整理成可持续更新的内容。', (
        ('采集', '拍摄赛场、实验室和队员协作，记录拍摄场景。'),
        ('归档', '整理照片与视频，补图注、出处和可公开状态。'),
        ('发布', '用赛季档案、纪实与图集串联同一批素材，并在公众号、B 站等账号持续更新。'))),
}



