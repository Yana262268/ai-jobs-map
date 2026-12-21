# AI行业找工地图 · TieAi Jobs

打开 `dist/index.html` 即可浏览，搜索、筛选、公司库和收藏在本机完成。打开招聘原文时需要联网。收藏和主题保存在当前浏览器、当前站点下，换设备或从本地文件切到在线地址时不会同步。

## 如何找工作

- 搜索框支持职位、技能、公司和空格分隔的多个关键词。例如输入 Agent，选上海和实习。找非技术岗位时，可同时勾选运营内容、市场营销、销售商务。
- “国内”和“海外”按来源和地点归类。“远程”可以和这两组重叠，申请前需要核对允许工作的国家、时区与身份要求。
- 在公司库点公司名即可浏览对应的职位。选择国内实习或海外实习后，可进一步选择有明确地点的城市。跨国多地招聘的职位可以在两个地区出现。点击岗位打开详情，通过原文或招聘方入口投递。本站不收简历。
- 日期区分发布、更新、收录和来源核验。“近 3 天”包括北京时间今天和前两天。没有日期的记录会保留在不限时间的列表中。

## 站长资料 · 不在网页展示

2026 年 12 月 21 日的快照包含 4,160 条机会，涉及 488 家公司或团队，587 条实习。其中 11 个校招项目按其他岗位归类。招聘状态、薪资单位、申请资格和截止日期以招聘方的最新说明为准。

| 信息源 | 条数 | 抽取范围 |
| --- | ---: | --- |
| [Ivyea](https://jobs.ivyea.com) | 1,169 | 所选公司页，7 条配有工作概要和招聘方直达链接 |
| [Offer岛](https://offerdao.ai) | 236 | 授权搜索接口前 8 页 |
| [DataHub](https://datahub.ac.cn/ai-jobs) | 3 | 人工核对的原文链接，需手工维护 |
| [Bonjour](https://bonjour.bio/jobs-mapping) | 24 | 创业团队公开招聘列表 |
| [DINQ](https://jobs.dinq.me) | 0 | 仅作地图参考，无岗位入库 |
| [能工智人](https://findaijobs.cn) | 11 | 校招项目，每个项目可能有多个岗位 |
| [JDWatch](https://www.jdwatch.work) | 50 | 首页带日期的技术职位 |
| [AI Human Jobs](https://aihumanjobs.com) | 390 | 首页与 Anthropic 公司页 |
| [AIJobs](https://aijobs.ai) | 17 | 首页与职位列表 |
| [AIVacancy](https://aivacancy.io) | 472 | 首页与职位列表 |
| [腾讯官方招聘](https://careers.tencent.com) | 623 | 混元、元宝、大模型、AI、Agent、MAAS、TokenHub 七组关键词分页检索，按职位及职责筛选 |
| [字节 Seed 官方招聘](https://seed.bytedance.com/zh/career) | 20 | 中英文招聘页公开展示的热门职位，含国内及海外实习，非字节全量职位 |
| [百度官方招聘](https://talent.baidu.com/jobs/list?recruitType=SOCIAL) | 34 | 社招、校招、实习列表各首屏，加 8 个已核验详情页，非百度全量职位 |
| [美团官方招聘](https://zhaopin.meituan.com) | 1,031 | AI、大模型、智能体、机器学习、多模态五组关键词分页检索，按在招状态与职责筛选 |
| [京东官方招聘](https://zhaopin.jd.com) | 10 | 12 个公开详情页中仍有效且涉及 AI 的岗位，非京东全量职位 |
| [小米官方招聘](https://xiaomi.jobs.f.mioffice.cn) | 8 | 11 个公开详情页中仍有效且涉及 AI 的岗位，含实习、校招与社招，非小米全量职位 |

另外，通过 Greenhouse 及 Ashby 的公开招聘接口补充海外实习。Waymo 41 条、Verkada 6 条、Figure AI 8 条、Scale AI 2 条、Mistral AI 5 条。最新数量可运行 `python3 scripts/verify.py` 查看。

六个官方来源去重后共保留 1,726 条。腾讯的公开接口含有效状态和更新时间，按有效状态筛选；Seed 没有公开发布日期，保持日期为空；百度详情页以实际 jobId 建立链接并核对有效状态。只因任职要求提到 AI、而职位及职责不涉及 AI 的条目不会从这六个来源入库。部分官方页面仅展示精选或首屏数据，不代表该公司全部在招岗位。阿里等尚未完成可靠接入的来源未计入本批。

页面保留投递或职位原文链接。网页不显示来源名称；维护者可以在本文件及 scripts/state.json 查看来源与覆盖范围。公开仓库包含这些维护资料。程序按链接或标准化后的公司、职称、地点组合去重，优先保留官方记录，再比较薪资和日期。排除来源日期超过 180 天的记录。名称别名、同名团队、地点写法和关键词分类会影响统计，索引只覆盖所选页面。没有逐条确认所有来源的在招状态。

## 手动更新

网页使用静态快照。更新本地数据后重新发布 dist 才会改变在线版本。更新需要 Python 3.9 或更高版本、curl、lxml 和网络。首次运行可在项目根目录建立虚拟环境。

```sh
python3 -m venv .venv
.venv/bin/python -m pip install -r requirements.txt
.venv/bin/python scripts/refresh.py
.venv/bin/python scripts/verify.py --today
.venv/bin/python scripts/build.py
```

六个大厂的官方来源由 `scripts/official.py` 解析。GitHub Actions 每日按北京时间 12:00（UTC 04:00）触发更新并发布 Pages；平台排队可能延迟实际开始时间。仅更新官方来源可运行 `python3 scripts/refresh.py --only-official`，其余来源保留上次数据及核验时间。修改解析器后运行 `python3 -m unittest discover -s scripts -p test_official.py`，验证分页、关闭岗位、详情 ID、城市类型和缺失日期等情况。

Offer岛优先读取环境变量 `OFFERDAO_API_KEY`，也可以使用本机 `~/.offerdao/config.json` 的 apiKey。可以传 `--skip-offer` 跳过请求并沿用上次数据。密钥只供更新脚本使用，请勿放进网页、发布目录或 Git。

检查脚本末尾的 issues 和各站条数。某来源没有取得新记录或解析失败时，脚本会丢弃该来源本次未完成的数据，尽量复用上次结果并标记缓存，保留旧核验时间。`scope` 说明有意限定的覆盖范围，`partial` 标记采集异常，不能混为一谈。全站没有成功获取任何动态数据、合计少于 50 条或总数下降超过 30% 时脚本停止写入。DataHub 三条样本和核验日期在脚本中明确列出。更新与校验详见 REFRESH.md。若来源调整页面结构，请核对对应解析函数。请遵循各来源使用规则和接口权限。

## 文件与视觉

- `src/index.html` 是页面模板；`scripts/build.py` 将样式、脚本、岗位数据和标志内嵌为自包含的 `dist/index.html`，避免依赖多个文件分别加载。首页预先呈现 16 条岗位，脚本尚未运行时仍可打开这些岗位的原文。`dist/main.css`、`app.js`、`data.js` 保留为维护文件；发布时将 dist 目录作为静态网站根目录。
- `dist/sky.js` 绘制日夜两套像素天际线、纸飞机和围巾猫。窄屏将筛选栏收进弹层，保留搜索和地区切换。
- `dist/logos` 内公司标志来自 @lobehub/icons-static-svg 1.107.0，附 LICENSE.txt。商标归原权利人所有。
- `scripts/refresh.py` 可在本机或 GitHub Actions 运行。Pages 公开站点只发布 `dist`。
- GitHub Pages 预览版独立于旧 Sites 托管。发布预览不修改 `jobs.yanaaa.top` 的解析；只有完成单独确认与验证后才迁移自定义域名。
