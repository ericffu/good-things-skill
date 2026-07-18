# 每日好事数据模型与文件结构

## 首次初始化流程

当用户第一次触发此 skill 时（`好事记录/moments.json` 不存在），必须先执行初始化：

1. **创建目录结构**
   ```bash
   mkdir -p 好事记录/images
   ```

2. **复制 build.py 到工作目录**
   ```bash
   cp <skill_scripts_dir>/build.py 好事记录/build.py
   ```
   `<skill_scripts_dir>` 是本 skill 的 `scripts/` 目录绝对路径。

3. **初始化 moments.json**
   ```json
   {
     "version": 1,
     "moments": []
   }
   ```
   写入 `好事记录/moments.json`

4. **运行 build.py**
   ```bash
   cd 好事记录/ && python3 build.py
   ```

5. **展示 dashboard.html**，告知用户可开始记录

初始化完成后，skill 目录结构如下：

```
好事记录/
├── moments.json            ← 唯一真相源（结构化数据）
├── build.py                ← 构建脚本（读 JSON → 生成 MD + HTML）
├── dashboard.html          ← 打卡墙可视化（由 build.py 生成，勿手改）
├── 好事记录.md              ← 人类可读视图（由 build.py 生成，勿手改）
└── images/                 ← 图片存放目录
```

## moments.json 数据模型

```json
{
  "version": 1,
  "moments": [
    {
      "date": "YYYY-MM-DD",
      "emoji": "单字 emoji",
      "title": "一句话标题",
      "description": "可选描述，可以多行用 \\n 分隔",
      "image": "images/YYYY-MM-DD-关键词.jpg 或 null"
    }
  ]
}
```

### 字段说明

| 字段 | 类型 | 必填 | 说明 |
|------|------|------|------|
| date | string | ✓ | ISO 8601 日期格式 YYYY-MM-DD |
| emoji | string | ✓ | 单个 emoji 字符（如 🍏 ⚽ 🐱） |
| title | string | ✓ | 简短标题，不超过 20 字 |
| description | string | ✗ | 补充描述，可用 \n 分行。为空时写 "" |
| image | string/null | ✗ | 相对路径 images/xxx.jpg。无图片写 null |

### 同一天多条记录

同一天可以有多条 moments（如一天记了两件好事），每条独立一条 JSON 对象，date 相同。

## 新增记录流程

### 1. 纯文字记录

用户说「记一条：xxx」或「好事：xxx」：

1. 从用户描述提取 emoji、title、description
2. date 使用当天日期（`datetime.date.today().isoformat()`）
3. image 设为 null
4. 追加到 moments.json 的 moments 数组末尾
5. 运行 build.py 重新生成 MD + HTML
6. 用 present_files 展示 dashboard.html

### 2. 带图片的记录

用户提供文字 + 图片（截图/文件路径）：

1. 从用户描述提取 emoji、title、description
2. date 使用当天日期
3. 将图片复制到 `好事记录/images/YYYY-MM-DD-关键词.jpg`
   - 关键词从标题提取（去 emoji、取核心词）
   - 如果同名文件已存在，加后缀如 `-2`
4. moments.json 的 image 字段写相对路径 `images/YYYY-MM-DD-关键词.jpg`
5. 追加到 moments.json
6. 运行 build.py 重新生成
7. 用 present_files 展示 dashboard.html

### 3. 修改已有记录

直接编辑 moments.json 中对应条目，然后重新运行 build.py。

## build.py 用法

```bash
cd 好事记录/
python3 build.py
```

输出：
- `好事记录.md` — 人类可读的 Markdown 文件
- `dashboard.html` — GitHub 风格打卡墙可视化页面

### build.py 关键参数

- **年份**：自动取 `date.today().year`，无需手动修改。热力图展示当前年份全年。
- `render_wall(moments, primary_n=5, max_total=100)`：好事墙默认展示最近 5 条大卡片，点击「展开所有好事」后剩余记录（最多到第 100 条）会作为散落的小照片一起展开。

### dashboard.html 特性

- **零依赖自包含**：JSON 数据内联进 HTML，双击即可打开
- **设计风格**：仿 Anthropic 官网的暖白纸感画布（`#faf9f5`）+ 墨色文字 + 陶土色（`#d97757`）唯一强调色，衬线大标题 + 无衬线正文，卡片用发丝线分隔而非阴影
- **统计卡**：总记录数 / 打卡天数 / 当前连续 / 最长连续，每张卡顶部一条主题色横线（陶土/雾蓝/藕粉/薄荷绿依次对应）
- **热力图**：按量着色（当天 N 条 → 陶土色越深），展示全年格子墙
- **好事墙**：类照片墙模块，默认 5 张倾斜错落的大卡片（无配图的记录用几何纹样+emoji 代替真实照片）；超过 5 条时显示「展开所有好事」按钮，点击后大卡片缩小、剩余记录（上限 100 条）错落淡入，一起变成散落的小照片墙；再点一次可收起
- **悬停 tooltip**：热力图格子和好事墙卡片都支持悬停/键盘聚焦弹出深色提示框，显示日期、标题、描述

## 注意事项

- `好事记录.md` 和 `dashboard.html` 由脚本生成，**勿手动编辑**
- 新增记录只改 `moments.json`，然后跑 `build.py` 同步
- current_streak（当前连续天数）相对系统当天计算，允许今天还没记（从昨天起算）
- 热力图年份自动取当前年，无需手动改
