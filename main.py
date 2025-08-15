"""
FastMCP Multimodal Content Creation MCP Server.

Run (examples):
  uv run python main.py
  # or use your MCP client to connect via SSE transport
"""

from typing import Optional, Dict

from mcp.server.fastmcp import FastMCP

from tools.content_utils import (
    fetch_url,
    extract_text_and_meta,
    make_title,
    normalize_whitespace,
    summarize,
)
from tools.generators import (
    build_wechat_post,
    build_reddit_post,
    build_html_cover,
    build_storyboard,
)

# Create an MCP server
mcp = FastMCP("MultimodalStudio")


def _load_source(url: Optional[str], text: Optional[str]) -> Dict[str, str]:
    """
    Load content from url or raw text.
    Returns: { "title": str, "text": str }
    """
    if not url and not text:
        raise ValueError("Either 'url' or 'text' must be provided.")
    if url:
        try:
            html = fetch_url(url)
        except Exception as e:
            raise ValueError(f"Failed to fetch url: {e}") from e
        ext = extract_text_and_meta(html)
        final_title = make_title(ext.title, ext.headings, ext.text)
        final_text = ext.text
    else:
        final_text = normalize_whitespace(text or "")
        final_title = make_title("", [], final_text)
    if not final_text:
        raise ValueError("No textual content extracted.")
    return {"title": final_title, "text": final_text}


# ========== Core Tools ==========

@mcp.tool()
def generate_social_posts(
    url: Optional[str] = None,
    text: Optional[str] = None,
    title: Optional[str] = None,
) -> Dict[str, str]:
    """
    Generate platform-ready posts for WeChat Official Account and Reddit.

    Params:
      - url: Optional article URL to fetch and parse
      - text: Optional raw article text
      - title: Optional override title

    Returns:
      {
        "title": str,
        "wechat_markdown": str,
        "reddit_markdown": str
      }
    """
    src = _load_source(url, text)
    final_title = normalize_whitespace(title) if title else src["title"]
    wechat_md = build_wechat_post(src["text"], final_title)
    reddit_md = build_reddit_post(src["text"], final_title)
    return {
        "title": final_title,
        "wechat_markdown": wechat_md,
        "reddit_markdown": reddit_md,
    }


@mcp.tool()
def generate_html_cover(
    url: Optional[str] = None,
    text: Optional[str] = None,
    title: Optional[str] = None,
    author: Optional[str] = None,
    cover_image_url: Optional[str] = None,
) -> str:
    """
    Generate a responsive HTML cover page using TailwindCSS + Google Fonts + FontAwesome.

    Params:
      - url: Optional article URL
      - text: Optional raw text
      - title: Optional override title
      - author: Optional author text
      - cover_image_url: Optional background image URL

    Returns: HTML string
    """
    src = _load_source(url, text)
    final_title = normalize_whitespace(title) if title else src["title"]
    # Use 2-3 sentence summary for the cover description
    sm = summarize(src["text"], max_sentences=3)
    summary_txt = " ".join(sm) if sm else src["text"][:240]
    html = build_html_cover(final_title, summary_txt, author=author, cover_image_url=cover_image_url)
    return html


@mcp.tool()
def generate_video_storyboard(
    url: Optional[str] = None,
    text: Optional[str] = None,
    title: Optional[str] = None,
    clip_seconds: int = 5,
) -> str:
    """
    Generate a shot-by-shot video script as a markdown table.

    Columns: Timeline | Shot Type | Camera Movement | Copy | Visuals | AI Art Prompt

    Params:
      - url: Optional article URL
      - text: Optional raw text
      - title: Optional title (used contextually)
      - clip_seconds: duration per shot segment (default 5s)

    Returns: Markdown table string
    """
    src = _load_source(url, text)
    final_title = normalize_whitespace(title) if title else src["title"]
    table = build_storyboard(src["text"], final_title, clip_seconds=clip_seconds)
    return table


# ========== Keep demo utilities for quick sanity checks ==========

@mcp.tool()
def add(a: int, b: int) -> int:
    """Add two numbers"""
    return a + b


@mcp.resource("greeting://{name}")
def get_greeting(name: str) -> str:
    """Get a personalized greeting"""
    return f"Hello, {name}!"


if __name__ == "__main__":
    # Start the server (use stdio for easier local testing; set to 'sse' if needed)
    mcp.run(transport="stdio")
