# README structure: what popular repositories do

Source of `templates/README.md`. Twelve widely used repositories were read on 2026-12-23 (stars on that day).

| Repository | Stars | First screen | Sections, in order |
|---|---|---|---|
| excalidraw/excalidraw | 137k | Banner, link row, tagline, badges | Features, Quick start, Documentation, Contributing, Integrations, Sponsors |
| supabase/supabase | 116k | Logo, name, one paragraph, feature checklist with doc links | Documentation, Community and support, How it works (diagram), Translations |
| tauri-apps/tauri | 114k | Splash image, badges | Introduction, Getting started, Features, Contributing, Partners, Licenses |
| fastapi/fastapi | 105k | Logo, tagline, badges, doc links, feature bullets | Sponsors, Opinions, Requirements, Installation, Example, Performance, Dependencies, License |
| tailwindlabs/tailwindcss | 99k | Logo, tagline, badges | Documentation, Community, Contributing |
| oven-sh/bun | 97k | Logo, name, badges, link row | What is Bun, Install, Quick links, Guides, Contributing, License |
| astral-sh/uv | 93k | Name, badges, tagline, benchmark chart | Highlights, Installation, Documentation, Features, Contributing, FAQ, License |
| junegunn/fzf | 85k | Logo, badges, demo | Installation, Usage, Examples, Tips, License |
| vitejs/vite | 84k | Logo, badges, tagline, feature bullets | Packages, Contribution, License, Sponsors |
| pallets/flask | 73k | Logo, name, two paragraphs | A simple example, Donate, Contributing |
| BurntSushi/ripgrep | 71k | Name, one paragraph, badges | Doc links, Screenshot, Quick examples, Why use it, Installation, Building |
| sharkdp/bat | 61k | Logo, badges, tagline, link row | Features with screenshots, How to use, Installation, Customization, License |

## What they share

| Pattern | Seen in | In the template |
|---|---|---|
| Centered logo or banner, then the name | 10 of 12 | The centered block at the top |
| One sentence that says what it is, before anything else | 12 of 12 | The bold tagline |
| A few badges (build, version, license), not a wall | 10 of 12 | Three badges |
| A row of links to the main sections or the docs site | 5 of 12 | The link row |
| A picture early: screenshot, demo or chart | 8 of 12 | The hero image |
| Features as short bullets with the benefit | 8 of 12 | Features |
| Install in one copy-and-paste command, then a first run | 9 of 12 | Quick start |
| Details live in the docs; the README links to them | 12 of 12 | Documentation (also the table of contents `check_docs.py` checks) |
| Contributing and License last | 11 of 12 | The last two sections |

## Rules taken from this

1. The first screen answers "what is this, and is it for me". No history, no badges wall, no table of contents first.
2. Show before telling: one picture above the first heading of the body.
3. A command the reader can paste comes before any explanation of the internals.
4. Keep the README short. Move reference material to `docs/` and link it.
5. Long READMEs (fzf, bat, ripgrep) are manuals for tools without a docs site. A project with `docs/` does not copy that.
