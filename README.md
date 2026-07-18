# good-things-skill · 每日好事记录 Agent Skill

一个给 AI 编程助手（Cursor、Claude Code 等支持 Agent Skills 规范的工具）用的 skill：跟它说一句"记一条好事"，它就帮你把这件事存下来，并自动生成一个 Anthropic 风格的打卡热力图 + 照片墙可视化页面。

纯本地、零依赖：数据存在你自己项目里的一个 JSON 文件，生成的页面双击就能在浏览器打开，不联网、不用装任何包。

## 预览

![打卡墙预览](assets/dashboard-preview.png)

点击「展开所有好事」，最近的大卡片会缩小，和其余记录一起变成散落的小照片墙：

![展开后的好事墙](assets/wall-expanded.png)

> 以上截图用的都是虚构的示例数据，不包含任何人的真实记录。

## 功能

- **打卡热力图**：按当天记录条数深浅着色，一年一张，悬停看当天写了什么
- **统计卡**：总记录数 / 打卡天数 / 当前连续 / 最长连续，各带一条主题色
- **好事墙**：默认展示最近 5 条、像 Polaroid 一样倾斜错落的大卡片；点击「展开所有好事」后，剩余记录（最多 100 条）连同前面的卡片一起缩小、错落淡入，变成一整墙散落的小照片；无配图的记录会用几何纹样 + emoji 代替真实照片
- **纯文字或带图片记录**都支持，图片会被复制进项目的 `images/` 目录
- 生成两份视图：`dashboard.html`（可视化）和 `好事记录.md`（人类可读日志），单一数据源 `moments.json`

## 安装

这个 skill 是标准的 Agent Skill 目录格式（`SKILL.md` + `references/` + `scripts/`），本身只依赖 Python 3 标准库，不需要安装任何依赖。

### 方式一：甩给 AI，让它自己装（推荐）

把下面这一整段复制粘贴发给你正在用的 AI 编程助手——不管是 Cursor、Claude Code、Codex 还是其他任何支持 skill 机制的工具，它会自己判断装在哪、怎么装，不需要你手动敲命令：

```text
请帮我安装一个 Agent Skill，名字是 "good-things"（每日好事记录 + 打卡墙可视化），
源码在 https://github.com/ericffu/good-things-skill 。请按下面的步骤自己执行完，
不用每一步都跟我确认：

1. 获取源码，按你的能力任选一种：
   - 有 git：git clone https://github.com/ericffu/good-things-skill.git 到一个临时目录
   - 没有 git 但能跑 shell：
     curl -L https://github.com/ericffu/good-things-skill/archive/refs/heads/main.tar.gz -o /tmp/gts.tar.gz
     && tar -xzf /tmp/gts.tar.gz -C /tmp
   - 只有文件读写/网页抓取工具、没有 shell：直接分别拉取下面三个文件的内容，
     按相同的相对路径写到本地（保留 good-things/ 这个根文件夹名）：
     - https://raw.githubusercontent.com/ericffu/good-things-skill/main/good-things/SKILL.md
     - https://raw.githubusercontent.com/ericffu/good-things-skill/main/good-things/references/data-model-and-workflow.md
     - https://raw.githubusercontent.com/ericffu/good-things-skill/main/good-things/scripts/build.py

2. 判断你自己（当前这个工具）的 skill 目录该放哪，按优先级选一个：
   - 如果你是 Cursor：默认装个人级 ~/.cursor/skills/good-things/；
     如果我明确说"只在这个项目用"，就装到 <当前项目根目录>/.cursor/skills/good-things/
   - 如果你是其他支持 Agent Skill / SKILL.md 规范的工具：用你自己平台约定的 skills 目录
     （通常在用户目录下，类似 ~/.<你的工具名>/skills/）
   - 如果完全不确定自己的约定：就装到当前项目根目录下的 .cursor/skills/good-things/，
     这样最安全，不会影响系统里其他项目

3. 把源码里的 good-things/ 文件夹（含 SKILL.md、references/、scripts/build.py）
   完整复制到第 2 步定的目标路径，文件夹名保持叫 good-things

4. 自检：目标路径下应有 SKILL.md、references/data-model-and-workflow.md、
   scripts/build.py 三个文件；可以跑
   python3 -c "import ast; ast.parse(open('scripts/build.py').read())"
   确认脚本没有语法问题

5. 清理第 1 步用到的临时文件/目录

6. 最后告诉我：具体装到了哪个路径。装好之后我就可以直接对你说
   "记一条好事" / "打卡" 来触发这个 skill 了。
```

### 方式二：自己动手

```bash
git clone https://github.com/ericffu/good-things-skill.git
```

装成个人 skill（推荐，所有项目通用），以 Cursor 为例：

```bash
mkdir -p ~/.cursor/skills
cp -r good-things-skill/good-things ~/.cursor/skills/good-things
```

只想在某一个项目里用，装成项目 skill：

```bash
mkdir -p /path/to/your-project/.cursor/skills
cp -r good-things-skill/good-things /path/to/your-project/.cursor/skills/good-things
```

其他支持 Agent Skills 规范的工具：把 `good-things/` 整个文件夹复制到该工具约定的 skills 目录下即可，具体路径请参考对应工具自己的文档。

## 使用

装好之后，直接对 AI 说这些话就会触发（触发词可以在 `SKILL.md` 里自行增减）：

- 「记一条：今天和朋友吃了顿很开心的饭」— 纯文字记录
- 发一张图 + 「记一条好事，配这张图」— 带图片记录
- 「看看我的打卡墙」— 展示当前的 dashboard.html
- 「打卡」「好事」「记个好事」「好事记录」都能触发

第一次触发时，AI 会在当前项目下创建一个 `好事记录/` 文件夹：

```
好事记录/
├── moments.json       ← 数据真相源，所有记录都存这里
├── build.py            ← 构建脚本，读 JSON 生成下面两个文件
├── dashboard.html       ← 可视化打卡墙（自动生成，别手改）
├── 好事记录.md           ← 人类可读日志（自动生成，别手改）
└── images/              ← 记录配的图片
```

之后每次新增/修改记录，AI 都会追加或编辑 `moments.json`，再跑一次 `python3 build.py` 重新生成上面两份视图。

## 数据格式

```json
{
  "version": 1,
  "moments": [
    {
      "date": "2026-07-17",
      "emoji": "🍏",
      "title": "和朋友吃了顿很开心的饭",
      "description": "可选的补充描述，可用 \n 分行",
      "image": "images/2026-07-17-聚餐.jpg 或 null"
    }
  ]
}
```

完整字段说明、初始化流程、新增/修改记录的详细步骤见 [`good-things/references/data-model-and-workflow.md`](good-things/references/data-model-and-workflow.md)。

## 自定义

- **改配色 / 字体 / 布局**：编辑 `good-things/scripts/build.py` 里的 `HTML_TEMPLATE` 常量（一段内嵌的 HTML/CSS/JS 字符串，用 `.replace()` 填充 `{TOTAL}` `{WALL}` 等占位符）
- **改好事墙默认展示条数 / 展开上限**：`main()` 里的 `render_wall(moments, primary_n=5, max_total=100)`，两个参数分别对应「默认展示几条大卡片」和「展开后最多展示多少条」
- **改触发词 / AI 的工作流程**：编辑 `good-things/SKILL.md`

## 目录结构

```
good-things-skill/
├── README.md
├── LICENSE
├── assets/                 ← README 里用的预览图（示例数据，非真实记录）
└── good-things/            ← skill 本体，复制这一个文件夹去安装
    ├── SKILL.md
    ├── references/
    │   └── data-model-and-workflow.md
    └── scripts/
        └── build.py
```

## 隐私说明

这个仓库只包含 skill 本身（说明文档 + 构建脚本），**不包含任何人的真实好事记录数据**。截图和示例里出现的记录都是虚构内容，仅用于展示效果。

## License

[MIT](LICENSE)
