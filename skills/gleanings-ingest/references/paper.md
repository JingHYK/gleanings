# paper

## Reading rules (evidence-first, adapted from [DeepPaperNote](https://github.com/917Dhj/DeepPaperNote), MIT)

- Read the **full text**, including appendix, tables and figures. Use the arXiv HTML version (`arxiv.org/html/<id>`) or the PDF. Abstract-only notes are not allowed; if the full text is unavailable, write `Read: abstract only` in the info table.
- Look at figures to understand them; do not embed figures. Refer as `(Fig. 3)`.
- Every claim on the page carries a location: `(§3.2)`, `(Table 1)`, `(App. C)`.
- Anything the paper does not report → write "Not reported" (Chinese content: "论文没有报告"). Never fill gaps from general knowledge.
- Each paragraph starts with its conclusion. Explain a technical term the first time it appears (one clause).
- Separate what the **authors claim** from what the **experiments show**. If they differ (e.g. abstract says "highest", table shows otherwise), say so under Evidence.
- Check internal inconsistencies between abstract, intro, body and versions.

## Template

```markdown
# <Paper title, original>
> <summary>

| | |
|---|---|
| Authors | names (affiliations) …; corresponding author |
| Date / venue | arXiv vN, YYYY-MM-DD; venue (only if verified) |
| Links | [paper](…) · [code](…) · [project page](…) |
| Paper type | method / system / theory / position / benchmark / empirical / human-subjects / survey (optionally a secondary type) |
| Read | full text (version, incl. appendix / figures); or "abstract only" and why |

## Problem
## How it works
## Evidence
## Real contribution
## Open source
## Authors & team
## Topic & similar entries
## For us
## Open questions
## Changelog
```

- **Problem**: what problem, for whom (quote the authors' stated users), in what setting; why existing approaches fall short.
- **How it works**: mechanism, model, training (what kind, on what data), inference. If it runs as a pipeline, add a workflow table: `| Step | Input | What happens | Output | New in this paper |` (3–7 steps).
- **Evidence**: main results with their setting and numbers; what baselines were used (are they strong / same scale?); what it proves; **what it does not prove** (≥ 1 concrete limiting point).
- **Real contribution**: what is actually new vs. prior work (check the closest prior work, cited or not); usable artifact or concept.
- **Open source**: checked in the repo / HF on a given date — code, weights, data, license, last commit. "Code coming soon" counts as not released.
- **Authors & team**: labs, prior related work by the same authors.

## Required questions by paper type

Classify the paper type first (one primary, at most one secondary). Answer every question of the primary type somewhere in the sections above (the section in brackets is where it usually goes). Also answer the secondary type's questions whenever the paper's conclusions rest on that part (e.g. a survey whose headline claim comes from its own experiment → answer the method questions on baselines and stability). Not answerable from the paper → "Not reported". A question with no natural section goes into How it works.

### method
1. What specific problem does it solve, and why is it worth solving? [Problem]
2. Where exactly do existing methods fall short? [Problem]
3. What is the key idea, and which challenges must be overcome to realize it? [How it works]
4. Which experiment or ablation supports each claimed gain, and which claims lack matching evidence? [Evidence]
5. Are the baselines current and equally tuned; how stable are the results (runs, error bars, significance)? [Evidence]
6. Under what data, scale and compute does it hold; what are its failure settings and costs? [Evidence]

### system
1. What problem, where is the bottleneck, why do existing systems fall short? [Problem]
2. What trade-offs does the design make — gains, costs, is the cost quantified? [How it works]
3. Which workloads are evaluated, are they representative, is the choice justified? [Evidence]
4. What is it compared against, equally tuned, absolute numbers reported? [Evidence]
5. Platform and scale evaluated; which costs or components go unmeasured? [Evidence]

### theory
1. What is proved (main theorems), and what kind of contribution is it? [How it works]
2. Full assumptions; which are strong; what happens when they fail? [Evidence]
3. Key idea of the proof; does it introduce a new technique? [How it works]
4. How far does it advance known results; is tightness discussed? [Real contribution]
5. Do experiments or examples support the results? [Evidence]

### position
1. What is the position, and why does it matter now? [Problem]
2. What supports it (reasoning, evidence, examples), and how far is that support from the position? [Evidence]
3. Which opposing views are engaged; are responses credible; any strawmen? [Evidence]
4. Call to action: who should do what; is the position falsifiable? [Real contribution]

### benchmark
1. Which capability do existing evaluations miss, and why is it needed? [Problem]
2. How is the task defined; design goals? [How it works]
3. Data: source, sampling, filtering, annotation, quality checks; what it covers and misses? [How it works]
4. Can the protocol be rerun: metrics, scoring (is an LLM judge checked against humans), human and random levels, uncertainty? [Evidence]
5. Main findings; do model differences show discrimination or fit to the protocol? [Evidence]
6. Which construct is claimed, how is it turned into tasks and metrics, what validity evidence? [Evidence]
7. Saturation and contamination: author evidence / visible risk factors / not reported? [Evidence]

### empirical (discovery / analysis)
1. Question and hypotheses; alternative explanations? [Problem]
2. What exactly is measured: subjects (model generation, scale, samples), tasks, operational definition? [How it works]
3. Do results hold across settings (models, prompts, seeds, samples); statistics reported? [Evidence]
4. Can the experiments separate explanations (controls, interventions), or only correlation? [Evidence]
5. Does the strength of the conclusion exceed the evidence? [Real contribution]

### human-subjects
1. Design; does the conclusion (causal / predictive / descriptive) exceed what the design supports? [Evidence]
2. Who are the participants, what is evaluated, compared with what? [How it works]
3. Primary outcome: prespecified? how measured, validated, rated? [Evidence]
4. Effect sizes and confidence intervals; primary vs. exploratory analyses kept apart? [Evidence]
5. Which bias or harm is most likely to overturn the conclusion? [Evidence]

### survey
1. Kind of review (systematic / scoping / narrative); what question? [Problem]
2. How was literature found and selected: sources, cutoff, inclusion criteria, count? [How it works]
3. Taxonomy axes; what falls outside them? [How it works]
4. How strong is the synthesized evidence; strong evidence vs. isolated claims separated? [Evidence]
5. How is evidence synthesized; what do conclusions rest on? [Real contribution]

(Qualitative and humanities types from DeepPaperNote are omitted; add when needed.)

## Quality checklist (paper)

See `checklist.md`; additionally:
- Paper type stated; every required question answered or "Not reported".
- At least one main number with its setting and baseline.
- Baseline strength commented on (scale, recency).
