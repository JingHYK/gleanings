# Changelog

## 0.7.0

- Archive original local Claude Code and Codex interactive conversations by default when background sync is on, before model calls and quota checks. Preserve original bytes independently of the knowledge base and Git history.
- Search the archive by keyword, source, date, or project, and read numbered original messages by session and snapshot ID, even after the source application removes its copy.
- Keep earlier snapshots recoverable across appends and rewrites, verify their hashes, and recover interrupted captures. Pause automatic capture when background sync is off; uninstall retains existing archived conversations.

## 0.6.4

- Skip scripted Codex runs and identifiable Codex subagent sessions when reading conversation history. Keep interactive Desktop and Terminal conversations.

## 0.6.3

- Ask for the source text when a link cannot be read and the item cannot be identified. Continue when the user supplies the text or identifies the original.
- Keep discussion outcomes and decisions in one place during sync. Preserve existing links when the discussion does not change their purpose.

## 0.6.2

- **Ideas and projects belong to topics**: each idea and project lists the topics (directions) it belongs to; every topic page shows them under "Our ideas & projects", next to its comparison tables. They are never rows of those tables.
- **Topics are tidied in the background**: when enough new research has come in since the last tidy-up (saved in a conversation or by the background sync), or a topic was created or redefined, the background job tidies the topics and tells you what changed. Questions for you go to the inbox. Without the background job, your agent does it in the conversation, as before.
- **Misplaced pages are corrected**: every tidy-up also checks where each entry, idea and project belongs, against each topic's definition. It moves only what is clearly misplaced, never what you placed yourself, and never changes a topic you created without asking.
- Safety: the background tidy-up may delete only topic pages Gleanings made, never one you created; deleting any other page, or changing a topic you created, is refused and not committed.

## 0.6.1

- **Pages keep how sure you were**: a hedged view ("might", "fairly useful") is never written as a firm one, in the page body, its summary and its Decisions; the first build's checks count it as a serious error.
- **Links back only what they show**: a page cites a web page only for what that page says when opened; what the agent said in the conversation is marked as the agent's.
- **`via` says how an item reached you**, including the agent's own search.
- **Headings**: the template's section headings stay English; subheadings written inside a section follow the page's language.
- **Used & considered**: a row's status agrees with its note.
- README opening rewritten.

## 0.6.0

- **Codex as the background account**: sync, the first build and its checks can all run on your Codex login, with Codex's own quota read after each step (pauses at 95%, continues after the reset). On a Mac with only Codex installed it is the default. Claude Code and Codex conversations are synced into the same vault either way.
- **Cursor is no longer read or linked.**
- **First build reads the source before it decides**: the proposal opens your original message before it reclassifies, drops or demotes an item, or asks you anything, so it no longer asks what you already said or drops a product you asked about by name.
- **"Not final yet" is kept**: agreement that comes with a condition or a reservation is recorded with it, and the checks treat a lost condition as a serious error.
- **Notifications in plain words**, in the language of your vault.
- Fixes: stopping a build from a conversation is never undone by a step running at the time; a failed step past the quota line pauses instead of counting as a failure; switching account ends the other account's quota pause; the background finds `codex` installed through npm or nvm.

## 0.5.0 — first public version

- **Research in, page out** (gleanings-ingest): share a link, paper, repo or product name and ask to look into it; the result is saved as a page with sources, what you said marked as yours, compared in a topic table, and linked to the ideas and projects it helps.
- **Ideas** (gleanings-idea): record an idea, flesh it out, and see what in the vault helps it.
- **Ask the vault** (gleanings-query): any agent can answer from what you researched and decided before, with links to the pages.
- **Background sync** (macOS, launchd): a conversation idle for 30 minutes is read in the background and the vault is updated with corrections, new facts, decisions and project progress. A cheap filter step first; writing only when there is something to write.
- **First build from your past conversations** (gleanings-init): you confirm the range and the proposal; reading and building run in the background, one checked page at a time.
- **Topics stay tidy** (gleanings-organize): topics are merged or split as they grow; "look at the inbox" goes through what waits for you.
- **Setup in Terminal or in conversation** (gleanings-setup): background sync on or off; the background runs on your Claude Code login (plan quota, pauses at 95% and continues by itself) or on your own Anthropic API key (kept in the macOS Keychain, with daily and first-build spending caps).
- Plain Markdown in a git repository; opens in Obsidian or any Markdown editor; works with Claude Code and Codex.
