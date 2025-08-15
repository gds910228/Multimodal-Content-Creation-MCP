# Product Requirements Document (PRD): Multimodal Content Creation MCP Server

## 1. Introduction

### 1.1 Background & Goals
This project is an MCP server that transforms a single text source into multi-channel outputs: platform-tailored social posts, a promotional HTML cover page, and a shot-by-shot video storyboard. It addresses the “create once, publish everywhere” bottleneck for creators.

### 1.2 Target Users
Independent content creators, such as self-media bloggers and YouTubers, who need to:
- Input a URL or long text
- Quickly repurpose content for multiple channels
- Obtain a professional video script with actionable shot planning

### 1.3 Core Value Proposition
- Speed: Convert one source into multiple formats in seconds
- Consistency: Maintain coherent tone and key points across channels
- Professionalism: Provide video storyboards with clear timing, shots, movements, and AI art prompts

## 2. Functional Requirements

### 2.1 User Story
As a creator, I want to input an article (URL or text) so that I can automatically generate WeChat & Reddit posts, an HTML cover, and a detailed video storyboard to streamline publishing.

### 2.2 Inputs
- URL input: Fetch and parse publicly accessible pages
- Text input: Paste long-form text
- Optional overrides: title, author, cover image URL, clip duration per shot

### 2.3 Processing
- Content ingestion: Fetch (for URL) and extract title/headings/body
- Basic analysis: Normalize text, sentence splitting, naive summarization and bullets
- Generation:
  - WeChat Markdown: structured headings, overview, bullet points, body sections
  - Reddit Markdown: TL;DR, key points, concise paragraphs, discussion prompts
  - HTML Cover: Responsive hero page using TailwindCSS, Google Fonts (Inter, Montserrat), FontAwesome icons, Unsplash cover image
  - Video Storyboard: Markdown table with Timeline, Shot Type, Camera Movement, Copy, Visuals, AI Art Prompt

### 2.4 Outputs (MVP)
1) Social Media Posts
- WeChat Official Account Markdown
- Reddit-ready Markdown (title + TL;DR + key points + discussion section)

2) HTML Cover
- Responsive HTML using Tailwind via CDN
- Fonts: Inter, Montserrat (Google Fonts)
- Icons: FontAwesome
- Dynamic fields: title, summary (2–3 sentences), author, optional cover image
- Visual polish: gradient overlay, CTA buttons, info cards

3) Video Storyboard (table)
- Columns:
  - Timeline (e.g., 00:00–00:05)
  - Shot Type (Wide, Medium, Close-up…)
  - Camera Movement (Static, Pan, Tilt, Slide, Dolly…)
  - Copy (per-beat narration/VO line)
  - Visuals (what the viewer sees)
  - AI Art Prompt (a detailed prompt derived from visuals for image generation)
- Beat design: groups 1–2 sentences per shot by default; configurable duration per shot

### 2.5 MCP Tool Interfaces

Tool: generate_social_posts
- Params:
  - url?: string
  - text?: string
  - title?: string
- Returns (JSON):
  {
    "title": string,
    "wechat_markdown": string,
    "reddit_markdown": string
  }

Tool: generate_html_cover
- Params:
  - url?: string
  - text?: string
  - title?: string
  - author?: string
  - cover_image_url?: string
- Returns: string (HTML)

Tool: generate_video_storyboard
- Params:
  - url?: string
  - text?: string
  - title?: string
  - clip_seconds?: number (default 5)
- Returns: string (Markdown table)

### 2.6 Validation & Errors
- At least one of url or text must be provided
- Graceful error if URL fetch fails or no text extracted
- Reasonable defaults for missing metadata (e.g., title inference)

## 3. Non-Functional Requirements
- Usability: Simple, minimal parameters; sensible defaults
- Performance: Typical article processed under ~30 seconds
- Reliability: Consistent output formats; stable tool schemas
- Security: No arbitrary code execution; only HTTP GET for fetch with safe UA
- Compatibility: Python 3.13; depends on mcp[cli] >= 1.12.3
- Maintainability: Modularized utils and generators; each file < 500 LOC

## 4. Scope & Constraints
### 4.1 In Scope (MVP)
- URL/text ingestion and extraction
- WeChat & Reddit post generation
- HTML cover generation using Tailwind/Google Fonts/FontAwesome
- Storyboard generation with prompts in table form
- MCP tools exposed via FastMCP; stdio transport for local dev

### 4.2 Out of Scope (MVP)
- User accounts, persistence, history
- Direct publishing to platforms
- Advanced NLU/NLG beyond naive summarization
- Audio/video input

### 4.3 Assumptions & Dependencies
- Publicly accessible pages for URL fetch
- Internet access for CDN fonts/icons/Tailwind and images

## 5. Acceptance Criteria
- Given URL or text, generate:
  - Valid WeChat and Reddit Markdown in the response object
  - An HTML string for the cover with the provided/derived title and 2–3 sentence summary
  - A Markdown table storyboard with required columns and non-empty rows
- Tools callable via MCP client with documented params

## 6. Future Considerations
- More platforms (Twitter/X, LinkedIn, Xiaohongshu)
- Advanced summarization and style control; multilingual tuning
- Template customization for HTML and post formats
- Direct publishing integrations; asset storage
- Optional web UI client and SDKs in TS/Python