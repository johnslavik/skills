---
name: doctor-ranking
description: >
  Research and rank doctors from a user-provided list using current public
  review profiles, then return a configurable top-N Markdown table with linked
  names, ratings, review counts, methodology, identity notes, and medical
  caveats. Use when the user asks to compare doctors, check opinions or
  reviews, find the best specialist, choose the top 5/10/15 physicians, or
  make a ranking or table of lekarze, doctors, or specialists, even if they
  only paste a provider list and do not explicitly ask for web research.
compatibility: Requires internet access and a web-search or URL-fetching tool.
metadata:
  cooked-with: johnslavik/skillcook
  cooked-with-version: "85270c7"
---

# Doctor ranking

Research every doctor in a supplied candidate list and produce a transparent
ranking of public online reputation. Rank the evidence, not clinical skill.

## Workflow

- [ ] Parse and deduplicate the complete candidate list while preserving
      titles, workplaces, cities, and other identity qualifiers.
- [ ] Resolve the requested result count. Use an explicit `top N`; otherwise
      default to 15.
- [ ] Research every candidate, batching or parallelizing searches when the
      available tools permit. Do not stop after finding N strong profiles.
- [ ] Verify each identity against specialty, current practice location,
      workplace, biography, and photograph where available.
- [ ] Capture rating evidence in a private working table before ranking.
- [ ] Rank eligible candidates using the rules below and audit every finalist.
- [ ] Render the exact output shape and run the final checklist.

## Inputs

- A candidate list is required. Ask for it if none was supplied.
- `N` is optional. Accept natural forms such as `top 3`, `najlepszych 10`, or
  `rank all`. Do not ask about N when it is absent; use 15.
- Specialty and target location are optional when they are already clear from
  the request or list heading. Ask one short question only when missing context
  prevents reliable identity matching.
- Match the user's language and locale in the response, including decimal and
  date formatting.

## Defaults

Use current, directly accessible individual-doctor pages. Prefer established
review portals and healthcare-provider pages that explain how ratings are
collected. Search results and snippets help locate profiles but are not primary
evidence when the direct page is available.

For every potentially useful source, record:

```text
doctor | identity qualifier | current location | source URL | rating | scale |
rating/review count | newest visible review | collection method | concerns
```

Link the doctor's name to the strongest relevant individual profile. If the
best corroborating source has a better identity page but no reviews, keep the
link on the review profile and mention the identity source only when needed.

## Eligibility

A candidate can enter the ranking only when all of these are sufficiently
supported:

1. The profile belongs to the named person.
2. The person has the requested specialty.
3. The person currently practices in the requested location, if one was given.
4. At least one individual rating source exposes both a score and sample size.

If fewer than N candidates qualify, return fewer than N and explain why. Never
pad the table with weak or mismatched profiles.

## Ranking rules

Normalize each displayed rating for comparison as `rating / maximum scale`,
but preserve its original scale in the table. Use judgment rather than
publishing a made-up composite score.

Order candidates by the strength of evidence:

1. High normalized rating supported by substantial, recent volume.
2. Agreement between independent platforms when the patient populations and
   ratings may overlap; agreement is corroboration, not additive volume.
3. Verified-visit or post-appointment collection methods over anonymous or
   unexplained ratings.
4. Current reviews and active local practice over stale profiles.
5. Exact identity confidence over name-only matches.

Apply diminishing returns to volume: 2,000 ratings are stronger than 200, but
not ten times stronger. When candidates remain close, break ties by
cross-platform agreement, recency, sample size, then identity/location
certainty. Lower a candidate for meaningful disagreement between platforms.
Do not hide that disagreement.

## Gotchas

- Ratings on 5- and 6-point scales are not directly comparable. Normalize for
  ordering, but always show the source's original value.
- Counts from different portals may contain the same patients. Never add them
  into a single total.
- A count may represent star ratings rather than written reviews. Call the
  evidence "public ratings/reviews" unless the source explicitly distinguishes
  them.
- Portal headline cities can be stale or reflect only one office. Inspect the
  current address list before excluding or including a doctor.
- Two doctors can share a full name. Never merge their reviews; add a concise
  qualifier such as workplace or specialty to the linked name.
- Rounded `5/5` scores do not prove every review is perfect. Treat the displayed
  number as portal-provided, not exact raw data.
- Do not use a clinic's Google Maps score as an individual doctor's rating.
  A review naming the doctor can be qualitative corroboration only.
- Down-weight stale secondary portals and state when their newest visible
  evidence is old.
- Ratings change. Include the exact access date and avoid words such as
  "definitive" or "objectively best".
- Public reputation is not clinical competence. Never infer treatment quality,
  board certification, or suitability for a condition from reviews alone.

## Output

Use exactly three columns unless the user requests more. Translate the prose
and headers into the user's language. For Polish, follow this template:

```markdown
Sprawdziłem publiczne profile wszystkich [M] osób. Oto końcowy ranking
reputacji online, stan na **DD.MM.YYYY**.

| # | Ortopeda | Publiczne oceny |
|---:|---|---|
| 1 | [Imię Nazwisko](https://direct-individual-profile.example) | Portal A 5/5 (173), Portal B 4,98/5 (230) |
| 2 | [Imię Nazwisko, kwalifikator](https://direct-individual-profile.example) | Portal A 5,93/6 (1884) |

Ranking uwzględnia ocenę po przeliczeniu skali, liczbę opinii z malejącą wagą,
zgodność między portalami, aktualność danych, pewność identyfikacji oraz
potwierdzoną praktykę w [miejsce]. Liczb z różnych portali nie sumowałem,
ponieważ część pacjentów może się powtarzać.

[Tylko jeśli potrzebne: krótka informacja o niejednoznacznych nazwiskach,
profilach lub lokalizacjach.]

Ranking mierzy wyłącznie reputację online, nie kompetencje kliniczne. Ostateczny
wybór warto dopasować do problemu medycznego i zweryfikować podczas konsultacji.
```

Replace `Ortopeda` with the requested specialty or a generic localized term
such as `Lekarz`. Keep each doctor name as a Markdown link to a direct
individual profile. Show each source as `Source rating/scale (count)` and keep
source values separate with commas.

Before responding, verify:

- The table has `min(N, eligible candidates)` rows and consecutive ranks.
- Every linked name resolves to the intended individual's direct profile.
- Every displayed score, scale, and count matches the cited page.
- Every finalist was checked again after ranking.
- The access date, methodology paragraph, and competence caveat are present.
- Identity, location, stale-data, and source-disagreement concerns are disclosed.
- No unsupported clinical claim appears.

---

<sub>[![Cooked with skillcook](https://img.shields.io/badge/cooked_with-skillcook-d97757)](https://github.com/johnslavik/skillcook)</sub>
