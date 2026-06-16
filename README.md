# 2026 高考专业 AI 风险与就业分析

> 教育部 875 个本科专业 × AI 替代风险 × 麦可思就业数据 — 帮家长和学生看清每个专业的真实前景

**在线访问**: [https://你的用户名.github.io/gaokao-major-ai/](https://你的用户名.github.io/gaokao-major-ai/)

---

## 📋 目录

- [功能介绍](#-功能介绍)
- [5 分钟部署到 GitHub Pages](#-5-分钟部署到-github-pages)
- [每年如何更新](#-每年如何更新)
- [本地开发预览](#-本地开发预览)
- [项目结构](#-项目结构)
- [数据说明](#-数据说明)
- [引用与版权](#-引用与版权)

---

## ✨ 功能介绍

| 功能 | 说明 |
|------|------|
| 🔍 全部 875 专业 | 支持名称/代码搜索、学科门类/风险/就业状态筛选、任意列排序 |
| 📊 风险榜单 | AI 替代风险最高/最低各 100 个专业 |
| 💡 关键洞察 | 双重警示(高风险+红牌) 、双重利好(低风险+绿牌)、高薪 Top10 |
| ⚖️ 专业对比 | 选 2-3 个专业并排比较所有维度 |
| 📥 数据下载 | CSV / JSON 完整数据 |
| 📱 移动端友好 | 微信直接打开可用(纯静态 HTML,无需安装 App) |

---

## 🚀 5 分钟部署到 GitHub Pages

### 第一步:Fork 这个仓库

1. 点击右上角 **Fork**
2. 仓库名可以保持 `gaokao-major-ai`,或改成你喜欢的名字

### 第二步:开启 GitHub Pages

1. 进入你 fork 后的仓库 → **Settings** → **Pages**
2. Source 选 **GitHub Actions**
3. 保存

### 第三步:手动触发一次部署

1. 点 **Actions** 标签
2. 找左侧 「年度数据自动更新」
3. 点 **Run workflow** → **Run workflow**
4. 等 1-2 分钟,部署完成
5. 回到 **Settings → Pages** 就能看到你的网站链接

**你的链接格式**: `https://你的GitHub用户名.github.io/gaokao-major-ai/`

---

## 🔄 每年如何更新

### 方式一:自动更新(推荐,零操作)

仓库已配置 **每年 5 月 1 日自动运行**。

教育部通常 4 月发布新目录,麦可思 6-7 月发布就业报告。自动化脚本会:
1. 重新解析教育部 PDF
2. 整合新的就业数据
3. 重新计算 AI 风险评分
4. 生成新旧对比 diff 报告
5. 自动 commit + 部署

**你只需要确保 GitHub Actions 保持开启状态。**

### 方式二:手动更新(有新 PDF 时)

1. 下载教育部最新 PDF
2. 进入 Actions → **年度数据自动更新**
3. 点 **Run workflow**
4. 填入 PDF 下载链接(可选)
5. 运行

### 方式三:本地更新(需要 Python)

```bash
# 1. 克隆你的仓库
git clone https://github.com/你的用户名/gaokao-major-ai.git
cd gaokao-major-ai

# 2. 安装依赖
pip install pypdf pdfplumber

# 3. 替换 data/latest_catalog.pdf 为最新版
# 4. 运行更新
python scripts/parse_pdf.py
python scripts/build_data.py
python scripts/gen_diff.py

# 5. 推送
git add .
git commit -m "chore: 手动更新 YYYY 年数据"
git push
```

---

## 💻 本地开发预览

> ⚠️ 不能直接双击 HTML 打开,浏览器 CORS 策略会阻止读取 JSON。需要一个简单 HTTP 服务器。

```bash
# Python (推荐)
cd gaokao-major-ai
python -m http.server 8000
# 打开 http://localhost:8000

# Node.js
npx serve .

# VS Code
安装 Live Server 插件,右键 index.html → Open with Live Server
```

---

## 📁 项目结构

```
gaokao-major-ai/
├── index.html              # 首页:KPI + 学科门类 + 快速入口
├── majors.html             # 全部专业(搜索/筛选/排序)
├── rankings.html           # 风险榜单(Top100 高风险 + Top100 安全)
├── insights.html           # 关键洞察(双重警示/利好/高薪/学科对比)
├── compare.html            # 专业对比工具
├── downloads.html          # 数据下载(CSV/JSON)
├── methodology.html        # 方法与数据源
├── assets/
│   ├── style.css           # 统一样式(移动端友好)
│   ├── majors.js           # 数据加载/搜索/排序工具函数
│   ├── majors_data.json    # 875 专业完整 JSON 数据
│   ├── majors_data.csv     # 全量 CSV
│   ├── 高风险专业Top100.csv
│   └── 低风险专业Top100.csv
├── scripts/
│   ├── parse_pdf.py        # 解析教育部 PDF → JSON
│   ├── build_data.py       # 生成前端 JSON / CSV
│   └── gen_diff.py         # 生成年度 diff 报告
├── data/
│   ├── majors_full.json    # 原始解析结果
│   ├── analysis_result.json # 带评分的分析结果
│   ├── archive/            # 历年数据归档
│   └── diff_YYYY.md        # 年度 diff 报告
├── .github/workflows/
│   └── update.yml          # 年度自动更新 workflow
└── README.md
```

---

## 📊 数据说明

### AI 风险评分 (0-100)

| 分段 | 等级 | 说明 |
|------|------|------|
| 0-39 | 🟢 低风险 | AI 短期内难以替代核心技能 |
| 40-69 | 🟡 中等 | 部分可被 AI 辅助,需主动学习 |
| 70-100 | 🔴 高风险 | 核心工作正被 AI 直接替代 |

### 就业状态来源

- 红牌:就业率低、薪资低、满意度低 (麦可思)
- 黄牌:就业情况较差,需关注 (麦可思)
- 绿牌:就业率高、薪资高、满意度高 (麦可思)
- 中性:暂无明确信号

---

## 📜 引用与版权

本项目采用 **CC BY 4.0** 协议开源。

**引用格式:**
```
高考专业 AI 风险与就业分析 (2026.v1). GitHub. https://你的域名/
数据来源:教育部 2026 本科专业目录、麦可思 MyCOS 2024-2025 报告
```

允许:教育/研究/自媒体/家长会材料。禁止:商业付费转售、欺骗性招生宣传。

---

## 🙋 FAQ

**Q: 网站可以直接分享给家长吗?**
A: 可以。GitHub Pages 链接在微信/浏览器中都能直接打开,无需注册账号。

**Q: 数据会自动更新吗?**
A: 是的。每年 5 月 1 日自动运行。你也可以随时手动触发。

**Q: 可以 fork 后二次分发吗?**
A: 可以,遵守 CC BY 4.0 协议即可,保留来源说明。

**Q: 想加自己学校的数据/地区数据怎么做?**
A: 修改 `assets/majors_data.json` 中的 `employment_card` 字段,加入你的数据源。
