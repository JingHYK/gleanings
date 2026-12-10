# article

An `article` page is for a long piece whose own argument or reporting matters (essay, interview, analysis, news report). If the article only relays a paper / product / repo, the original gets its own page; the article goes into that page's `via`, and gets its own page only when it adds something (an interview, an analysis, claims worth checking).

## Tracing originals

1. List the article's main claims (≤ 7).
2. For each, find the original: paper (arXiv / venue), official announcement, repo, interview transcript, filing.
3. Check each claim against the original: matches / overstates / misstates / not in original.
4. Each original that deserves its own page → run the matching type flow (lookup first) and link both ways.
5. WeChat / X / Xiaohongshu reposts: find the author's original post or the paper; the repost is `via`.

## Template

```markdown
# <Title, original>
> <summary>

| | |
|---|---|
| Author / outlet | … |
| Date | YYYY-MM-DD |
| Link | … |

## Claims
- <claim> - (where in the article / the source it cites)

## Original sources
- [[paper-or-product]] - which claims it backs

## Accuracy check
| Claim | Original says | Verdict |
|---|---|---|
| … | … (§x / link) | matches / overstates / misstates / not in original |

## Topic & similar entries
## For us
## Changelog
```
