---
name: gleanings-organize
description: Tidy the topic structure of the user's personal knowledge base (KB) — merge, split or create topics based on candidates computed by gleanings.py, and review which topic each entry, idea and project belongs to. Runs in the background when due; use in a conversation when `gleanings.py done` prints "ORGANIZE DUE", at the end of gleanings-init, or when the user says "reorganize the KB", "tidy the topics", "整理一下", "整理 topic". Also goes through inbox.md with the user when they say "look at the inbox", "what's in my inbox", "看看 inbox", "处理一下 inbox". Does not read conversations or research new items itself.
---

# gleanings-organize

Fix the structural problems gleanings.py detects, and correct classifications that are clearly wrong (§3b). Never re-classify the KB from scratch: moving things that are not clearly wrong is what makes LLM classification flip back and forth.

## 0. Setup

Same as gleanings-ingest: `GLEANINGS_VAULT` / `GLEANINGS_PY` (absolute paths) or `~/.config/gleanings/config.json` (no config → gleanings-setup first). Rules: `../gleanings-ingest/references/vault-rules.md` and `../gleanings-ingest/references/topic.md`.

## 1. When it runs

It is due when new entries since the last organize ≥ max(10, 20% of the entry count at the last organize), or a topic was created or its Definition / Includes / Excludes changed since then (entries, ideas and projects written earlier may belong there).
- **In the background** (the usual case): the background job checks after every run, whoever wrote the new pages (ingest, idea, sync), and runs this skill when due, with no user present. A question for the user becomes an inbox item (`sync-review`), and the user gets a notification listing the changes.
- In a conversation: when `gleanings.py done` prints `ORGANIZE DUE` (the background job is not installed, auto sync is off, or the background organize failed 3 times and handed over).
- The user asks ("tidy up the KB"). Run even if not due.
- At the end of gleanings-init (its topic list is the first organize; just record it, step 5).

## 2. Get the candidates

`gleanings.py organize-check` prints one line per candidate:

| Candidate | Detected when | Usual action |
|---|---|---|
| `thin` | topic has 1 row (entries + rows without a page), and already had 1 at the last organize (a full round with no growth) | dissolve: the entry goes back to uncategorized (`topics: []`, Topic & similar entries "uncategorized" in the content language), delete the topic page (`gleanings.py rm-topic <name>`), fix `[[topic]]` links; a later second entry of the same kind re-creates a topic. Merge into another topic only if the entry does the same job as that topic's rows |
| `large` | more than 25 rows | split along the clearest grouping in its tables |
| `overlap` | two topics share at least half of the smaller one's entries | merge, or sharpen both Definitions / Excludes (a user topic involved → step 3) |
| `uncategorized` | 2 or more entries with `topics: []` | if ≥2 do the same job, create a topic for them (a topic needs ≥2 rows); otherwise leave them |
| `review` | there is at least one topic | the classification review, §3b — always, after the candidates above |

"no candidates" (no topics yet) → record (step 5) and stop. Do not look for other things to change.

## 3. Decide each candidate

For each candidate:
1. Read the topic pages involved, including their `## Changelog` (earlier merges, splits and their reasons), and the entry pages' summaries.
2. Decide: merge / split / create / sharpen definition / keep. Keeping is a valid outcome; state why.
3. A topic with `origin: user` is never changed without the user — merged, split, deleted, redefined (Definition / Includes / Excludes), used as a merge target, or rows moved into or out of it; only an idea's or project's `topics:` may list it (its generated section changes, nothing else): ask in the conversation (the proposal and the reason) and apply it only if they agree (then `gleanings.py rm-topic <name> --user-agreed`); in the background (no one to ask) → leave it and ask with an inbox item (`sync-review`), unless an Open or Stale item already asks it or the user already answered it in a Done item.

## 3b. Classification review

After the structural candidates are settled (so it sees the final topics), check where each thing belongs.

**Read:** every topic page's Definition / Includes / Excludes and the names in its tables; `index.md` (each page's summary and topics); for an entry whose placement looks doubtful, its page's summary and `## Topic & similar entries`; every idea and own-project page's summary and Goal / Pain point (open each one: a one-line summary is not enough to tell its direction).

**For each entry, idea and own-project, decide:**
1. Does each topic it lists still fit? It does not fit when the topic's Excludes name it or its kind, or when it does not do the job the Definition describes (for an idea or project: it is not itself something the Definition describes — a topic it only uses or needs is not its topic).
2. Is there another topic that clearly fits and is missing? An entry can be in several topics; an idea or project usually is in the topics of its direction.
3. Uncategorized entries, ideas and projects (`topics: []`): does a topic fit now? (`review … no topic yet:` lists the ideas and projects.)
4. **Moving or removing** a placement: only when it is clearly wrong — the Definition / Excludes decide it, not a loose keyword match; when both the current placement and another are defensible, keep it. **Adding** a missing topic: when the topic's Definition or Includes describe what the entry, idea or project is (an idea or project is "a product / method of this kind" in that direction). Check every idea and project against every topic this way; one left with no topic is a decision too — name it in the summary with the reason (e.g. "no topic covers voice changing").
5. A placement the user chose (the page's Changelog, a `(user …)` mark, or the user's answer in an inbox Done item says so) or an entry moved into or out of an `origin: user` topic's tables: do not change it — ask (conversation), or an inbox item in the background (§3 step 3).

**What a change touches (nothing else):**
- Entry moved, added or removed: its `topics:`; its `## Topic & similar entries` (which topic, the most similar entries there); the row removed from the old topic's table and added to the new one's — the new row's cells only from what the entry page already says, with the same sources, `—` for what it does not say (never research for it); a Changelog line on the entry and on each topic changed (what, why: which Definition / Excludes line).
- Idea or own-project: only its `topics:` and a Changelog line on it (also for a user's topic: its tables and Definition are not touched). The topic pages' `## Our ideas & projects` is regenerated by gleanings.py; ideas and projects are never rows.
- Never changed here: page content, For us lines, the user's words, sources.

## 4. Apply

- **Merge A into B**: move A's rows (including rows without a page) into B's tables (add any of A's columns B needs, with Dimensions rows), update `topics:` on each entry page and their `## Topic & similar entries`, replace A with B in the `topics:` of ideas and own-projects, add A's useful Notes to B, delete A's page (`gleanings.py rm-topic A`), and fix `[[A]]` links elsewhere (Excludes lines, idea pages).
- **Split A**: create the new topic(s) (`origin: organize`), move the rows, update entry pages as above, and put each idea and own-project that listed A in the part(s) of its direction; A keeps what remains, with a narrower Definition.
- **Dissolve a thin topic**: also remove it from the `topics:` of ideas and own-projects.
- **Create from uncategorized**: as in `topic.md` §New topics, `origin: organize`.
- **Sharpen**: edit Definition / Includes / Excludes so the two topics no longer claim the same entries; move entries if needed.
- Each changed topic gets a Changelog line: what changed, why (the candidate line), date.
- Entry pages are never deleted.

## 5. Record and commit

1. `gleanings.py lint` — fix what it reports in the pages you changed.
2. `gleanings.py organized` — records the entry count and per-topic counts as the new baseline.
3. `gleanings.py done "organize: <changes>"`.
In the background only step 1: Gleanings records and commits after the step.

## 6. Reply

In the background: the `SUMMARY:` line the task asks for (the changes, one short clause each, content language) and the inbox questions. In a conversation: in the user's language, one line per change with its reason, e.g. "Removed topic [[x]]; [[e]] is uncategorized again: x had 1 entry and gained none in the last round". Questions about user topics asked (and what the user answered). If nothing changed, say the KB was checked and nothing needed changing. Last, the inbox reminder (vault-rules §inbox.md format, **Reminder**) — not after §7, which just went through the inbox.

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
