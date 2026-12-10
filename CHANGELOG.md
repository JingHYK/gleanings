# Changelog

## 0.5.0 — first public version

- **Research in, page out** (gleanings-ingest): share a link, paper, repo or product name and ask to look into it; the result is saved as a page with sources, what you said marked as yours, compared in a topic table, and linked to the ideas and projects it helps.
- **Ideas** (gleanings-idea): record an idea, flesh it out, and see what in the vault helps it.
- **Ask the vault** (gleanings-query): any agent can answer from what you researched and decided before, with links to the pages.
- **Background sync** (macOS, launchd): a conversation idle for 30 minutes is read in the background and the vault is updated with corrections, new facts, decisions and project progress. A cheap filter step first; writing only when there is something to write.
- **First build from your past conversations** (gleanings-init): you confirm the range and the proposal; reading and building run in the background, one checked page at a time.
- **Topics stay tidy** (gleanings-organize): topics are merged or split as they grow; "look at the inbox" goes through what waits for you.
- **Setup in Terminal or in conversation** (gleanings-setup): background sync on or off; the background runs on your Claude Code login (plan quota, pauses at 95% and continues by itself) or on your own Anthropic API key (kept in the macOS Keychain, with daily and first-build spending caps).
- Plain Markdown in a git repository; opens in Obsidian or any Markdown editor; works with Claude Code, Codex and Cursor.
