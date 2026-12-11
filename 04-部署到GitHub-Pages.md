# 部署到 GitHub Pages

网站是纯静态页，放在 GitHub Pages 上即可通过一个公开链接访问。仓库根目录是交接包本身，`网站/` 是站点内容，`.github/workflows/pages.yml` 会在每次推送后自动发布它。

## 一、准备

- 一个 GitHub 账号（免费）。
- 一台装了 Git 的电脑：Windows 建议装 [Git for Windows](https://git-scm.com/download/win)，或者用图形化的 [GitHub Desktop](https://desktop.github.com/)。
- 仓库必须是 **Public**（免费账号的 Pages 只对公开仓库开放）。

## 二、新建仓库并推送

1. 在 GitHub 点 **New repository**，仓库名例如 `cquick-site`，选 **Public**，不要勾选自动生成 README。
2. 在交接包目录（能看见 `网站`、`00-先读我.md` 的这一层）打开 Git Bash 或终端，依次执行：

```bash
git init
git add .
git commit -m "CQuick 官网初始版本"
git branch -M main
git remote add origin https://github.com/<你的用户名>/cquick-site.git
git push -u origin main
```

第一次推送会要求登录，按浏览器提示授权即可。

## 三、开启 Pages

1. 打开仓库的 **Settings → Pages**。
2. **Build and deployment → Source** 选 **GitHub Actions**（不要选 Deploy from a branch）。
3. 回到 **Actions** 页，能看到 `Deploy CQuick site to GitHub Pages` 正在运行；第一次大约 1 分钟。
4. 运行完成后，Pages 页面会显示站点地址，形如：

```
https://<你的用户名>.github.io/cquick-site/
```

这就是可以发给队友的链接。站点内所有链接都是相对路径，放在 `/<仓库名>/` 下也能正常工作。

## 四、日常更新

改内容 → 本地重新生成 → 推送，GitHub 会自动重新部署：

```bash
# 1. 改 tools/editorial.py、tools/roster.py 等
cd 网站
python tools/build.py        # 重新生成 HTML
cd ..

# 2. 本地预览（可选）
cd 网站 && python -m http.server 8765

# 3. 推送
git add -A
git commit -m "更新成员名单"
git push
```

推送后 1–2 分钟自动上线，进度可以在仓库的 **Actions** 页看到。

## 五、让队友一起维护

- **加协作者**：仓库 **Settings → Collaborators → Add people**，对方接受后就能直接推送。
- 或者让队友 **Fork** 仓库、改完提 Pull Request，由你合并。

## 六、常见问题

| 现象 | 处理 |
| --- | --- |
| 打开链接 404 | 确认 Settings → Pages 的 Source 是 **GitHub Actions**；确认仓库是 Public；首次部署等 1–2 分钟 |
| Actions 里 workflow 失败 | 点开失败的步骤看日志；多数是 `网站` 目录被改名或删除 |
| 页面样式是旧的 | 浏览器缓存，按 Ctrl+F5；或等 CDN 刷新（通常几十秒） |
| 链接里的中文变成 `%E7%AB%99...` | 正常现象，浏览器会自动解码 |
| 想用自己的域名 | Settings → Pages → Custom domain 填域名，再按提示配置 DNS |
| 仓库太大 | 当前整站约 10 MB；单个文件不要超过 100 MB（视频建议压到 10 MB 以内） |
| 人员信息表会被上传吗 | 不会。根目录的 `*.xlsx` 问卷导出已写进 `.gitignore`，里面有姓名、专业、IP 等个人信息，不进公开仓库；名单本身已生成在 `tools/roster.py` 里，站点构建不依赖这些表 |

## 七、不用 Git 的替代方案

装 GitHub Desktop 后：**Add local repository** 选交接包目录 → Publish repository（选 Public）→ 之后每次改动在左下角填一句说明点 **Commit to main → Push origin**。其余步骤（开启 Pages）完全一样。
