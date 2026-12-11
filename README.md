# 齐卓旭（Zhuoxu Qi）个人学术主页

这是齐卓旭的[个人学术主页](https://qi-zhuoxu.github.io/)源码。网站采用原生 HTML、CSS 和 JavaScript，由 GitHub Pages 托管生成后的 HTML。原 AcademicPages 站点的论文和专利详情页路径继续有效。

## 1. 本地预览（Mac）

从 Git 仓库根目录生成并预览网站。

```bash
python3 build.py
python3 -m http.server 8000 --bind 127.0.0.1
```

Chrome 打开 <http://127.0.0.1:8000/>。本地预览通过 HTTP 加载 `/assets/` 等根目录相对路径。使用 Ctrl+C 停止预览服务。

## 2. GitHub Pages 发布

仓库的 GitHub Pages 使用 **Deploy from a branch**，发布源为 `master` 的 `/(root)`。根目录中的 `.nojekyll` 使 Pages 直接发布生成文件。日常维护在本地更新结构化数据，运行 `build.py`，预览并审阅差异，再将结构化数据及生成文件一起提交和推送。推送后核对 GitHub 的 Pages 部署状态及线上变更。

## 3. 后续维护（主要修改 4 个 JSON 文件）

| 文件 | 功能 |
|---|---|
| `content/profile.json` | 姓名、现职、单位、邮箱、介绍、教育履历、学术链接、News、精选成果 slug、科研和实践经历、更新时间 |
| `content/publications.json` | 论文、会议论文、专利的标题、作者、类别、期刊、卷页、链接、简要介绍、日期、主题等 |
| `content/research.json` | 研究方向、主题说明、关键词及关联论文 |
| `content/honors.json` | 奖项、日期、获奖项目、授奖单位、个人/团队获奖类型 |
| `assets/site.css` | 页面布局、颜色、字体及手机端、打印样式 |
| `assets/site.js` | 手机菜单、论文搜索和筛选、CV 打印 |
| `build.py` | 将上述数据生成 HTML；使用 Python 3 标准库，无需安装依赖 |

例如新增论文：复制 `publications.json` 内相同类型的记录，修改标题、作者顺序、`authorship`、`category`、`date`、`year`、`venue`、`pubnote`、`paperurl`、`summary`，设置唯一的 `slug` 以及与之对应的 `/publication/slug/` 路径。`category` 使用 `lead_articles`（第一/通讯）、`coauthored_articles`（其他合作）、`conference_papers`（会议）、`patents`（授权发明专利）；`theme` 可使用研究方向中的 ID。需要出现在主页精选时，在 `profile.json` 的 `featured` 中加入该 slug；需要显示新闻时修改 `news`。

修改后在根目录运行：

```bash
python3 build.py
```

脚本重新生成主要页面、详情页、站点地图和跳转页。首页成果统计自动从列表计算；CV、成果列表和详情页同步更新。然后用本地 HTTP 服务预览，并提交 JSON、生成的 HTML 等所有变更。建议不直接手动编辑生成的 HTML，避免下一次运行 `build.py` 覆盖修改。若移除某条记录，手动清理旧详情目录，并确认是否需要保留跳转链接。

## 4. 待补充的资料与来源说明

- 新学校的官方工作邮箱：暂保留原主页及 2026 年论文所载 `qizhuoxu@seu.edu.cn`。若该邮箱已失效，请在 `profile.json` 更新后重新生成。
- 学校/学院/系的正式英文名称；目前使用 `School of Architecture`、`Department of Urban and Rural Planning`、`Xi’an University of Architecture and Technology`。
- 入职、博士毕业的具体年月。当前仅使用年份/Current，不补造具体月份；`2022–2026` 博士期间的终止年份为根据本次信息所作的默认判断。
- WAF China 2022 证书授予设计组织，未列个人姓名；页面归入项目团队荣誉，不作为个人一等奖。
- 原网页的期刊审稿、科研参与和设计实践经历沿用。需要新增主持课题、教学、招生、职务或学术服务时，应提供准确材料后再添加。
- 英文姓名调整为论文中使用的 `Zhuoxu Qi`；如更偏好 `Qi Zhuoxu`，可在 `profile.json` 中更改。

**不随网站发布**：上传的全文论文、专利证书和获奖证书（版权和不必要的个人信息考虑）。仅保留书目信息、已公开 DOI/来源链接及必要摘要。原模板的示例教学、博客、样例 PDF 等非个人学术内容未迁入；现有真实的 19 个论文/专利详情页地址均保留，另增加 2 个详情页。

## 5. 发布核查

核对首页的姓名、职称与成果统计，并打开 Research、Publications、Patents、Honors、CV 和本次修改涉及的详情页。检查旧链接、论文检索与筛选、手机菜单和 CV 打印。GitHub Pages 部署记录应与本次提交一致。
