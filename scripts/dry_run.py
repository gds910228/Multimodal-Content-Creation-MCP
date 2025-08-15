import os, sys
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))

from tools.generators import (
    build_wechat_post,
    build_reddit_post,
    build_html_cover,
    build_storyboard,
)
from tools.content_utils import make_title, normalize_whitespace, summarize

sample_text = normalize_whitespace("""
在内容创作中，AI 正在改变创作流程。通过一个核心文章，创作者可以自动生成适配不同平台的内容：微信公众号长文、Reddit 讨论帖、视频分镜脚本以及网页封面。
本文将介绍如何从 URL 或长文本输入，快速提取要点，自动生成要点摘要、关键观点与行动建议，并给出具体分镜脚本（含景别、运镜、画面）以及 AI 绘画提示词。
最终，你将以“一源多用”的方式显著提升效率与一致性。我们还会讨论常见问题与最佳实践，比如如何控制风格、长度和节奏，如何选择合适的封面图，以及如何把视频脚本转化为镜头语言。
此外，我们将展示从输入到输出的完整链路，包括内容清洗、句子切分、摘要生成、平台化结构化模版，以及如何以表格形式表达可拍摄的镜头规划。
""")

title = make_title("", [], sample_text)

print("="*80)
print("Title:")
print(title)

print("\n" + "="*80)
print("WeChat Markdown:")
print(build_wechat_post(sample_text, title))

print("\n" + "="*80)
print("Reddit Markdown:")
print(build_reddit_post(sample_text, title))

cover_summary = " ".join(summarize(sample_text, max_sentences=3)) or sample_text[:240]
html = build_html_cover(title, cover_summary, author="Demo Author", cover_image_url=None)

print("\n" + "="*80)
print("HTML Cover (first 40 lines preview):")
for i, line in enumerate(html.splitlines()[:40], 1):
    print(f"{i:02d}: {line}")

print("\n" + "="*80)
print("Storyboard Table:")
print(build_storyboard(sample_text, title, clip_seconds=5))