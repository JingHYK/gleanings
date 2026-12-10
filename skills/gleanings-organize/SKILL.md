---
name: gleanings-organize
description: Tidy the topic structure of the user's personal knowledge base (KB) — merge, split or create topics based on candidates computed by gleanings.py. Use when `gleanings.py done` prints "ORGANIZE DUE", at the end of gleanings-init, or when the user says "reorganize the KB", "tidy the topics", "整理一下", "整理 topic". Also goes through inbox.md with the user when they say "look at the inbox", "what's in my inbox", "看看 inbox", "处理一下 inbox". Does not read conversations or research new items itself.
---

# gleanings-organize

Fix only the structural problems gleanings.py detects. Never re-classify the whole KB from scratch: re-judging topics that show no problem is what makes LLM classification flip back and forth.

## 0. Setup

Same as gleanings-ingest: `GLEANINGS_VAULT` / `GLEANINGS_PY` (absolute paths) or `~/.config/gleanings/config.json` (no config → gleanings-setup first). Rules: `../gleanings-ingest/references/vault-rules.md` and `../gleanings-ingest/references/topic.md`.

## 1. When it runs

- `gleanings.py done` prints `ORGANIZE DUE`. Threshold: new entries since the last organize ≥ max(10, 20% of the entry count at the last organize).
- The user asks ("tidy up the KB"). Run even if not due.
- At the end of gleanings-init (its topic list is the first organize; just record it, step 5).

## 2. Get the candidates

`gleanings.py organize-check` prints one line per candidate:

| Candidate | Detected when | Usual action |
|---|---|---|
| `thin` | topic has 1 row (entries + rows without a page), and already had 1 at the last organize (a full round with no growth) | dissolve: the entry goes back to uncategorized (`topics: []`, Topic & similar entries "uncategorized" in the content language), delete the topic page, fix `[[topic]]` links; a later second entry of the same kind re-creates a topic. Merge into another topic only if the entry does the same job as that topic's rows |
| `large` | more than 25 rows | split along the clearest grouping in its tables |
| `overlap` | two topics share at least half of the smaller one's entries | merge, or sharpen both Definitions / Excludes |
| `uncategorized` | 2 or more entries with `topics: []` | if ≥2 do the same job, create a topic for them (a topic needs ≥2 rows); otherwise leave them |

"no candidates" → record (step 5) and stop. Do not look for other things to change.

## 3. Decide each candidate

For each candidate:
1. Read the topic pages involved, including their `## Changelog` (earlier merges, splits and their reasons), and the entry pages' summaries.
2. Decide: merge / split / create / sharpen definition / keep. Keeping is a valid outcome; state why.
3. A topic with `origin: user` is never merged, split or deleted without the user: ask in the conversation (the proposal and the reason) and apply it only if they agree; run without the user (no one to ask) → leave it and say so in the reply.

## 4. Apply

- **Merge A into B**: move A's rows (including rows without a page) into B's tables (add any of A's columns B needs, with Dimensions rows), update `topics:` on each entry page and their `## Topic & similar entries`, add A's useful Notes to B, delete A's page, and fix `[[A]]` links elsewhere (Excludes lines, idea pages).
- **Split A**: create the new topic(s) (`origin: organize`), move the rows, update entry pages as above; A keeps what remains, with a narrower Definition.
- **Create from uncategorized**: as in `topic.md` §New topics, `origin: organize`.
- **Sharpen**: edit Definition / Includes / Excludes so the two topics no longer claim the same entries; move entries if needed.
- Each changed topic gets a Changelog line: what changed, why (the candidate line), date.
- Entry pages are never deleted.

## 5. Record and commit

1. `gleanings.py lint` — fix what it reports.
2. `gleanings.py organized` — records the entry count and per-topic counts as the new baseline.
3. `gleanings.py done "organize: <changes>"`.

## 6. Reply

In the user's language, one line per change with its reason, e.g. "Removed topic [[x]]; [[e]] is uncategorized again: x had 1 entry and gained none in the last round". Questions about user topics asked (and what the user answered). If nothing changed, say the KB was checked and nothing needed changing. Last, the inbox reminder (vault-rules §inbox.md format, **Reminder**) — not after §7, which just went through the inbox.

## 7. Going through the inbox

When the user asks to look at the inbox (no topic work needed):

1. Read `inbox.md`. List the `## Open` items, oldest first, one short line each, numbered; say how many are in `## Stale` (list them only if the user asks).
2. The user answers per item (or for all). By kind:

| Kind | User says yes | User says no |
|---|---|---|
| `ingest-proposal` | run gleanings-ingest for it (the item's source and reason are the input) | close it |
| `new-own-project` | create the own-project page (`mine/projects/`, template in `../gleanings-ingest/references/idea.md`, from what the item and the user say), link it from the pages the item names | close it |
| `sync-review` | apply the change the user chooses, by vault-rules §Write rules (old text + reason to Changelog) | close it, page unchanged |
| `init-proposal` | continue gleanings-init from its proposal step | close it |
| older `candidate-idea` / `edit-user-content` / `restructure` | gleanings-idea Record / the edit the user confirms / §3 of this skill | close it |

3. Close every handled item: move it to the end of `## Done` as `- [x] <the line as it was> — <what was done, or that the user did not want it>`, the reason in the content language (e.g. `— 已建项目页 [[pocket-notes]]`, `— 用户：不需要`). An item the user skips stays where it is.
4. `gleanings.py done "inbox: <n> handled"` (ingest / idea runs finish with their own `done`).
5. Reply: one line per item handled, and how many are still open.
