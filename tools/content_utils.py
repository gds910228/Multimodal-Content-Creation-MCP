from __future__ import annotations

import re
import sys
import html as ihtml
from dataclasses import dataclass
from html.parser import HTMLParser
from typing import List, Tuple, Dict, Optional
from urllib.request import Request, urlopen
from urllib.error import URLError, HTTPError


_EN_STOPWORDS = {
    "the", "a", "an", "and", "or", "but", "if", "then", "else", "when", "at", "by", "for",
    "with", "about", "against", "between", "into", "through", "during", "before", "after",
    "above", "below", "to", "from", "up", "down", "in", "out", "on", "off", "over", "under",
    "again", "further", "once", "here", "there", "why", "how", "all", "any", "both", "each",
    "few", "more", "most", "other", "some", "such", "no", "nor", "not", "only", "own",
    "same", "so", "than", "too", "very", "can", "will", "just", "don", "should", "now"
}

_ZH_STOPWORDS = {
    "的", "了", "和", "是", "在", "我", "有", "与", "及", "也", "就", "都", "很", "但",
    "而", "被", "并", "还", "或", "对", "等", "一个", "我们", "你", "他", "她", "它"
}


def fetch_url(url: str, timeout: int = 15) -> str:
    """Fetch URL and return HTML text (best-effort utf-8 fallback)."""
    req = Request(
        url,
        headers={
            "User-Agent": "Mozilla/5.0 (compatible; MCPBot/1.0; +https://example.com)"
        },
    )
    try:
        with urlopen(req, timeout=timeout) as resp:
            raw: bytes = resp.read()
            charset = resp.headers.get_content_charset() or "utf-8"
            try:
                return raw.decode(charset, errors="replace")
            except LookupError:
                return raw.decode("utf-8", errors="replace")
    except (HTTPError, URLError) as e:
        raise RuntimeError(f"Failed to fetch URL: {e}") from e


@dataclass
class ExtractResult:
    title: str
    headings: List[str]
    text: str


class _HTMLTextExtractor(HTMLParser):
    def __init__(self) -> None:
        super().__init__(convert_charrefs=True)
        self.in_script_style = False
        self.in_title = False
        self.in_p = False
        self.in_li = False
        self.current_heading: Optional[str] = None

        self.title_parts: List[str] = []
        self.headings: List[str] = []
        self.text_parts: List[str] = []

    def handle_starttag(self, tag: str, attrs):
        if tag in ("script", "style"):
            self.in_script_style = True
        elif tag == "title":
            self.in_title = True
        elif tag in ("p",):
            self.in_p = True
        elif tag in ("li",):
            self.in_li = True
        elif tag in ("h1", "h2", "h3"):
            self.current_heading = tag

    def handle_endtag(self, tag: str):
        if tag in ("script", "style"):
            self.in_script_style = False
        elif tag == "title":
            self.in_title = False
        elif tag == "p":
            self.in_p = False
        elif tag == "li":
            self.in_li = False
        elif tag in ("h1", "h2", "h3"):
            self.current_heading = None

    def handle_data(self, data: str):
        if self.in_script_style:
            return
        txt = data.strip()
        if not txt:
            return
        if self.in_title:
            self.title_parts.append(txt)
        if self.current_heading is not None:
            self.headings.append(txt)
            self.text_parts.append(txt)
            return
        if self.in_p or self.in_li:
            self.text_parts.append(txt)
            return
        # Fallback: capture long standalone texts (likely content)
        if len(txt) >= 30:
            self.text_parts.append(txt)


def extract_text_and_meta(html: str) -> ExtractResult:
    """Extract title, headings and main text from HTML."""
    parser = _HTMLTextExtractor()
    parser.feed(html)
    title = " ".join(parser.title_parts).strip()
    headings = [h.strip() for h in parser.headings if h.strip()]
    text = " ".join(parser.text_parts)
    text = normalize_whitespace(ihtml.unescape(text))
    return ExtractResult(title=title, headings=headings, text=text)


def normalize_whitespace(text: str) -> str:
    return re.sub(r"\s+", " ", text or "").strip()


def split_sentences(text: str) -> List[str]:
    """Split text into sentences with better Chinese support.
    - Treat Chinese end punctuations (。！？；) and western (.!?) as sentence enders
    - Use line breaks as weak separators when segments are long enough
    - Preserve order and trim excessive spaces
    """
    if not text:
        return []

    enders = set("。！？；.!?")  # include Chinese semicolon for finer pacing
    buf: List[str] = []
    sentences: List[str] = []

    def flush():
        s = "".join(buf).strip()
        if s:
            sentences.append(re.sub(r"\\s+", " ", s))
        buf.clear()

    for ch in text:
        if ch == "\\r":
            # ignore CR, handle at LF
            continue
        if ch == "\\n":
            # weak break: if current buffer already forms a reasonably long chunk, flush
            tmp = "".join(buf).strip()
            if len(tmp) >= 20:
                flush()
            else:
                buf.append(" ")
            continue

        buf.append(ch)
        if ch in enders:
            flush()

    if buf:
        flush()

    # final cleanup
    out = [s.strip() for s in sentences if s and s.strip()]
    return out


def _ascii_tokens(text: str) -> List[str]:
    return re.findall(r"[A-Za-z']+", (text or "").lower())


def summarize(text: str, max_sentences: int = 5) -> List[str]:
    """Naive extractive summary: score sentences by ascii token frequency and length fallback."""
    sentences = split_sentences(text)
    if len(sentences) <= max_sentences:
        return sentences

    # Build frequency table
    all_tokens = _ascii_tokens(text)
    freqs: Dict[str, int] = {}
    for tok in all_tokens:
        if tok in _EN_STOPWORDS:
            continue
        freqs[tok] = freqs.get(tok, 0) + 1

    def score_sentence(s: str) -> float:
        toks = _ascii_tokens(s)
        if toks:
            return sum(freqs.get(t, 0) for t in toks) / (1 + len(toks))
        # Fallback for CJK or no ascii tokens: use length heuristic
        return min(1.0, len(s) / 80.0)

    scored = [(i, score_sentence(s)) for i, s in enumerate(sentences)]
    # pick top-K indices
    top = sorted(scored, key=lambda x: x[1], reverse=True)[:max_sentences]
    indices = sorted(i for i, _ in top)
    return [sentences[i] for i in indices]


def make_bullets(text: str, max_points: int = 6) -> List[str]:
    """Return concise bullet points."""
    core = summarize(text, max_sentences=max_points)
    bullets: List[str] = []
    for s in core:
        s = s.strip(" -—")
        if len(s) > 180:
            s = s[:177] + "..."
        bullets.append(s)
    return bullets[:max_points]


def make_title(meta_title: str, headings: List[str], text: str, max_len: int = 80) -> str:
    if meta_title:
        t = normalize_whitespace(meta_title)
        if t:
            return t[:max_len]
    if headings:
        # prefer the longest meaningful heading within limit
        candidate = sorted((h for h in headings if h.strip()), key=lambda x: len(x), reverse=True)[0]
        return candidate[:max_len]
    sentences = split_sentences(text)
    if not sentences:
        return "Untitled"
    t = sentences[0].strip()
    if len(t) > max_len:
        return t[: max_len - 3] + "..."
    return t