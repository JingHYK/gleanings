# Quality checklist (run before finishing)

Adapted from the final quality review of [DeepPaperNote](https://github.com/917Dhj/DeepPaperNote) (MIT), extended to all types. Fix every "no" before `gleanings.py done`.

**Content**
- [ ] Not a restatement of the abstract / landing page / tweet: the mechanism is explained (how it actually works).
- [ ] The user's question in this conversation is answered on the page, or the page says it could not be found.
- [ ] Type-specific required questions answered or "Not reported" (paper: `paper.md`).
- [ ] At least one real limitation or unproven point, concrete.
- [ ] Real contribution stated: what is new vs. closest prior work; artifact or concept.
- [ ] Open source checked at the source (repo / HF), with date.
- [ ] Marketing claims separated from verified facts (products).

**Provenance**
- [ ] Every number, date, funding amount, user count has a location or link.
- [ ] Author claims vs. agent inference clearly separated; inferences marked *Inference*.
- [ ] Every evaluative judgment of the agent's own ("key", "stronger", "rare", "the only one", "a good fit", "the main limitation is …"; in Chinese content "关键", "更强", "少见", "唯一", "适合", "主要局限是…"; comparisons with other work) is marked *Inference* unless a source on the page states it — check each section, including Evidence, Real contribution and Limitations.
- [ ] Second-hand claims traced or marked `unverified`.
- [ ] No guessed values; unknowns written `unknown` / `undisclosed` / "Not reported".

**Language & format**
- [ ] The template's headings, table headers, field names in English (subheadings you add follow the content language); content in the user's discussion language; user's English terms kept.
- [ ] Each paragraph opens with its conclusion; terms explained on first use.
- [ ] Topic table cells ≤ ~15 words.
- [ ] Peers looked into are rows (without a page if not researched by the user); things only named are not rows. A new topic has ≥2 rows doing the same job.
- [ ] Used / tried in an own-project → row in its `## Used & considered`, and the For us line on this page.
- [ ] The user is "the user" ("用户" in Chinese content), never "you" / "你".
- [ ] Fixed words (n/a, user marks, session refs, statuses …) in the page's content language (vault-rules §Language).

**Connections**
- [ ] Topic & similar entries names the closest 1–3 entries and how they differ, concretely. Each difference is either a fact with its source (or a link to the page that states it) or marked *Inference* — including one-line characterisations ("a rare graph + time approach", "少见的图 + 时间路线").
- [ ] Update mode: no existing sentence reworded; summary / Real contribution changed only when what the item is or why it matters changed, or they were wrong (vault-rules §Incremental updates).
- [ ] Every number, amount and date in the summary table at the top of the page carries its source in the same cell (a link, or "(see ## Team & timeline)" pointing to the sourced line). Company self-reported numbers say so ("self-reported", fixed words).
- [ ] For us names the specific idea question / project problem helped, or says there is no direct link yet.
- [ ] Both sides of every idea/project link written.
- [ ] An idea the user raised or took up has its page; an idea only the agent floated has none (a Possible opportunity line at most). A new topic, if created, is named for a direction and mentioned in the reply.
- [ ] Changelog line added.

- [ ] Every `(user …)` mark: the cited message is the user's and says it (not the agent's wording / cause / suggestion); conditional agreement kept conditional.
- [ ] License facts read from the LICENSE file when the API says Other / NOASSERTION.
