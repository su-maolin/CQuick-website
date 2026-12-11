"""Build the CQuick static website. Run python tools/build.py from any directory."""
import json
from pathlib import Path
from hashlib import sha1
from html import escape
from editorial import ADVISOR, ALUMNI, EXTRA_PHOTOS, HERO, GALLERY, CLIPS, SEASON_STORY, ENGINEERING_STORY, GROUP_DETAILS, ROSTER, PORTFOLIO, FOLLOW

ROOT = Path(__file__).resolve().parents[1]
ASSET = 'assets/spectrum/'
PEOPLE = (ADVISOR,) + ROSTER

try:
    INITIALS = json.loads((ROOT / 'tools' / 'pinyin_initials.json').read_text(encoding='utf-8'))
except (OSError, ValueError):
    INITIALS = {}

def asset_url(path):
    """Version asset URLs with a content hash so browsers pick up edits."""
    return f'{path}?v={sha1((ROOT / path).read_bytes()).hexdigest()[:8]}'
PHOTOS = {
    'field': ('赛场列队', '三台身穿黄色球衣的足球机器人在场边列队', 1280),
    'warmup': ('场地联调', '足球机器人在足球与场地边线旁联调', 1280),
    'cup': ('中国赛合影', 'CQuick 队员与机器人在 2026 中国机器人大赛现场合影', 1280),
    'team': ('战队合影', 'CQuick 队员与参赛队伍在足球场合影', 960),
    'lab': ('实验室调试', '队员在实验室使用电脑调试', 960),
    'machine': ('机器人特写', '一台足球机器人的近景', 960),
    'workbench': ('研发工位', '队员在实验室工位进行硬件调试', 960),
    'torso': ('初代机器人结构', '拆解后的机器人躯干框架与腿部结构', 960),
    'k1': ('K1 机器人', '三台穿黄色马甲的 K1 机器人在场地边列队', 480),
}
PHOTOS.update({key: (*entry, 960) for key, entry in EXTRA_PHOTOS.items()})
PHOTO_SIZES = {
    'field': (1280, 960, 640), 'warmup': (900, 1200, 640), 'cup': (1280, 720, 640),
    'team': (960, 540, 0), 'lab': (960, 720, 0), 'machine': (900, 1200, 0), 'workbench': (960, 720, 0), 'torso': (960, 1280, 0), 'k1': (480, 421, 0),
    'setup': (840, 1120, 480), 'formation': (840, 1120, 480), 'parts': (960, 720, 480),
    'repair': (960, 720, 480), 'fieldwide': (960, 720, 480), 'pair': (960, 720, 480), 'group': (960, 639, 480),
}
GROUPS = {
    'mechanical': ('机械组', '结构设计、加工与装配', 'machine', '关节与装配', '转动模型，切换装配视图，或选择关节查看它与其他部件的关系。'),
    'control': ('电控组', '嵌入式开发与运动控制', 'lab', '步态与反馈', '拖动步频，观察示意步态的周期和响应曲线。'),
    'hardware': ('硬件组', '电路设计、供电与信号', 'workbench', '供电与信号路径', '切换路径，观察电源、计算单元、驱动和关节之间的关系。'),
    'vision': ('算法组', '感知、定位、规划与决策', 'field', '感知到动作', '切换处理阶段，从赛场画面中的目标识别走到运动指令。'),
    'media': ('宣运组', '拍摄、平面设计、账号运营与团队传播', 'team', '从现场到战报', '逐步查看宣运组如何从赛场记录里组织图片与文字。'),
}
NAV = [('competition.html','赛事','competition'),('technology.html','研发','engineering'),('about.html','战队','team'),('news.html','动态','journal')]
# Sub-pages show as "<section> - <module>" in the top navigation.
NAV_SUB = {
    'competition-events.html': '2026 中国赛', 'competition-gallery.html': '影像档案',
    'tech-rd.html': '研发过程', 'tech-mechanical.html': '机械组', 'tech-control.html': '电控组',
    'tech-hardware.html': '硬件组', 'tech-vision.html': '算法组', 'tech-media.html': '宣运组',
    'robot.html': '机器人档案', 'tactics.html': '战术板',
    'news-detail.html': '参赛纪实', 'about-team.html': '团队构成', 'about-gallery.html': '团队影像',
}
EVENT = '中国机器人大赛暨 RoboCup 机器人世界杯中国赛'
ARROW = '<span aria-hidden="true">↗</span>'

def action(href, title, primary=False):
    return f'<a class="button{" button--primary" if primary else ""}" href="{href}">{title} {ARROW}</a>'

def photo(key, classes='', lazy=True, alt=None):
    _, alt_text, size = PHOTOS[key]
    width, height, preview_width = PHOTO_SIZES[key]
    dimensions = f' width="{width}" height="{height}"'
    small = f' srcset="{ASSET}{key}-{preview_width}.webp {preview_width}w, {ASSET}{key}-{size}.webp {width}w" sizes="(max-width: 760px) 100vw, 75vw"' if preview_width else ''
    policy = ' loading="lazy" decoding="async"' if lazy else ' fetchpriority="high"'
    return f'<img class="{classes}" src="{ASSET}{key}-{size}.webp"{small}{dimensions} alt="{escape(alt_text if alt is None else alt)}"{policy}>'

def figure(key, caption=None):
    return f'<figure class="frame">{photo(key)}<figcaption>{caption or PHOTOS[key][0]}</figcaption></figure>'

def link(href, label, share_cover=False):
    shared = ' data-story-cover' if share_cover else ''
    return f'<a class="text-link" href="{href}"{shared}>{label} {ARROW}</a>'

def section(title, content, note='', section_id=''):
    anchor = f' id="{section_id}"' if section_id else ''
    return f'<section class="wrap section"{anchor}><header class="section-head" data-reveal><h2>{title}</h2>{note}</header>{content}</section>'

def heading(title, description, category, back=None):
    label = link(*back) if back else escape(category)
    return f'<section class="intro"><div class="wrap"><div class="eyebrow">{label}</div><h1>{title}</h1><p>{description}</p></div></section>'

def nav_items(file, area):
    links = []
    for href,label,key in NAV:
        shown = f'{label} - {NAV_SUB[file]}' if file in NAV_SUB and area == key else label
        current = ' aria-current="true"' if area == key else ''
        links.append(f'<a href="{href}"{current}>{shown}</a>')
    return ''.join(links)

def layout(file, title, description, body, area, scripts=()):
    nav = nav_items(file, area)
    subs = ''.join(f'<a href="{href}">{name}</a>' for href,name,_ in NAV)
    navigation_panel = nav_panel()
    css_extra = f'<link rel="stylesheet" href="{asset_url(ASSET + "widgets.css")}">' if file == 'tactics.html' else ''
    scripts_markup = ''.join(f'<script defer src="{asset_url(ASSET + name)}"></script>' for name in scripts)
    markup = f'''<!doctype html>
<html lang="zh-CN">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<meta name="description" content="{escape(description)}">
<meta name="theme-color" content="#ffffff">
<meta name="color-scheme" content="only light">
<meta property="og:title" content="{escape(title)} · CQuick">
<meta property="og:description" content="{escape(description)}">
<title>{title} · CQuick</title>
<link rel="icon" href="assets/img/logo-white.png" type="image/png">
<script src="{asset_url(ASSET + 'route-motion.js')}"></script>
<link rel="stylesheet" href="{asset_url(ASSET + 'site.css')}"><link rel="stylesheet" href="{asset_url(ASSET + 'experience.css')}">{css_extra}
</head>
<body class="page-{area}">
<a class="skip" href="#main">跳到正文</a>
<header class="topbar">
  <div class="wrap topbar-inner">
    <a class="brand" href="index.html" aria-label="CQuick 首页"><img src="assets/img/logo-white.png" alt="" width="35" height="35"><span>CQuick</span></a>
    <button class="nav-toggle" type="button" aria-controls="primary-navigation" aria-expanded="false" data-menu hidden>菜单 <span aria-hidden="true">+</span></button>
    <nav class="nav" id="primary-navigation" aria-label="主导航">{nav}<button class="explore-button" type="button" data-open="site-explorer" hidden>探索 <span aria-hidden="true">＋</span></button><a class="nav-join" href="join.html"{' aria-current="page"' if area == 'join' else ''}>加入 CQuick {ARROW}</a></nav>
  </div>
  <div class="read-progress" aria-hidden="true"></div>
</header>
<main id="main" tabindex="-1">
{body}
</main>
<footer class="footer"><div class="wrap footer-main">
  <div><a class="brand" href="index.html" aria-label="CQuick 首页"><img src="assets/img/logo-white.png" alt="" width="35" height="35"><span>CQuick</span></a><p>重庆大学足球机器人战队</p></div>
  <nav aria-label="站点索引">{subs}<a href="join.html">加入 CQuick</a></nav>
  <a class="back-top" href="#main">回到顶部 ↑</a>
</div></footer>
{navigation_panel}
<script defer src="{asset_url(ASSET + 'site.js')}"></script><script defer src="{asset_url(ASSET + 'experience.js')}"></script>{scripts_markup}
</body>
</html>
'''
    (ROOT / file).write_text(markup,encoding='utf-8')

def tiles(items):
    return '<div class="tile-grid">' + ''.join(f'<a class="tile" href="{href}" data-reveal><h3>{title}</h3><p>{description}</p>{ARROW}</a>' for href,title,description in items)+'</div>'

def split(image, title, description, actions=''):
    more = f'<div class="actions">{actions}</div>' if actions else ''
    return f'<div class="split" data-reveal>{figure(image)}<div class="split-copy"><h3>{title}</h3><p>{description}</p>{more}</div></div>'

def nav_panel():
    groups = [
        ('赛事', [('competition.html','赛季档案'),('competition-gallery.html','赛场影像'),('news-detail.html','参赛纪实')]),
        ('研发', [('technology.html','研发总览'),('technology.html#portfolio','作品集'),('tech-rd.html','工程过程'),('robot.html','机器人档案')]),
        ('战队', [('about.html','认识 CQuick'),('about-team.html','团队分工'),('join.html','招新指南')]),
    ]
    entries = ''.join(f'<div><h3>{title}</h3>{"".join(link(*item) for item in items)}</div>' for title,items in groups)
    return drawer('site-explorer','探索 CQuick',f'<div class="explore-grid">{figure("field")}{entries}</div>')

def drawer(id_, title, content):
    return f'<dialog class="drawer" id="{id_}" aria-labelledby="{id_}-title"><header><h2 id="{id_}-title">{title}</h2><form method="dialog"><button type="submit" class="button" autofocus>关闭 <span aria-hidden="true">×</span></button></form></header>{content}</dialog>'

def gallery(keys):
    records = {key:(category,caption) for key,category,caption in GALLERY}
    items = []
    for key in keys:
        title, alt, size = PHOTOS[key]
        category, caption = records[key]
        items.append(f'<article class="photo-entry" id="{key}" data-category="{category}" data-reveal>'
                     f'<a class="frame gallery-image" href="{ASSET}{key}-{size}.webp" data-gallery data-caption="{caption}">'
                     f'{photo(key)}<span>{title} {ARROW}</span></a><p>{caption}</p></article>')
    return '<div class="gallery" data-gallery-grid>' + ''.join(items) + '</div>'

def clips():
    cards = []
    for key,title,duration,description in CLIPS:
        video = f'{ASSET}clip-{key}.mp4'
        cards.append(f'<article class="clip-card" data-reveal><video controls playsinline preload="none" poster="{ASSET}clip-{key}.webp" aria-label="{title}" width="800" height="450" src="{video}"><a href="{video}">打开视频</a></video><div><h3>{title}</h3><span>{duration}</span><p>{description}</p></div></article>')
    return '<div class="clip-grid">' + ''.join(cards) + '</div>'

def short(text, limit):
    text = ' '.join(text.split())
    return text if len(text) <= limit else text[:limit].rstrip('，。、； ') + '…'

def member_card(record):
    mid,name,role,major,bio,group,featured = record
    role_html = f'<p class="member-role">{escape(role)}</p>' if name else ''
    major_html = f'<p class="member-major">{escape(major)}</p>' if major else ''
    photo = f'{ASSET}members/{mid}.webp'
    caption = escape(f'{name} · {role}' if name else role)
    return (f'<article class="member-card" data-reveal><div class="member-photo">'
            f'<a class="member-photo-link" href="{photo}" data-gallery data-caption="{caption}">'
            f'<img src="{photo}" alt="" width="480" height="640" loading="lazy" decoding="async"></a></div>'
            f'<div class="member-meta">{role_html}<h3 class="member-name">{escape(name or role)}</h3>'
            f'{major_html}<p class="member-bio">{escape(short(bio,96))}</p></div></article>')

def member_roster(record):
    mid,name,role,major,bio,group,featured = record
    role_html = f'<p class="roster-role">{escape(role)}</p>' if name else ''
    major_html = f'<p class="roster-major">{escape(major)}</p>' if major else ''
    photo = f'{ASSET}members/{mid}.webp'
    caption = escape(f'{name} · {role}' if name else role)
    label = escape(f'查看{name or role}的照片')
    return (f'<article class="roster-item" id="member-{mid}">'
            f'<a class="roster-thumb" href="{photo}" data-gallery data-caption="{caption}" aria-label="{label}">'
            f'<img src="{ASSET}members/{mid}-thumb.webp" alt="" width="240" height="320" loading="lazy" decoding="async"></a>'
            f'<div>{role_html}<h4>{escape(name or role)}</h4>'
            f'{major_html}<p class="roster-bio">{escape(short(bio,72))}</p></div></article>')

def member_section():
    """Leadership cards for the team page plus a drawer with every member."""
    cards = ''.join(member_card(record) for record in PEOPLE if record[6])
    groups = []
    for record in PEOPLE:
        if record[5] not in groups: groups.append(record[5])
    roster = ''.join(f'<div class="roster-group"><h3>{escape(group)}</h3><div class="roster-list">' + ''.join(member_roster(record) for record in PEOPLE if record[5] == group) + '</div></div>' for group in groups)
    faces = [f'{ASSET}members/{record[0]}-thumb.webp' for record in PEOPLE if not record[6]]
    face_list = ' '.join(faces)
    more = (f'<button class="member-card member-more" type="button" data-open="member-roster" data-more-faces="{face_list}">'
            f'<span class="member-more-face">'
            f'<img src="{faces[0]}" alt="" loading="lazy" decoding="async">'
            f'</span>'
            f'<span class="member-meta"><span class="member-role">全部成员</span><span class="member-name">更多成员</span>'
            f'<span class="member-more-note">点击查看完整名单 ↗</span></span></button>')
    content = section('成员介绍',f'<div class="member-grid">{cards}{more}{alumni_tile()}</div>','', 'members')
    return content, drawer('member-roster','全体成员列表',f'<div class="roster">{roster}</div>') + alumni_drawer()

def alumni_tile():
    return ('<button class="member-card member-more member-alumni" type="button" data-open="alumni-roster">'
            '<span class="member-alumni-face"><strong>往届</strong><span>离队成员</span></span>'
            '<span class="member-meta"><span class="member-role">历史档案</span><span class="member-name">往届成员</span>'
            '<span class="member-more-note">点击查看往届成员 ↗</span></span></button>')

def alumni_year(left):
    digits = ''.join(char for char in left if char.isdigit())
    return int(digits) if digits else -1

def alumni_name_key(name):
    return ''.join(INITIALS.get(char, '') for char in name)

def alumni_groups(group):
    return group if isinstance(group, tuple) else (group,)

def alumni_drawer():
    records = sorted(ALUMNI, key=lambda entry: (
        1 if not entry[2] else 0,
        -alumni_year(entry[4]),
        0 if entry[5] else 1,
        alumni_name_key(entry[1]),
    ))
    items = []
    for mid, name, group, major, left, leader in records:
        if group:
            role = f'前{"、".join(alumni_groups(group))}{"组长" if leader else "成员"}'
        else:
            role = '早期成员'
        items.append(
            f'<article class="roster-item alumni-item" id="{mid}">'
            f'<a class="roster-thumb" href="{ASSET}members/{mid}.webp" data-gallery '
            f'data-caption="{escape(name + " · " + role)}" aria-label="查看{escape(name)}的照片">'
            f'<img src="{ASSET}members/{mid}-thumb.webp" alt="" width="240" height="320" loading="lazy" decoding="async"></a>'
            f'<div><p class="roster-role">{escape(role)}</p><h4>{escape(name)}</h4>'
            f'<p class="roster-major">{escape(major)}</p><p class="roster-bio">离队时间：{escape(left)}</p></div></article>')
    return drawer('alumni-roster', '往届成员', f'<div class="roster"><div class="roster-list">{"".join(items)}</div></div>')

def portfolio():
    members = {record[0]: record[1] for record in PEOPLE}
    alumni = {record[0]: record[1] for record in ALUMNI}
    cards = []
    for key,title,award,summary,designers in PORTFOLIO:
        links = []
        for mid in designers:
            if mid in members:
                links.append(f'<a href="about.html#member-{mid}">{escape(members[mid])}</a>')
            elif mid in alumni:
                links.append(f'<a href="about.html#{mid}">{escape(alumni[mid])}</a>')
        people = ''.join(links)
        cards.append(f'<article class="work-card" data-reveal><a class="work-photo" href="{ASSET}{key}-{PHOTOS[key][2]}.webp" data-gallery data-caption="{title} · {award}">'
                     f'{photo(key,alt=title)}<span class="work-zoom" aria-hidden="true">查看大图 ↗</span></a>'
                     f'<div class="work-meta"><p class="work-award">{award}</p><h3 class="work-name">{title}</h3>'
                     f'<p class="work-summary">{summary}</p><div class="work-people"><span>设计人员</span>{people}</div></div></article>')
    return '<div class="work-grid">' + ''.join(cards) + '</div>'

def follow_section():
    cards = []
    for item in FOLLOW:
        avatar = item.get('avatar')
        face = f'<img src="{avatar}" alt="" loading="lazy">' if avatar else f'<span aria-hidden="true">{item["letter"]}</span>'
        handle = item.get('handle')
        handle_html = f'<p class="follow-handle">{handle}</p>' if handle else ''
        if item.get('url'):
            action = f'<a class="button" href="{item["url"]}" target="_blank" rel="noopener">关注 {ARROW}</a>'
        else:
            action = f'<button class="button" type="button" data-copy="{item.get("copy", "")}">复制公众号 ID</button>'
        cards.append(f'<article class="follow-card" data-reveal><div class="follow-head">'
                     f'<div class="follow-avatar" style="--brand:{item["brand"]}">{face}</div>'
                     f'<div class="follow-meta"><p class="follow-platform">{item["platform"]}</p>'
                     f'<h3 class="follow-name">{item["name"]}</h3>{handle_html}</div></div>{action}</article>')
    return section('关注我们','<div class="follow-grid">' + ''.join(cards) + '</div>','<span class="micro">在各平台找到 CQuick 的最新动态。</span>','follow')


def competition_record():
    return f'<article class="match-record" data-reveal><a class="record-image" href="competition-events.html" aria-label="打开 2026 中国赛参赛档案" data-shared>{photo("cup")}</a><div class="record-copy"><time datetime="2026">2026 · RoboCup 中国赛</time><h3>{EVENT}</h3><p>从参赛合影、场边记录和联调影像看 CQuick 如何走上赛场。</p><div class="actions">{link("competition-events.html", "打开参赛记录")}{link("news-detail.html","阅读纪实")}</div></div></article>'

def scroll_story(id_, label, title, lead, story, skip=()):
    chapters, shots, buttons = [], [], []
    for index,(key,heading_,description,href,cta) in enumerate(story,1):
        action = '' if href in skip else link(href,cta,share_cover=key == "cup" and href == "competition-events.html")
        chapters.append(f'<article class="story-beat" id="{id_}-{index}" data-beat><div><span class="beat-number" aria-hidden="true">{index:02}</span><h3>{heading_}</h3><p>{description}</p>{action}</div>{figure(key)}</article>')
        shots.append(f'<figure class="story-shot" data-shot{"" if index == 1 else " hidden"}>{photo(key)}<figcaption>{PHOTOS[key][0]}</figcaption></figure>')
        buttons.append(f'<a href="#{id_}-{index}"><span>{index:02}</span><span>{heading_}</span></a>')
    return f"""<section class="story" id="{id_}" data-story>
      <header class="wrap story-head" data-reveal><p class="eyebrow">{label}</p><h2>{title}</h2><p>{lead}</p></header>
      <div class="wrap story-grid">
        <div class="story-stage" hidden><div class="story-screen">{''.join(shots)}<i class="story-sweep" aria-hidden="true"></i><i class="story-lines" aria-hidden="true"></i></div>
          <nav aria-label="{label}章节" class="story-track">{''.join(buttons)}</nav></div>
        <div class="story-beats">{''.join(chapters)}</div>
      </div>
    </section>"""

def home():
    frames, thumbs, index_cards = [], [], []
    for i,(key,title,caption,href,cta,motion) in enumerate(HERO):
        frames.append(f'<figure class="hero-frame" id="hero-photo-{key}" data-hero-frame data-motion="{motion}" data-title="{title}" data-caption="{caption}" data-target="{href}" data-label="{cta}"{" hidden" if i else ""}>{photo(key,lazy=bool(i))}</figure>')
        thumbs.append(f'<button type="button" aria-controls="hero-photo-{key}" aria-pressed="{str(i==0).lower()}" data-photo><img src="{ASSET}{key}-320.webp" alt="" width="320" height="180"><span>{title}</span></button>')
        index_cards.append(f'<article>{photo(key)}<h3>{title}</h3><p>{caption}</p>{link(href,cta)}</article>')
    hero = f"""<section class="hero" id="opening" aria-labelledby="site-title" data-hero>
      <div class="hero-visual">{''.join(frames)}<div class="hero-cut" aria-hidden="true"></div><div class="hero-cut hero-cut--echo" aria-hidden="true"></div><div class="hero-pitch" aria-hidden="true"></div></div>
      <div class="wrap hero-inner">
        <div class="hero-copy"><p class="eyebrow">重庆大学 · 足球机器人战队</p><h1 id="site-title">CQuick<span>.</span></h1>
        <p class="hero-description">把机械、电控和算法带上足球场。</p>
        <div class="actions">{action('#featured','进入赛季现场', True)}{action('about.html','认识战队')}</div></div>
        <div class="hero-film" data-photo-list hidden>
          <div class="film-info"><div aria-live="polite"><strong data-hero-title>{HERO[0][1]}</strong><p data-hero-caption>{HERO[0][2]}</p></div>
            <a class="text-link film-link" href="{HERO[0][3]}" data-hero-link data-route-cover>{HERO[0][4]} {ARROW}</a></div>
          <div class="film" role="group" aria-label="选择赛场照片">{''.join(thumbs)}</div>
          <div class="film-actions"><button type="button" data-play aria-pressed="false">▷ <span>播放轮播</span></button>
            <button type="button" data-open="photo-index" hidden>影像索引 <span aria-hidden="true">↗</span></button><span data-photo-count aria-hidden="true">01 / 03</span></div>
        </div>
      </div>
    </section>"""
    chapters = '<nav class="home-rail wrap" aria-label="首页章节" data-home-rail>' + ''.join(
        f'<a href="#{id_}">{label}</a>' for id_,label in [('opening','开场'),('featured','赛事'),('engineering','研发'),('team-scenes','影像'),('updates','动态'),('recruit','招新')]) + '</nav>'
    season = scroll_story('featured','赛事现场','从场边走进中国赛','从机器人与足球同框，到队员举起重庆大学校旗。',SEASON_STORY)
    labs = scroll_story('engineering','研发过程','把指令变成场上动作','沿着足球机器人的一次行动认识感知、决策、执行和验证。',ENGINEERING_STORY)
    people = section('战队影像',gallery(['team','repair','lab']),link('about-gallery.html','浏览团队图集'),'team-scenes')
    news = section('近期内容',tiles([('news-detail.html','赛场纪实','沿着实拍回看 2026 中国赛记录。'),('competition-gallery.html','全站影像','按赛场、联调、实验室和合影浏览。'),('join.html','招新指南','查看五个方向、参与流程与报名说明。')]),link('news.html','更多动态'),'updates')
    recruit = f'<section class="wrap recruit" id="recruit" data-reveal>{photo("team")}<div><h2>加入 CQuick</h2><p>面向重庆大学在校学生。从技术、赛事记录或校园实践找到参与方向。</p><div class="actions">{action("join.html","查看招新指南",True)}{link("join-roles.html","了解组别")}</div></div></section>'
    layout('index.html','重庆大学足球机器人战队','CQuick 重庆大学足球机器人战队，探索赛场影像、赛事档案和研发过程。',hero+chapters+season+labs+people+news+recruit+drawer('photo-index','影像索引',f'<div class="index-grid">{"".join(index_cards)}</div>'),'home')

def season_facts():
    return f"""<dl class="event-facts"><div><dt>赛季</dt><dd>2026</dd></div><div><dt>正式赛事名称</dt><dd>{EVENT}</dd></div><div><dt>影像线索</dt><dd>重庆大学校旗、CQuick 队员及三台参赛机器人</dd></div><div><dt>名次</dt><dd>全国第五</dd></div></dl>"""

def competitions():
    tabs = '<div class="tabs" data-tabs hidden role="group" aria-label="选择赛季"><button type="button" aria-controls="season-2026" aria-pressed="true">2026 赛季</button><button type="button" aria-controls="season-future" aria-pressed="false">后续赛季</button></div>'
    content = tabs + f'<div id="season-2026">{competition_record()}{season_facts()}</div><div class="placeholder" id="season-future"><h3>后续赛季</h3><p>赛程、图集与战报将按赛季归档。</p>{link("competition-gallery.html","浏览现有影像")}</div>'
    layout('competition.html','赛事档案','按赛季浏览 CQuick 参赛记录、影像和战报。',heading('赛事档案','从现场照片找到参赛详情、纪实和赛季资料。','赛事')+section('赛季记录',content,section_id='archive'),'competition')
    detail = heading('2026 RoboCup 中国赛',EVENT,'赛事',('competition.html','赛事档案'))
    detail += f'<article class="wrap event-cover" data-reveal><figure class="frame" data-shared>{photo("cup",lazy=False)}<figcaption>2026 中国赛 · 队员、重庆大学校旗与参赛机器人</figcaption></figure><div><h2>参赛档案</h2><p>照片中的赛事背景板、校旗和三台机器人记录了 CQuick 的这次中国赛出征。</p><div class="actions">{action("news-detail.html","阅读赛场纪实",True)}<button class="button" type="button" data-open="event-facts" hidden>比赛资料 {ARROW}</button></div></div></article>'
    detail += section('参赛信息',season_facts(),section_id='details')
    detail += section('赛场与联调影像',gallery(['cup','field','warmup','repair']),link('competition-gallery.html','打开全部图集'))
    detail += f'<section class="season-finale" data-celebration><div class="finale-lights" aria-hidden="true"></div><div class="wrap"><p class="eyebrow">赛季集锦</p><h2>为每一次上场喝彩</h2>{action("news-detail.html","回看参赛纪实")} <button type="button" class="button button--primary" data-celebrate hidden aria-pressed="false">点亮赛场</button></div><canvas aria-hidden="true" hidden></canvas></section>'
    detail += drawer('event-facts','2026 中国赛资料',season_facts()+link('news-detail.html','阅读纪实'))
    layout('competition-events.html','2026 RoboCup 中国赛',EVENT,detail,'competition')
    categories = ['全部', '赛场', '联调', '实验室', '合影']
    filters = '<div class="tabs" data-filters hidden role="group" aria-label="筛选影像">' + ''.join(f'<button type="button" data-filter="{category}"{f' id="{category}"' if index else ""} aria-pressed="{str(index==0).lower()}">{category}</button>' for index,category in enumerate(categories)) + '</div><p class="filter-status" data-filter-status role="status"></p>'
    layout('competition-gallery.html','影像档案','按赛场、联调、实验室与合影浏览 CQuick 的实拍记录。',heading('影像档案','从赛场到实验室，按场景浏览照片与图注。','赛事',('competition.html','赛事档案'))+section('照片墙',filters+gallery([entry[0] for entry in GALLERY]),link('#practice-clips','看场地与实验室短片'),section_id='photos')+section('场地与实验室短片',clips(),section_id='practice-clips'),'competition')

def engineering():
    cards = [(f'tech-{key}.html', value[0], value[1]) for key,value in GROUPS.items()]
    hub = heading('技术研发','围绕一台上场比赛的机器人，理解感知、供电、控制和机械如何协同。','研发')
    hub += scroll_story('process','研发过程','一次动作如何完成','理解场上的信息怎样经过各组，最后变成真机动作。',ENGINEERING_STORY, skip=('technology.html','tech-rd.html#process'))
    hub += section('机器人与战术',tiles([('robot.html','机器人档案','旋转模型，查看部件与职责。'),('tactics.html','战术板','逐步播放三套足球机器人跑位。')]))
    hub += section('研发与协作组',tiles(cards))
    hub += section('作品集',portfolio(),'<span class="micro">点击姓名可查看成员介绍。</span>',section_id='portfolio')
    layout('technology.html','技术研发','机械、电控、硬件、算法与宣运分工。',hub,'engineering')
    for name,(title,description,image,widget,prompt) in GROUPS.items():
        back = ('technology.html','技术研发')
        content = heading(title,description,'研发',back)
        interactive = {'mechanical': model(), 'control': control_widget(), 'hardware': hardware_widget(), 'vision': vision_widget(), 'media': media_widget()}[name]
        summary, workflow = GROUP_DETAILS[name]
        content += section('我们负责什么',split(image,title,summary))
        content += section('工作过程',steps(workflow))
        content += section(widget, f'<div class="panel demo" data-reveal><p class="demo-intro">{prompt}</p>{interactive}</div>')
        layout(f'tech-{name}.html',title,description,content,'engineering',('robot-model.js',) if name=='mechanical' else ())
    process = heading('研发过程','从赛场问题出发，用真机和测试结果判断下一步。','研发',('technology.html','技术研发'))
    process += scroll_story('process','研发过程','从感知到验证','四个节点串起赛场与工位。',ENGINEERING_STORY, skip=('technology.html','tech-rd.html#process'))
    layout('tech-rd.html','研发过程','从需求到赛场验证。',process,'engineering')
    layout('robot.html','机器人档案','交互式查看人形足球机器人的部件与研发分工。',heading('机器人档案','旋转模型，查看人形足球机器人的关键模块。','研发',('technology.html','技术研发'))+section('探索机器人',f'<div class="panel demo">{model()}</div>')+section('各模块的研发分工',tiles(cards[:4])),'engineering',('robot-model.js',))
    tactic = (ROOT/'tools'/'tactics.html').read_text(encoding='utf-8')
    layout('tactics.html','战术板','边路推进、中路配合和高位逼抢的足球机器人示意回放。',heading('战术板','选择战术并逐步查看跑位与传球。','研发',('technology.html','技术研发'))+section('足球机器人战术演示',tactic),'engineering',('tactics.js',))

def model():
    buttons = ''.join(f'<button type="button" data-part="{key}" aria-pressed="{str(i==0).lower()}">{title}</button>' for i,(key,title) in enumerate([('vision','视觉'),('control','电控'),('hardware','硬件'),('mechanical','机械')]))
    return f'''<div class="model" data-model><div class="model-viewport" data-model-viewport>{photo('machine')}<p data-model-message>机器人实拍 · 加载后可操作示意模型</p></div>
    <div class="model-copy"><div class="tabs" data-model-options hidden aria-label="选择部件">{buttons}</div><h3 data-model-title aria-live="polite">视觉感知</h3><p data-model-copy>识别足球、球门和场上机器人，为定位与决策提供输入。</p>
    <div class="actions" data-model-options hidden><button type="button" class="button" data-explode aria-pressed="false">爆炸视图</button><button type="button" class="button" data-model-reset>恢复视角</button></div><p class="micro">外形与装配均为讲解示意。拖动旋转，双指或滚轮缩放。</p></div></div>'''

def control_widget():
    return '''<div class="engineering-demo" data-control>
     <div class="demo-output">
       <div class="step-figure" aria-hidden="true"><i></i><i></i></div>
       <canvas width="600" height="200" data-plot aria-label="步态示意曲线"></canvas>
     </div><label for="cadence">目标步频 <output data-frequency>1.4 Hz</output></label>
     <input type="range" id="cadence" min="0.6" max="2.4" step="0.1" value="1.4">
     <p class="micro">归一化示意曲线，用于说明周期变化。</p></div>'''

def tabbed(items, name):
    buttons = ''.join(f'<button type="button" aria-controls="{name}-{i}" aria-pressed="{str(i==0).lower()}">{label}</button>' for i,(label,_) in enumerate(items))
    blocks = ''.join(f'<div class="tab-panel" id="{name}-{i}">{content}</div>' for i,(_,content) in enumerate(items))
    return f'<div><div class="tabs" data-tabs hidden role="group" aria-label="切换演示">{buttons}</div>{blocks}</div>'

def hardware_widget():
    return tabbed([
        ('供电', '<div class="signal"><b>电池</b><span>→</span><b>电源管理</b><span>→</span><b>计算与驱动</b></div><p>电源管理为计算和动作模块分配供电。</p>'),
        ('信号', '<div class="signal"><b>传感器</b><span>→</span><b>计算单元</b><span>→</span><b>关节驱动</b></div><p>传感器提供状态输入，计算单元生成并下发指令。</p>'),
        ('反馈', '<div class="signal"><b>关节状态</b><span>→</span><b>控制器</b><span>→</span><b>动作修正</b></div><p>控制器读取状态反馈，并用于后续动作控制。</p>')], 'signal')

def vision_widget():
    options = [('目标检测','观察可见的足球和机器人。','detect'),('场地定位','结合已知场地线索估计位置。','locate'),('动作规划','选择下一步的行走路线。','plan')]
    return tabbed([(label,f'<figure class="vision-scene {css}">{photo("field")}<i aria-hidden="true"></i><figcaption>{description} <small>叠加效果为示意</small></figcaption></figure>') for label,description,css in options], 'vision')

def media_widget():
    return tabbed([('拍摄',figure('field')+'<p>记录场边列队、机器人状态和比赛中的关键时刻。</p>'),('整理',figure('cup')+'<p>为素材补充场景与文字说明，按主题选择赛照。</p>'),('发布','<p>把赛前、赛场与复盘组织成有完整上下文的战报。</p>'+link('news-detail.html','打开赛场纪实'))], 'media')

def steps(items):
    return '<ol class="steps">' + ''.join(f'<li data-reveal><h3>{title}</h3><p>{body}</p></li>' for title,body in items)+'</ol>'

def team_and_recruit():
    groups = [(f'tech-{key}.html',item[0],item[1]) for key,item in GROUPS.items()]
    team = heading('关于战队','CQuick 是重庆大学面向大学生足球机器人竞赛的跨学科团队。','战队')
    team += section('在赛场上验证工程能力',split('team','从实验室到足球场','队员分工完成结构、控制、电路与算法研发，并通过试验和机器人足球赛验证成果。',action('about-team.html','看看组别')))
    team += section('备赛日常',steps([
        ('实验室准备','在工位完成装配、硬件检查和程序调试。'),
        ('场地联调','把整机放到真实使用场景，观察运动和足球识别。'),
        ('赛后复盘','把现场表现和照片整理回档案，留下后续调试线索。')]),link('tech-rd.html','了解研发过程'))
    team += section('团队影像',gallery(['team','lab','workbench','group','pair']),link('about-gallery.html','打开战队图集'))
    members, roster = member_section()
    team += members
    layout('about.html','关于战队','认识重庆大学 CQuick 足球机器人战队。',team+roster,'team')
    layout('about-team.html','团队构成','认识 CQuick 的机械、电控、硬件、算法与宣运组。',heading('团队构成','五个组围绕机器人研发、比赛和战队传播协作。','战队',('about.html','关于战队'))+section('各组分工',tiles(groups)),'team')
    layout('about-gallery.html','团队影像','战队合影与实验室记录。',heading('团队影像','看看共同备赛和日常调试。','战队',('about.html','关于战队'))+section('战队和实验室',gallery(['team','lab','workbench','group','pair'])),'team')
    join = heading('加入 CQuick','面向重庆大学在校学生。初学者可以从真机和队内培训开始。','招新')
    join += section('选择方向',tiles([('join-roles.html','组别与要求','了解技术和宣运方向。'),('join-process.html','参与流程','查看各批次通常如何组织。')]))
    faqs = [('我可以报名吗？','招募面向重庆大学在校学生。'),('没有经验可以加入吗？','可以从组内带教、入门任务和真机训练开始。'),('什么时候开放报名？','具体时间和入口以各批次公开通知为准。')]
    join += section('第一次参加可以做什么',tiles([
        ('join-roles.html#technical','从测试和装配入手','跟随组内任务检查部件、复现一次测试或整理调试记录。'),
        ('join-roles.html#media-work','从拍摄和归档入手','给照片补图注、整理一次活动影像，或协助发布一篇纪实。')]))
    join += section('常见问题','<div class="faq">'+''.join(f'<details><summary>{q}</summary><p>{a}</p></details>' for q,a in faqs)+'</div>')
    layout('join.html','加入 CQuick','了解 CQuick 招新方向、要求、流程和常见问题。',join,'join')
    layout('join-roles.html','组别与要求','了解 CQuick 的五个招募方向。',heading('组别与要求','欢迎重庆大学在校学生选择自己感兴趣的方向。','招新',('join.html','加入 CQuick'))+section('技术方向',tiles(groups[:4]),section_id='technical')+section('宣运方向',tiles(groups[4:]),section_id='media-work'),'join')
    layout('join-process.html','参与流程','了解报名、交流、面试和入队流程。',heading('参与流程','各批次日期和报名入口以正式通知为准。','招新',('join.html','加入 CQuick'))+section('从了解方向到参加培训',steps([('阅读组别介绍','先了解各组工作、项目和参与方式。'),('按通知报名','开放报名后，按正式通知提交信息。'),('交流和面试','了解你希望参与的方向及团队协作方式。'),('入队与培训','按安排完成新成员训练。')])),'join')

def journal():
    entries = [('news-detail.html','2026 中国赛参赛纪实','比赛影像与参赛档案。'),('tech-rd.html','从场地到工位','看识别、运动与整机联调如何衔接。'),('about-gallery.html','队员与实验室记录','队伍合影、调试与工位协作。'),('join.html','长期招新指南','查看参与方向与招募流程。')]
    layout('news.html','战队动态','参赛纪实、团队影像与招新信息。',heading('战队动态','赛场记录、研发过程和团队影像。','动态')+section('近期内容',tiles(entries))+follow_section(),'journal')
    body = heading('2026 中国赛参赛纪实',EVENT,'动态',('news.html','战队动态'))
    body += '<article class="wrap prose"><p class="eyebrow">2026 · 参赛记录</p>'+figure('cup','合影中可见赛事背景板、重庆大学校旗和三台穿黄色球衣的机器人。')+"""<h2>队员和机器人一起入镜</h2><p>照片背景写着「2026 中国机器人大赛暨 RoboCup 机器人世界杯中国赛」。队员展开重庆大学校旗，三台机器人并排站在前方。这张合影构成目前赛事档案中能与 2026 中国赛直接对应的现场记录。</p><h2>从场地联调看比赛准备</h2><p>另一组场地照片里，足球、机器人和白色场地线同时出现。这类场景便于队员观察机器人接近球和在边线附近动作的情况。更多场地测试和实验室照片已按场景整理。</p>"""+figure('warmup','场地联调影像 · 足球靠近边线，机器人和队员同框。')+"""<h2>继续查看原始影像</h2><p>照片墙提供赛场、联调、实验室和合影四类实拍。赛事档案记录本次中国赛的名次与赛场影像，后续素材可以继续补进同一赛季。</p>"""+link('competition-events.html','查看参赛档案')+'  '+link('competition-gallery.html','打开照片墙')+'</article>'
    layout('news-detail.html','2026 中国赛参赛纪实',EVENT,body,'journal')

home()
competitions()
engineering()
team_and_recruit()
journal()
layout('404.html','页面未找到','返回 CQuick 官网首页。',heading('页面未找到','你可以返回首页，或进入赛事和研发栏目。','CQuick')+section('继续浏览',tiles([('index.html','返回首页',''),('competition.html','赛事档案',''),('technology.html','技术研发','')])),'')
