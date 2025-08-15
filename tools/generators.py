from __future__ import annotations

from typing import Dict, List, Optional
from datetime import timedelta

from .content_utils import split_sentences, summarize, make_bullets, normalize_whitespace


def _chunk_sentences(sentences: List[str], chunk_size: int = 2) -> List[List[str]]:
    chunks: List[List[str]] = []
    for i in range(0, len(sentences), chunk_size):
        chunk = [s.strip() for s in sentences[i : i + chunk_size] if s.strip()]
        if chunk:
            chunks.append(chunk)
    return chunks


def build_wechat_post(text: str, title: str) -> str:
    """Generate a WeChat Official Account styled markdown article with Chinese-friendly pacing."""
    text = normalize_whitespace(text)
    bullets = make_bullets(text, max_points=6)
    summary = summarize(text, max_sentences=3)

    parts: List[str] = []
    parts.append(f"# {title}\n")

    if summary:
        parts.append("## 导读")
        for s in summary:
            parts.append(f"- {s}")
        parts.append("")

    parts.append("## 要点")
    for b in bullets:
        parts.append(f"- {b}")
    parts.append("")

    parts.append("## 正文")
    sentences = split_sentences(text)
    chunks = _chunk_sentences(sentences, chunk_size=2)
    for chunk in chunks:
        para = " ".join(chunk)
        parts.append(para)
        parts.append("")

    parts.append("---")
    parts.append("原创 · 转载请注明出处")
    return "\n".join(parts)


def build_reddit_post(text: str, title: str) -> str:
    """Generate a Reddit-ready markdown post (concise, discussion-oriented)."""
    text = normalize_whitespace(text)
    bullets = make_bullets(text, max_points=5)
    summary = summarize(text, max_sentences=2)

    parts: List[str] = []
    parts.append(f"# {title}\n")

    if summary:
        parts.append("## TL;DR")
        for b in summary:
            parts.append(f"- {b}")
        parts.append("")

    parts.append("## Key Points")
    for b in bullets:
        parts.append(f"- {b}")
    parts.append("")

    # Concise body: 2-3 short paragraphs
    sentences = split_sentences(text)
    para_len = max(1, len(sentences) // 3)
    for i in range(0, min(len(sentences), para_len * 3), para_len):
        para = " ".join(sentences[i : i + para_len])
        parts.append(para)
        parts.append("")

    parts.append("## Discussion")
    parts.append("- What do you agree or disagree with?")
    parts.append("- Any real-world examples or counterpoints?")
    parts.append("- Suggested resources or further reading?")
    return "\n".join(parts)


def build_html_cover(
    title: str,
    summary: str,
    author: Optional[str] = None,
    cover_image_url: Optional[str] = None,
) -> str:
    """Return a responsive HTML cover page using TailwindCSS + Google Fonts + FontAwesome."""
    summary = normalize_whitespace(summary)[:280]
    bg = cover_image_url or "https://images.unsplash.com/photo-1498050108023-c5249f4df085?q=80&w=1600&auto=format&fit=crop"
    author_text = author or "by Creator"

    html = f"""<!DOCTYPE html>
<html lang="en">
<head>
  <meta charset="utf-8" />
  <meta name="viewport" content="width=device-width,initial-scale=1" />
  <title>{title}</title>

  <link href="https://fonts.googleapis.com/css2?family=Inter:wght@400;600;800&family=Montserrat:wght@700&display=swap" rel="stylesheet">
  <script src="https://cdn.tailwindcss.com"></script>
  <link rel="stylesheet" href="https://cdnjs.cloudflare.com/ajax/libs/font-awesome/6.5.0/css/all.min.css"/>

  <style>
    :root {{ --bg: url('{bg}'); }}
    body {{ font-family: Inter, ui-sans-serif, system-ui, -apple-system, Segoe UI, Roboto, Helvetica, Arial; }}
    .title {{ font-family: Montserrat, Inter, ui-sans-serif; }}
  </style>
</head>
<body class="min-h-screen bg-gray-950 text-white">
  <div class="relative min-h-screen">
    <div class="absolute inset-0">
      <div class="w-full h-full bg-cover bg-center" style="background-image: var(--bg);"></div>
      <div class="absolute inset-0 bg-gradient-to-b from-black/70 via-black/60 to-black/80"></div>
    </div>

    <header class="relative z-10 px-6 md:px-10 py-6 flex items-center justify-between">
      <div class="flex items-center gap-3">
        <i class="fa-solid fa-bolt text-yellow-400 text-xl"></i>
        <span class="font-semibold tracking-wide">Multimodal Studio</span>
      </div>
      <nav class="hidden md:flex gap-6 text-sm text-white/80">
        <a class="hover:text-white" href="#">Home</a>
        <a class="hover:text-white" href="#">Posts</a>
        <a class="hover:text-white" href="#">About</a>
      </nav>
    </header>

    <main class="relative z-10 px-6 md:px-10">
      <section class="max-w-4xl pt-20 md:pt-28">
        <div class="inline-flex items-center gap-2 px-3 py-1 rounded-full bg-white/10 text-xs uppercase tracking-wider">
          <i class="fa-regular fa-star text-yellow-300"></i>
          Featured
        </div>

        <h1 class="title text-4xl md:text-6xl font-extrabold leading-tight mt-5">{title}</h1>
        <p class="mt-5 text-white/80 text-lg md:text-xl leading-relaxed">{summary}</p>

        <div class="mt-6 flex items-center gap-4 text-sm text-white/70">
          <img class="w-10 h-10 rounded-full object-cover" src="https://images.unsplash.com/photo-1527980965255-d3b416303d12?q=80&w=200&auto=format&fit=crop" alt="author"/>
          <div>
            <div class="font-medium">{author_text}</div>
            <div class="text-white/50">Generated by MCP</div>
          </div>
        </div>

        <div class="mt-8 flex flex-wrap gap-3">
          <a href="#" class="px-4 py-2 rounded-lg bg-yellow-400 text-black font-semibold hover:bg-yellow-300 transition">
            <i class="fa-solid fa-circle-play mr-2"></i> Watch Video
          </a>
          <a href="#" class="px-4 py-2 rounded-lg bg-white/10 hover:bg-white/20 transition">
            <i class="fa-brands fa-weixin mr-2"></i> WeChat
          </a>
          <a href="#" class="px-4 py-2 rounded-lg bg-white/10 hover:bg-white/20 transition">
            <i class="fa-brands fa-reddit mr-2"></i> Reddit
          </a>
        </div>
      </section>

      <section class="max-w-4xl mt-16 md:mt-24 grid md:grid-cols-3 gap-6">
        <div class="p-5 rounded-xl bg-white/5 border border-white/10">
          <div class="text-white/70 text-sm">Format</div>
          <div class="mt-1 font-semibold">HTML Cover</div>
        </div>
        <div class="p-5 rounded-xl bg-white/5 border border-white/10">
          <div class="text-white/70 text-sm">Platforms</div>
          <div class="mt-1 font-semibold">WeChat · Reddit</div>
        </div>
        <div class="p-5 rounded-xl bg-white/5 border border-white/10">
          <div class="text-white/70 text-sm">Storyboard</div>
          <div class="mt-1 font-semibold">Shot-by-shot script</div>
        </div>
      </section>

      <footer class="max-w-4xl py-12 text-white/60 text-sm">
        <div>© {author_text} • Powered by MCP</div>
      </footer>
    </main>
  </div>
</body>
</html>"""
    return html


def build_storyboard(text: str, title: str, clip_seconds: int = 5) -> str:
    """Generate a shot-by-shot storyboard as a markdown table (zh-en bilingual headers)."""
    text = normalize_whitespace(text)
    sentences = [s for s in split_sentences(text) if s]
    if not sentences:
        return "| 时间轴 Timeline | 景别 Shot | 运镜 Movement | 台词 Copy | 画面 Visuals | AI绘画提示词 Prompt |\n|---|---|---|---|---|---|\n"

    # Group into short beats
    chunks = _chunk_sentences(sentences, chunk_size=2)

    shot_types = ["远景", "中景", "近景", "特写", "中近景"]
    movements = ["固定机位", "平移", "俯仰", "推拉", "滑轨"]

    def visuals_from_chunk(chunk: List[str]) -> str:
        joined = " ".join(chunk).strip()
        bullet = make_bullets(joined, max_points=1)
        v = bullet[0] if bullet else joined
        return v[:80] + ("..." if len(v) > 80 else "")

    def prompt_from_visuals(v: str) -> str:
        return f"{v}，电影感，16:9，高细节，体积光，景深，清晰对焦，专业级调色，摄影构图，剧照风格"

    lines: List[str] = []
    lines.append("| 时间轴 Timeline | 景别 Shot | 运镜 Movement | 台词 Copy | 画面 Visuals | AI绘画提示词 Prompt |")
    lines.append("|---|---|---|---|---|---|")

    t = 0
    for idx, chunk in enumerate(chunks):
        dur = clip_seconds
        t_start = timedelta(seconds=t)
        t_end = timedelta(seconds=t + dur)
        t += dur

        shot = shot_types[idx % len(shot_types)]
        move = movements[idx % len(movements)]
        copy_text = "旁白：" + " ".join(chunk)
        visuals = visuals_from_chunk(chunk)
        prompt = prompt_from_visuals(visuals)

        def fmt(td: timedelta) -> str:
            s = int(td.total_seconds())
            return f"{s//60:02d}:{s%60:02d}"

        lines.append(
            f"| {fmt(t_start)}-{fmt(t_end)} | {shot} | {move} | {copy_text} | {visuals} | {prompt} |"
        )

    return "\n".join(lines)
