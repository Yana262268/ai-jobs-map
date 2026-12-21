# AI行业找工地图更新流程

GitHub Pages 预览从 main 分支的 dist 发布，流程为 `.github/workflows/publish.yml`。每天 UTC 04:00（北京时间 12:00）触发；GitHub 排队可能使开始时间延后。可以在 Actions 手动运行 Refresh jobs and publish Pages。首次 push 发布已验证的当前快照，定时或手动运行才采集新数据。

1. 安装 Python 3.12、curl 和 requirements.txt 中的 lxml。执行 `python -m unittest discover -s scripts -p test_official.py`。
2. 执行 `python scripts/refresh.py --skip-offer`。包括现有公开聚合页、海外企业招聘接口，以及腾讯、字节 Seed、百度、美团、京东、小米官方来源。各来源覆盖范围见 README 与 scripts/state.json。精选页或首屏不代表全量。Offer岛在无凭证的自动流程中沿用上次记录，保持其旧核验时间。本机可配置授权密钥后单独更新；不要将密钥提交到仓库。
3. 执行 `python scripts/verify.py --today`。检查 issues、分站数量和缓存状态。解析失败会丢弃该来源本次未完成的数据，沿用上批及旧核验时间；严重总量下降或全站动态采集失败会终止更新。无日期记录不得填入当天日期；采集时间不等于发布时间。
4. 校验通过后执行 `python scripts/build.py`，将页面与数据打包为自包含的 dist/index.html。一起提交 dist/index.html、dist/data.js 与 scripts/state.json，并通过同一次 workflow 发布 dist。解析器改动需覆盖分页、岗位状态、详情 ID、城市、类型和日期的测试。不要发布本机配置、凭证、缓存、临时研究文件或 .openai 元数据。
5. 在 Actions 确认部署成功，从公开预览 URL 读取首页和 data.js，核对日期与条数，抽查搜索、实习城市、近 3 天和原文投递链接。失败时保留上次可用部署并说明具体原因。

本流程只管理 GitHub Pages 预览。当前 `jobs.yanaaa.top` 的 DNS 尚未切换，旧 Sites 域名的拦截不会因预览发布自动消失。不要修改其他子域名或站点。迁移正式域名时另行核对 DNS、GitHub 自定义域名绑定、证书及大陆和微信实际访问。
