# Project Task Board: Multimodal Content Creation MCP Server

## To Do
- [ ] Phase 1: Testing & Quality
  - [ ] Unit tests: tools/content_utils.py (fetch_url mock, extract_text_and_meta, sentence split/summarize)
  - [ ] Unit tests: tools/generators.py (WeChat/Reddit/HTML/Storyboard generation)
  - [ ] E2E: Invoke tools via mcp CLI (stdio) with URL and text inputs
- [ ] Phase 2: Documentation
  - [ ] README: quick start, CLI examples, tool schemas
  - [ ] Examples: sample inputs/outputs (WeChat, Reddit, HTML cover, storyboard)
- [ ] Phase 3: Enhancements
  - [ ] Style controls: tone, length, platform presets
  - [ ] Language detection and zh/en style tuning
  - [ ] Configurable storyboard clip_seconds per row
  - [ ] Error messages and input validation polish

## Doing
- [ ] E2E smoke test via mcp CLI (stdio transport)

## Done
- [x] PRD created (docs/PRD.md)
- [x] Core MCP tools implemented:
  - generate_social_posts
  - generate_html_cover
  - generate_video_storyboard
- [x] Transport switched to stdio (main.py)
- [x] Basic ingestion & analysis utils (tools/content_utils.py)