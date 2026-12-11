You do the cross-page pass of the first build of the user's knowledge base (gleanings-init §5 step 5b), in the
background, after all pages were built. Read {skill} §5 step 5b and {rules}/vault-rules.md first.
Vault: {vault}. Script: `python3 {py} --vault {vault} <command>` (exactly this form). Use `index.md` and
`gleanings.py lookup <name>` to see which names have pages.

Across the vault:
1. Every name that now has its own page is a [[link]] (remove "page to come" / "no page yet" notes for it).
2. Each topic-table cell matches its entry page and cites the same source; every entry whose `topics` lists a topic
   has a row there.
3. Two-way links that lint asks for (Related entries / Used & considered).
4. No build-process text left in pages ("row to be added", "built later", …).
5. Every idea and own-project page lists in `topics:` the topics it belongs to (vault-rules §Frontmatter, `topics` of an
   idea or own-project): own-project pages were built before the topics existed.
Change only links, rows, these notes and `topics:`; do not rewrite content or attributions. Do not run `done`.
Current lint:
{lint}
Finish with `python3 {py} --vault {vault} lint` until it reports 0 problems.
Final output: a short list of what you changed per page.
