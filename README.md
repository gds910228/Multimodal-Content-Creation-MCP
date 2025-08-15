# Multimodal Content Creation MCP Server

面向内容创作者的「一源多用」MCP 服务：从一篇文章（URL 或长文本）自动生成：
- 微信公众号长文（Markdown）
- Reddit 讨论贴（Markdown）
- 精美 HTML 封面（Tailwind + Google Fonts + FontAwesome）
- 视频分镜脚本（含时间轴/景别/运镜/台词/画面/AI 绘画提示词，Markdown 表格）

本项目基于 Python MCP FastMCP 构建，默认以 stdio 传输，方便接入各类支持 MCP 的客户端（如 Claude Desktop、MCP Inspector 等）。

## 功能亮点

- 输入形式：URL 抓取与解析、或直接粘贴长文本
- 公众号与 Reddit：自动结构化（导读/TL;DR、要点、正文/讨论）
- HTML 封面：现代响应式模板，可自定义标题/作者/封面图
- 视频分镜：中英双语表头、中文景别/运镜、可口语化旁白与适配 AI 画图的中文提示词

## 目录结构

```
.
├─ main.py                      # MCP 服务器入口（stdio）
├─ tools/
│  ├─ content_utils.py         # 抓取/抽取/分句/摘要/要点
│  └─ generators.py            # 平台文案/HTML封面/分镜脚本生成
├─ scripts/
│  └─ dry_run.py               # 本地函数级干跑，预览生成效果
├─ docs/
│  ├─ PRD.md                   # 产品需求说明
│  └─ tasks.md                 # 任务看板
├─ pyproject.toml
└─ README.md
```

## 环境要求

- Python >= 3.13
- 依赖：`mcp[cli]>=1.12.3`
- 可选：`uv`（推荐，便捷依赖管理）

## 安装与运行

使用 uv（推荐）：
```powershell
# 在项目根目录
uv sync
uv run python main.py
```

使用系统 Python + pip：
```powershell
pip install -U "mcp[cli]>=1.12.3"
python main.py
```

默认以 stdio 启动 MCP 服务器（main.py 已设定 `mcp.run(transport="stdio")`）。

## 快速预览（无需 MCP 客户端）

直接本地干跑，查看三类输出示例（公众号/Reddit/HTML封面/分镜表）：
```powershell
python scripts/dry_run.py
```

控制台将打印：
- 标题
- 公众号与 Reddit Markdown（片段）
- HTML 封面前若干行（完整 HTML 已生成）
- 分镜脚本 Markdown 表格

## 使用示例
给这篇文章生成帖子、封面和分镜脚本
https://mp.weixin.qq.com/s/YDhLx-q4isTfpBFzqAJnAA

## 以 MCP 方式连接（E2E 联调）

你可以选择以下任意一种客户端完成 E2E 验证。

### 方式 A：Claude Desktop 配置（推荐）

1) 找到或创建配置文件（Windows）：
```
%APPDATA%\Claude\claude_desktop_config.json
```

2) 添加如下配置（将 PROJECT_DIR 替换为你的本地项目路径）：
```json
{
  "mcpServers": {
    "mcp-content-creation": {
      "disabled": false,
      "timeout": 60,
      "type": "stdio",
      "command": "python",
      "args": [
        ".../Multimodal-Content-Creation-MCP/main.py"
      ]
    }
  }
}
```

3) 重启 Claude Desktop，选择该 MCP Server。在对话中可直接调用工具：
- generate_social_posts
- generate_html_cover
- generate_video_storyboard

在 Claude 中可以输入类似：
```
调用 generate_social_posts，参数：
{
  "text": "这里是你的长文本内容"
}
```

### 方式 B：MCP Inspector（可选）

需要 Node.js 环境。使用官方 Inspector 直连本地 stdio 服务器：
```bash
npx @modelcontextprotocol/inspector --command python --args main.py
```
启动后在网页界面中即可查看工具清单并进行交互调用与结果查看。

> 注：命令行名称或参数可能因工具版本有所调整，请以实际提示为准。

## MCP 工具与参数

1) generate_social_posts
- 入参：
```json
{
  "url": "string (可选)",
  "text": "string (可选)",
  "title": "string (可选)"
}
```
- 返回：
```json
{
  "title": "string",
  "wechat_markdown": "string",
  "reddit_markdown": "string"
}
```

2) generate_html_cover
- 入参：
```json
{
  "url": "string (可选)",
  "text": "string (可选)",
  "title": "string (可选)",
  "author": "string (可选)",
  "cover_image_url": "string (可选)"
}
```
- 返回：`string`（完整 HTML）

3) generate_video_storyboard
- 入参：
```json
{
  "url": "string (可选)",
  "text": "string (可选)",
  "title": "string (可选)",
  "clip_seconds": 5
}
```
- 返回：`string`（Markdown 表格；表头为中英双语，列含：时间轴/景别/运镜/台词/画面/AI绘画提示词）

> 规则：`url` 与 `text` 至少提供其一。若未提供 `title` 会自动推断标题。

## 示例调用与返回（片段）

- generate_social_posts（仅示例，实际返回更长）
```json
{
  "title": "在内容创作中，AI 正在改变创作流程。",
  "wechat_markdown": "# 在内容创作中，AI 正在改变创作流程。\n\n## 导读\n- ...",
  "reddit_markdown": "# 在内容创作中，AI 正在改变创作流程。\n\n## TL;DR\n- ..."
}
```

- generate_html_cover（返回 HTML 字符串，片段）
```html
<!DOCTYPE html>
<html lang="en">
<head>
  <meta charset="utf-8"/>
  <title>在内容创作中，AI 正在改变创作流程。</title>
  <!-- Tailwind / Google Fonts / FontAwesome -->
</head>
<body>...</body>
</html>
```

- generate_video_storyboard（Markdown 表格，片段）
```markdown
| 时间轴 Timeline | 景别 Shot | 运镜 Movement | 台词 Copy | 画面 Visuals | AI绘画提示词 Prompt |
|---|---|---|---|---|---|
| 00:00-00:05 | 远景 | 固定机位 | 旁白：在内容创作中... | 在内容创作中，AI 正在改变创作流程。 | ...电影感，16:9，高细节... |
```

## 常见问题（FAQ）

- 无法导入 tools 包
  - 请从项目根目录执行命令，或设置环境变量 `PYTHONPATH=项目根目录`。
  - Claude Desktop 配置中可通过 `env.PYTHONPATH` 指定。

- HTML 封面样式不生效
  - 模板使用 CDN 加载 Tailwind/字体/图标，请确保联网。

- URL 解析乱码
  - 已做 `Content-Type` 编码回退与 UTF-8 容错，但少数站点可能仍存在异常；建议改为直接粘贴文本。

## 许可与素材来源

- 字体：Inter、Montserrat（Google Fonts）
- 图标：FontAwesome
- 图片：Unsplash / Pexels（示例中使用 Unsplash 链接）

如需我继续完成 E2E 客户端侧验证，可告知你的客户端类型与版本（如 Claude Desktop），我将指导你完成调用并回传 JSON 结果。