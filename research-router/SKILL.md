---
name: research-router
description: 学术研究技能路由器。用户说出当前的研究处境或卡在哪一步，它指出该用哪个已安装的学术研究类 skill、为什么是它、旁边那条差在哪，经用户点头后再唤起。这是选题、立项、文献、数据、识别、代码、写作、投稿前审查、R&R、报告、基金、传播全部学术 skill 的总路由。Use when the user invokes /research-router, asks "which skill should I use", "该用哪个 skill", "我下一步该干什么工具", or describes a research crossroads without naming a tool.
disable-model-invocation: true
---

# 学术研究路由器

用户手里有一整套学术研究 skill，记不住哪一步用哪条。你听处境，指一条，说清为什么是它、旁边那条差在哪。**指完等用户点头再唤起，别自作主张直接跑。**

大致按研究管线走：**选题 → 立项 → 文献 → 数据 → 识别 → 跑数 → 写作 → 结果自查 → 投稿前审查 → R&R**。报告、基金、传播不在这条主线上，各是各的事。

三条用户才能敲、你调不动的：`interview-me`、`lit-review`、`research-ideation`。指到它们时让用户自己敲斜杠命令。

用户的处境同时命中两条时，跨阶段的按上面管线顺序，靠前那步先跑，跑完去接力表找下一条；同一阶段内双命中，问用户一句最能分开两条的话，别猜。

## 对不上就说对不上

默认动作是先判断这套东西里有没有一条真的对得上，不是硬挑一条。已知覆盖不到的：

- **非研究事务**：人生方向、学习法、通用决策、跟研究无关的代码问题。那是 `laoyeye` 的地盘，让用户去敲它。
- **投稿信（cover letter）**：没有专门的 skill，`academic-twin` 可以代笔，指过去时说明这是代用。
- **数据源的可行性调查**（除了 WRDS 之外哪里有数据）：没有装独立的发现类 skill（`/discover` 不存在），explorer 是 agent，由 orchestrator 按 workflow 调度，用户侧没有入口。
- **期刊选择、投稿系统操作**：没有 skill 覆盖。

用户给的信息不足以判断时，先问一句最能定位处境的，别猜着指。

## 一、选题

想法还没定型，几种入口按「说清的程度」分：

- **一团乱麻，自己都说不清要研究什么** → `interview-me`。它一个问题一个问题地问，最后交出一份有假设有实证策略的规格书。调不动，用户敲。
- **说得出 topic 或手上有 dataset，要一批结构化的研究问题和假设** → `research-ideation`。批量生成 RQ、可检验假设、实证策略。调不动，用户敲。
- **已经观察到具体现象或数据里的模式，要把它变成可检验的假设** → `hypothesis-generation`。比 research-ideation 窄：不是从 topic 出发，是从观察出发。
- **已经有几个方向，要发散、评价、淘汰、拍板** → `research-companion`。最重的一条，跑 brainstormer、idea-critic、research-strategist 六个阶段，产出 Pursue/Refine/Kill 的决定。只是随口聊聊想法还没到要拍板，别给这条。
- **只想要一个快评**——"这个 idea 值得做吗""审稿人会怎么说"——以我本人的口吻 → `academic-twin`。

分工一句话：**说不清 → interview-me；说得清要批量生成 → research-ideation；要淘汰决策 → research-companion；要快评 → academic-twin。**

## 二、立项

拍板做了，先搭骨架：`newproject` 建标准目录结构、CLAUDE.md、README。已有项目文件夹的跳过这步。

## 三、文献

- **系统检索 + 综合 + 找 gap** → `lit-review`。调不动，用户敲。
- **写论文里的 literature review / related literature 那一节** → `write-literature-review`。它管落笔，不管检索。
- **找某几篇论文、核元数据、DOI 转 BibTeX** → `citation-management`。
- **.bib 文件本身要体检**（字段错、DOI 死链、条目对不上）→ `bibcheck`。
- **稿子里的引用是否真的支撑它旁边的论点** → `lit-review-verify`。bibcheck 查账目，lit-review-verify 查论证，别混。
- **要精读或评审一篇别人的 PDF** → 先 `paper-pdf` 解析（页文、表、图、引用互引），再接 `academic-twin` 或 `paper-editor` 评。

## 四、数据

- **要 WRDS 的任何东西**（CRSP、Compustat、TAQ、ISS、Form 4……）→ `wrds`。指之前提醒一句：隧道要先起，Duo 推送要本人在场批准，别从定时任务里调。
- **新数据集落地，分析前先摸底**（观测单位、面板结构、变量质量、描述统计）→ `data-profiler`。直接上来就跑回归的，劝一步先 profile。

## 五、识别策略

研究问题定了、数据有了，设计因果识别：`strategize`。它派 strategist 提方案、strategist-critic 验收，产出策略备忘录。没有别的分店，这一步就它。

## 六、跑数与代码

- **从策略到出表出图全程实现**（清洗、主回归、稳健性）→ `analyze`。派 coder + data-engineer 干活、coder-critic 验收。
- **已有代码要审查**（WRDS/CRSP 类特许数据处理脚本尤甚）→ `code-audit`。代码没跑通、要修 bug，不在这里——那条是 `matt-diagnosing-bugs`（laoyeye 那边的，但它可以直接唤起）。
- **Python 里用 pyfixest 跑面板固定效应、IV、聚类标准误** → `pyfixest-empirical`；时间序列、GLM、混合模型这类 → `statsmodels`。两条都是参考手册性质，配着 analyze 用，不单干整条管线。
- **出投稿级图表**（多面板、误差棒、显著性标注）→ `scientific-visualization`；要逐像素定制才下沉到 `matplotlib`。

## 七、写作

- **从零起草某一节**（带反废话规则、记号协议、humanizer）→ `write`。
- **要写作方法论指导**（Cochrane、McCloskey 等 50+ 指南，怎么组织论证）→ `econ-write`。它教你写，不替你跑管线。
- **品味级审查**——叙事、结构、证据链、图表规范够不够顶刊 → `paper-taste`。
- **已有段落要改**，先诊断 idea flow 再抠句子 → `prose-revision`。
- **去 AI 味** → `econ-humanizer-plus`。它的底座 `econ-humanizer` 没装在这台机器上，但 plus 的规则集可以单独用。
- **LaTeX 格式标准**（文档类、preamble、标题页）→ `paper-format`；编译、验证 bib 之类的杂活 → `tools`。

分工一句话：**起草给 write；怎么写给 econ-write；写得够不够好给 paper-taste；句子层面给 prose-revision；AI 腔给 econ-humanizer-plus。**

## 八、结果自查

表和图刚出来、还没解读之前，两条都很快、都值得跑：

- **`blindspot`**：找作者自己看不见的东西——藏在明处的问题和被忽略的机会。
- **`fletcher`**：对每一个特征逐个盘问（别人都看 t=2，那个 t=1 的尖是什么）。

分工：blindspot 找「看不见什么」，fletcher 问「每个数字你都认领了吗」。不冲突，可以连着跑。

## 九、投稿前审查

- **内部质检**，按文件类型路由到各 critic agent → `review`。
- **模拟外审**：2–3 个审稿人人设（计量、领域、方法），独立审完再会诊 → `scholarpeer-econ`。
- **desk-reject 风险诊断**，按 Edmans 三维度（贡献、执行、表达）打分 → `publication-coach`。
- **编辑视角七审全套**（"Referee 2 会说什么"）→ `paper-editor`。
- **机械一致性终检**：交叉引用、记号、图表编号 10 类 → `consistency-checker`。放最后，投出去之前跑。

分工一句话：**review 是内部质检，scholarpeer-econ 是假想敌，publication-coach 问会不会被桌拒，paper-editor 是编辑全套，consistency-checker 是发车前最后一遍机械检查。**

## 十、R&R（五条，最挤的一节）

- **审稿报告刚到，第一件事**：逐条分类（NEW ANALYSIS / CLARIFICATION / DISAGREE / MINOR）并路由 agent → `revise`。DISAGREE 的永远留给用户拍板。
- **要完整工作流**：10 步流程、意见跟踪表、回信 LaTeX 模板 → `paper-revision`。
- **要一张依赖图版改稿主计划**（DAG，哪些改动能并行）→ `strategic-revision`。
- **要把反馈拆给各写作 skill 分头执行** → `revision-coordinator`。
- **怎么回应的策略层 + 回信本身**——哪些让步、哪些硬顶、triage 决策，再以我的证据式口吻起草 → `rr-response`。报告一到就能进来做策略，信的成稿放在改动定稿之后。

默认入口：真实 R&R 到了先 `revise` 分类；要一套拿来就走的完整流程和跟踪表，给 `paper-revision`；要编辑视角审自己的改稿（"Referee 2 会怎么说"），`paper-editor` 在 R&R 场景同样触发。

## 十一、报告与幻灯

- **从我的论文出 deck**（seminar / conference，按我的风格指南）→ `paper-slides`。首选。
- **通用管线版**（4 种讲法 × Beamer/Quarto 两载体，含视觉审查与编译）→ `talk`。
- **deck 编译完要体检**（溢出、遮挡、破图）→ `beamer-check`。
- **教学课件**（上课用的）→ `beamer-slides-teaching`。
- （`explorable-deck`、`compiledeck`、`beautiful_deck` 已于 2026-11-05 移除——零使用记录。论文 deck 一律 `paper-slides`；要 reveal.js 交互讲解线再从 git 历史装回 `explorable-deck`。）

## 十二、基金申请

`academic-grant`：RGC/GRF/ECS/TRS 表格填充、project statement、pathway to impact，把论文/草稿转成申请材料。

## 十三、传播

- **论文转社交平台**（LinkedIn、X、小红书、Substack）→ `paper-to-social`。
- **学术通信**——回编辑、回合作者、审稿意见的邮件草稿 → `academic-twin`。

## 跑完接哪条

一条跑完不等于完事。下一句落进哪种情况，照表接。表里带说明的三条（`interview-me`、`lit-review`、`research-ideation`）调不动，只能让用户自己敲。

| 这条 → 接哪条 | 什么条件下 |
|---|---|
| `research-companion` → `newproject` | 拍板 Pursue，立项搭骨架 |
| `interview-me` → `research-companion` | 规格书出来了，要发散评价拍板 |
| `interview-me` → `lit-review` | 规格书出来了，直接进文献 |
| `research-ideation` → `lit-review` / `research-companion` | 问题清单出来了，查文献或筛选拍板 |
| `newproject` → `lit-review` | 骨架搭好，先文献 |
| `lit-review` → `strategize` | gap 定了，设计识别 |
| `wrds` → `data-profiler` | 数据落地，分析前先摸底 |
| `data-profiler` → `strategize` | 摸完底，数据支持什么设计 |
| `strategize` → `analyze` | 策略过了 strategist-critic |
| `analyze` → `blindspot` / `fletcher` | 表出来了，解读之前自查 |
| `blindspot` / `fletcher` → `analyze` | 查出问题，回去改 |
| `analyze` → `write` | coder-critic 过了 80，写初稿 |
| `write` → `econ-humanizer-plus` | 初稿成了，去 AI 味 |
| `write` → `review` | 初稿成了，内部质检 |
| `review` → `scholarpeer-econ` | 内审过了，模拟外审 |
| `scholarpeer-econ` → `publication-coach` | 外审扛住了，查桌拒风险 |
| `publication-coach` → `consistency-checker` | 风险修完，发车前终检 |
| `revise` → `analyze` 或 `write` | 意见分类完，按路由改 |
| `revise` → `rr-response` | 改动定稿，写回信 |
| `paper-slides` → `beamer-check` | deck 编译完，体检 |
| `paper-pdf` → `academic-twin` / `paper-editor` | 解析完别人的论文，要点评 |
