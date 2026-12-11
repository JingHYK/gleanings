# topic

A topic = a set of things that can be compared + comparison tables. Rows are entries (with pages) or things looked into without a page; columns are dimensions.

## Template

```markdown
---
type: topic
title: <Topic name>
summary: …
aliases: []
created: YYYY-MM-DD
updated: YYYY-MM-DD
origin: ingest   # user (the user asked for it) | ingest | sync | init | organize
---

# <Topic name>

**Definition:** …
**Includes:** …
**Excludes:** … (→ [[other-topic]])

## Dimensions
| Dimension | Meaning | Added from |
|---|---|---|

## Products & repos
| Entry | Positioning | … |
|---|---|---|

## Papers & articles
| Entry | Problem | Approach | … |
|---|---|---|---|

## Notes
## Changelog
```

## Table rules

- Cells: short phrases, ≤ ~15 words. Details live on the entry page. A cell's claim carries the same source as the entry page states (do not cite an official page for something the entry page says came from a conversation). Keep both `## Products & repos` and `## Papers & articles` headings (empty table → "none yet", fixed words in vault-rules §Language). No build-process text in pages.
- `—` = not found; `n/a` = not applicable; `undisclosed` = not published by the owner.
- Too many columns → split into column groups (bold label above each table, same rows in the same order).
- An entry appears once in each topic it belongs to; it has one detail page.
- Products and repos share one table set (`## Products & repos`); papers and articles share `## Papers & articles`.
- **Rows without a page**: something that was actually looked into (facts were found about it) but does not get its own page — e.g. the other products checked in a comparison the user asked for. Its Entry cell is the plain name plus its link and `(no page, <session or source>, <date>)` (Chinese content: `（未建页，<会话或来源>，<日期>）`); other cells hold the facts found then. No `[[link]]` to a page that does not exist. When it later gets a page (the user researches it), replace the cell with `[[link]]` and keep the row. Things only named, never looked into, are not rows; they go to Notes as "also looked at: A, B" at most.

## Dimensions (columns)

- Every column has a row in `## Dimensions`: name (English), meaning (content language), `Added from` (what prompted it + date, e.g. "the user asked about it for their note-taking app, 2026-11-19" or "came with new entry X, 2026-12-01").
- Add a column when: the user asked about that aspect in conversation, or a new entry has an important aspect the table lacks.
- Adding a column is a direct write; mention it in the reply and log. The user can delete columns.
- Dimensions used only by the Papers & articles table are marked *(papers)*.

## New topics

- **The user asks for a topic** ("add a topic for X", "I want to start following X", "加一个 X topic") → create it now, `origin: user`, even with no entries yet. Draft Definition / Includes / Excludes and initial dimensions from what the user said; mention it in the reply.
- **A new item fits no existing topic** → create a new topic directly (`origin` = the running skill) and say so in the reply ("created topic X; tell me if you don't want it"). Do not ask first. A topic needs **at least 2 rows doing the same job** (entry pages or rows without a page, e.g. the item plus the closest work found while researching it). A direction the user explicitly asks to research becomes a topic even if all rows are without a page. With only the item itself, leave it uncategorized (`topics: []`); gleanings-organize creates the topic when a second similar entry arrives.
  - Prefer existing topics: create a new one only when every existing Definition / Excludes clearly leaves the item out.
  - Name the **direction**, not the item: the Definition must also cover the item's plausible peers ("agent memory", not "MemGPT").
  - If no direction broader than the item itself can be named, leave it uncategorized (`topics: []`); gleanings-organize looks at uncategorized entries together later.
- Topic filename = slug of the English topic name (`agent-memory.md`).
- A new topic page starts with the item's row, the rows of its peers looked into in the same research, and the columns the user asked about.
- Self-improvement and RSI are one topic; "is it RSI" is a column.
- Merging, splitting and redefining topics is gleanings-organize's job, not ingest's.

## Derived facts (do not write by hand)

`gleanings.py topics` computes, per topic: entry count, entries added in the last 30 days, last activity date, and which own-projects / ideas its entries serve (from the entries' `## For us` links). index.md shows them. Do not store these on the topic page; they are recomputed each time.

`## Our ideas & projects` on a topic page lists the ideas and own-projects whose `topics:` name this topic. `gleanings.py` writes it at every commit (it is placed before `## Notes`); never edit it by hand — change the idea's or project's `topics:` instead.

v1 has no parent/child topics and no hand-written topic relations; `Excludes (→ [[other-topic]])` is the only link between topics.

## Notes

- Cross-entry judgments and open questions.
- The user's own views marked **(user)**; agent judgments marked *Inference*.
