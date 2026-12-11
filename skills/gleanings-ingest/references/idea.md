# idea and own-project

## idea template

```markdown
---
type: idea
title: …
summary: one sentence
aliases: []
status: raw            # raw | discussed | researched | building (highest that applies)
topics: []             # directions it belongs to (vault-rules §Frontmatter); life pain points often have none
created: …
updated: …
origin: idea
---

# <Name>
> <one-liner: what the idea is, as the user frames it now>

## Pain point
## Details
## Competitors
| Name | What it does | Gap vs. this idea |
|---|---|---|
## Open questions
## Related entries
## Derived projects
## Changelog
```

## own-project template

```markdown
---
type: own-project
title: …
summary: …
aliases: []
path: /Users/…/repo
owner: self            # self | team (built by others in the user's team / group)
ids:
  repo:
topics: []             # directions it belongs to (vault-rules §Frontmatter); a project being built usually has one
created: …
updated: …
origin: init
---

# <Name>
> <summary>

| | |
|---|---|
| Path / repo | … |
| Status | … |

## Goal
## Current open problems
## Used & considered
| Role | Name | Status | Notes | Source |
|---|---|---|---|---|
## Related entries
## Changelog
```

## Used & considered (own-projects)

What the project uses or has tried: models, databases, frameworks, external APIs, tools, open-source repos — the parts the project is built with or on, from outside it (not its own files, modules or functions). Not the user's own development tools (Claude Code, Cursor, Codex and their features). One row per thing, grouped by role.

```markdown
| Role | Name | Status | Notes | Source |
|---|---|---|---|---|
| Speech to text | [[whisper-cpp]] (whisper.cpp) | in use | runs on the device; audio stays local | (code: src/transcribe/…) 2026-10-26 |
| Storage | SQLite | in use | one file per user | session 3f2a9c1e, 2026-11-17 |
| Speech to text | Deepgram | considered | not tried; needs a network connection | session 3f2a9c1e, 2026-11-15 |
```

- **Role**: what it does in this project (memory backend, graph database, chat model, audio routing …), in the content language.
- **Name**: `[[link]]` if the thing has an entry page, else the plain name (with its official link in Notes if known). When it later gets a page, turn the name into a link.
- **Status**: `in use` / `tried, dropped` (Notes says why) / `considered` — Chinese content: `在用` / `试过放弃` / `考虑过` (fixed words, vault-rules §Language).
- **Source**: `(code: path)` for what the code shows; `session <id>, <date>` (`会话 <id>，<date>`) for what a conversation showed; `(user, MM-DD)` for what the user said.
- From code: only core parts (models called, databases, main frameworks, external APIs), not every library.
- A linked row needs the other side: the entry's `## For us` gets a line "[[project]] (project): used for <role> (<status>)". `gleanings.py lint` checks both sides.
- Applies to `owner: team` projects too. Their code changes without the user; refresh it only when the user asks or gleanings-init re-runs.

## Writing links (Related entries)

One line per entry, saying **which open question / problem it helps and how**:

```markdown
- [[memvault]] (product): Open question "where to keep what the agent learns about the user" - its hosted memory API is one option to compare against. 2026-11-29
```

- Write both sides: the entry's `## For us` and the idea's `## Related entries`.
- "Related" without a concrete question is not allowed.
- §One-liner and Pain point
  - **Direction change** = the user re-aims the same idea ("this idea is now more like …"): who it is for, the
    problem it solves, or what it is. Narrowing the scope or platform ("iOS only", "only for me, on Sunday
    evenings"), or a new feature, is a detail (Details), not a direction change.
  - **One-liner**: one clear sentence saying what the idea is, as the user frames it in their latest messages, with
    the messages it rests on (`session <id> [n]`). Use the user's own sentence when it already says that clearly
    (quoted, `(user, MM-DD)`); otherwise write it yourself — never quote a question, a fragment or the sentence that
    only says why the user started. The direction changes → rewrite it to the new direction, old one into Changelog.
  - **Pain point**: only what the user actually said about the problem, quoted with `(user, MM-DD)` and the message.
    The user has not described one → write that it has not been mentioned yet (content language). Never fill it with
    a quote that is not about the problem, and never invent one; your own guess only as *Inference*. Background,
    variants and context go to Details.
