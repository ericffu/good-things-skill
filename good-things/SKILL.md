---
name: good-things
description: 每日好事记录与打卡墙可视化。当用户说「记一条」「好事」「记录好事」「打卡」「记个好事」时触发。支持首次自动初始化、新增文字/图片记录、更新 JSON 数据、重新生成 Markdown 和 Anthropic 风格的热力图 + 照片墙 dashboard。
agent_created: true
---

# 每日好事记录

记录每天发生的好事，以打卡墙热力图可视化激励坚持记录。

## 触发词

「记一条」「好事」「记录好事」「记个好事」「打卡」「好事记录」

## 展示 dashboard.html 的方式（关键！）

任何需要"展示 dashboard.html"的步骤，优先直接用系统命令在浏览器里打开这个文件，而不是截图或用 present_files：

- macOS：`open 好事记录/dashboard.html`
- Linux：`xdg-open 好事记录/dashboard.html`
- Windows：`start 好事记录/dashboard.html`

只有当前 agent 完全没有 shell 执行能力时，才退回用 present_files 展示文件，或者把路径告诉用户让其自己打开。

下文所有"展示 dashboard.html"都指这个动作。

## 首次初始化（关键！）

**每次 skill 触发时，必须先检查是否已初始化。**

检查方法：判断当前 workspace 下是否存在 `好事记录/moments.json`。

如果 **不存在**（首次使用），执行以下初始化步骤：

1. **创建目录结构**
  ```
   mkdir -p 好事记录/images
  ```
2. **复制 build.py 到工作目录**
  ```
   cp <skill_scripts_dir>/build.py 好事记录/build.py
  ```
   （`<skill_scripts_dir>` 即本 skill 的 `scripts/` 目录绝对路径，可通过 `os.path` 定位）
3. **初始化 moments.json**
  写入空模板：
   到 `好事记录/moments.json`
4. **运行 build.py 生成初始页面**
  ```bash
   cd 好事记录/ && python3 build.py
  ```
5. **展示初始化结果**
  打开 `好事记录/dashboard.html`，并告知用户：
  > "打卡墙已创建！现在可以开始记第一条好事了。"

初始化完成后，按下面的正常工作流继续（如果用户是来新增记录的，直接走新增流程）。

如果 **已存在** moments.json，跳过初始化，直接进入正常工作流。

## 工作流



### 1. 新增记录（纯文字）

用户说「记一条：xxx」或描述一件好事：

1. 从描述中提取 **emoji**、**标题**（≤20字）、**描述**（可选）
2. 日期取当天 `datetime.date.today().isoformat()`
3. image 设为 null
4. 读取 `好事记录/moments.json`，追加新条目到 moments 数组末尾
5. 运行 build.py（在 `好事记录/` 目录下）重新生成 MD + HTML
6. 打开 `好事记录/dashboard.html`



### 2. 新增记录（带图片）

用户提供文字 + 图片（截图路径 / 文件路径）：

1. 从描述提取 emoji、标题、描述
2. 日期取当天
3. 复制图片到 `好事记录/images/YYYY-MM-DD-关键词.jpg`（关键词从标题提取，去 emoji，取核心词；同名已存在则加 `-2`）
4. moments.json image 字段写相对路径 `images/YYYY-MM-DD-关键词.jpg`
5. 追加到 moments.json
6. 运行 build.py
7. 打开 dashboard.html



### 3. 修改/删除已有记录

直接编辑 moments.json 中对应条目，然后运行 build.py 刷新。

### 4. 仅查看

用户说「看看打卡墙」「看看好事记录」「看看好事」：直接打开 `好事记录/dashboard.html`，不需要重新 build（除非数据有变）。

## 数据格式

详细数据模型和字段说明见 `references/data-model-and-workflow.md`。

核心结构速查：

```json
{
  "version": 1,
  "moments": [
    { "date": "YYYY-MM-DD", "emoji": "🍏", "title": "标题", "description": "", "image": "images/xxx.jpg 或 null" }
  ]
}
```



## 文件约定

- **真相源**：`好事记录/moments.json` — 所有新增/修改只改此文件
- **勿手改**：`好事记录.md` 和 `dashboard.html` 由 build.py 生成
- **图片**：存放在 `好事记录/images/`，JSON 中用相对路径
- **构建**：在 `好事记录/` 目录下运行 `python3 build.py`
- **年份**：build.py 自动取当前年份（`date.today().year`），无需手动配置



## 资源



### scripts/build.py

构建脚本。读取 moments.json，同时生成：

- `好事记录.md`（人类可读 Markdown）
- `dashboard.html`（零依赖自包含打卡墙热力图）

运行方式：在 `好事记录/` 目录下执行 `python3 build.py`。

脚本内关键参数：

- **年份**：自动取 `date.today().year`，无需手动改
- `render_wall(moments, primary_n=5, max_total=100)`：好事墙默认展示最近 5 条大卡片，点击「展开所有好事」后连同剩余记录一起变成散落的小照片，最多展示 100 条



### dashboard.html 设计风格

Anthropic 官网风格（暖白纸感画布 + 陶土色强调色 + 衬线大标题），核心模块：

- **统计卡**：总记录数/打卡天数/当前连续/最长连续，每张卡带主题色顶部线条
- **打卡热力图**：陶土色渐变着色，悬停格子看当天记录
- **好事墙**：类照片墙模块，默认 5 张倾斜错落的大卡片（无配图时用几何纹样+emoji 代替），点击「展开所有好事」可展开查看全部（上限 100 条），悬停任意卡片弹出 tooltip 看标题和描述

改动这些设计时优先编辑 `scripts/build.py` 里的 `HTML_TEMPLATE` 常量，勿在用户项目里改完忘记同步回 skill。

### references/data-model-and-workflow.md

完整数据模型、字段说明、新增/修改流程、build.py 用法、注意事项。