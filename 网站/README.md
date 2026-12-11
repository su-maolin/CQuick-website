# CQuick 官网维护

使用本地 HTTP 服务打开网站可体验跨页动画。在本目录运行 `python -m http.server 8765`，然后访问 [本地首页](http://127.0.0.1:8765/index.html)。也可以直接打开 `index.html` 浏览。

修改内容后运行 `python tools/build.py` 重新生成页面。共享布局与栏目由 `tools/build.py` 输出。首屏照片、图注、影像分类、短片、赛事及研发滚动章节和组页内容由 `tools/editorial.py` 管理。

- 首屏每张图同时更新标题、图注和目标链接。缩略图与主图都放在 `assets/spectrum/`。主图尺寸在生成器的 `PHOTO_SIZES` 中维护。
- 新照片在 `GALLERY` 中补场景和图注。按赛场、联调、实验室、合影分类。只有确认赛事归属的素材写入具体赛季。短片用原素材剪出的静音视频和封面，按场地与实验室内容展示。
- 2026 赛果、比赛视频和后续赛季在 `competitions()` 中维护，参赛纪实在 `journal()` 中更新。招新批次、正式报名链接和公开联系方式在 `team_and_recruit()` 中维护。
- 成员名单由 `tools/import_members.py` 从交接包根目录的 `*人员信息*.xlsx`（问卷导出）生成：同一组内同名只保留最后一次提交，同一个人可以同时出现在多个组；组内组长始终排在最前，其余成员按姓名拼音首字母排序（首字母表 `tools/pinyin_initials.json` 已预生成，不需要安装 pypinyin）。照片下载后裁成 480×640 和 240×320 存到 `assets/spectrum/members/`，并重写 `tools/roster.py`。导入进度记录在 `tools/imported.json`（每组已录入的最大序号），下次运行只处理序号更大的新提交，已录入成员的 id 和照片保持不变。有新一批提交时，把 xlsx 放进根目录再运行 `python tools/import_members.py`。`ROSTER` 每行是成员 id、姓名、职务、专业、简介、组别、是否在战队页展示；战队页只列展示为 `True` 的组长，「全体成员列表」浮层按组别汇总全部成员。
- 指导老师不在问卷名单里，单独在 `tools/editorial.py` 的 `ADVISOR` 中维护（照片为 `assets/spectrum/members/advisor.webp`）；重新运行导入脚本不会覆盖它。
- 往届成员在 `tools/editorial.py` 的 `ALUMNI` 中维护：id、姓名、原组别、专业、离队时间（年份，或「更早」）、是否曾任组长；同一人在多个组时原组别写成元组，如 ('机械组', '电控组')；原组别留空表示战队雏形期这类无具体组别的早期成员，显示为「早期成员」并固定排在最后。照片放在 `assets/spectrum/members/<id>.webp` 和 `<id>-thumb.webp`，成员介绍末尾的「往届成员」卡片会列出全部。列表按离队年份从晚到早排序，同一年组长在前、其余按姓名首字母；「更早」排在最后。
- 顶部导航在子页面显示为「栏目 - 子页名称」（如「研发 - 战术板」），对照关系在 `tools/build.py` 的 `NAV_SUB` 中维护；新增子页面时在这里补一行，否则只显示栏目名。
- 「动态」页底部的「关注我们」在 `tools/editorial.py` 的 `FOLLOW` 中维护：平台名、账号名、ID 说明、头像图（留空则用品牌色字母）、链接、品牌色、字母。没有可跳转链接的平台（如微信公众号）填 `copy`，按钮会变成复制 ID。
- 研发页「作品集」在 `tools/editorial.py` 的 `PORTFOLIO` 中维护，每行依次是展示图、作品名称、赛季与获奖、简介、设计人员。设计人员填 `tools/roster.py` 里的成员 id，也可以填 `ALUMNI` 里的往届 id（如 alumni-01），页面只显示姓名，点击会打开对应名单并定位、短暂高亮该成员。
- 站点是浅色主题：白色背景、标题用「深蓝→荧光绿」的对角渐变（`--heading-grad`）、正文黑字，灰色 CQuick logo 以 `position:fixed` 衬在内容下方。配色变量和覆盖规则集中在 `experience.css` 末尾的 `Light theme` 段，战术板在 `widgets.css` 末尾。
- 全站交互样式在 `assets/spectrum/experience.css`。首屏、滚动章节、浮层和赛季庆祝由 `assets/spectrum/experience.js` 管理。跨页类型和封面衔接由 `assets/spectrum/route-motion.js` 决定。
- 页面引用的样式和脚本链接自带内容哈希（`?v=…`），避免浏览器拿旧缓存。所以改完 CSS 或 JS 也要运行 `python tools/build.py`，页面才会指向新文件；只替换 CSS 文件而不重新生成，访客仍可能看到旧样式。
- 战术板模板为 `tools/tactics.html`。机器人档案使用结构示意模型。要修改模型，可以安装 `three@0.187.0` 与 `esbuild@0.28.2`，然后运行 `node node_modules/esbuild/bin/esbuild tools/robot-model.mjs --bundle --minify --format=iife --legal-comments=inline --outfile=assets/spectrum/robot-model.js`。
