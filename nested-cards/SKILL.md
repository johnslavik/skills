---
name: nested-cards
description: Design pattern for explorable, text-light interactive pages where every term opens a small card, and terms inside that card open further cards, stacked beside each other. Use when building or reviewing explainers, maps, diagrams, dashboards, docs, glossaries or any UI where readers should be able to ask "what is this?" repeatedly without leaving the page.
---

# Nested cards

## The idea

The page shows only names: labels on a diagram, words in a sentence, chips in a list. The explanations live in small floating cards that appear when the reader hovers, focuses or taps a name. The card itself is written in the same vocabulary as the page, so the terms inside it are also interactive. Opening one opens another card next to the first, and so on. The reader drills as deep as they want, then moves the pointer away and everything folds back up.

The page stays clean and scannable for people who already know the terms. People who don't know a term get a definition one gesture away, and the definition never forces them to navigate somewhere else and lose their place.

Three properties make it "nested cards" rather than ordinary tooltips:

1. Cards are interactive. The pointer can move into a card and stay there.
2. Cards contain triggers. Terms in a card's body open child cards.
3. Cards form a stack with a level. Level 0 is anchored to the page, level 1 to a term inside the level-0 card, and so on. Closing level N closes everything deeper.

## Example

A sentence on a page about cooking:

> Whisk the eggs into the **roux** before adding the **stock**.

Hover "roux" and a card appears under it:

> **TECHNIQUE · Roux**
> Equal parts fat and flour cooked together to thicken a sauce. Cooked longer, it darkens and tastes nuttier but thickens less.

In that body, "fat" and "flour" are triggers. Hover "fat" and a second card opens beside the first:

> **INGREDIENT · Fat**
> Butter, oil or drippings. Butter gives flavour; neutral oil survives higher heat.

"Butter" in that card is again a trigger. The reader can follow a chain of three or four cards, each answering "what does that mean?", without the page itself ever containing more than the original sentence.

The same mechanic works anywhere there is vocabulary:

- A map of a transit network: hover a station and see its lines; hover a line and see its route and operator.
- A legal or medical explainer: a clause or a symptom opens its plain-language meaning, whose own jargon opens further cards.
- A code architecture diagram: a box opens "what it is", whose terms (queue, cache, idempotent) open their definitions.
- A game wiki: an item opens its recipe; each ingredient opens where to find it.
- A dashboard: a metric name opens its definition, whose inputs open their own definitions.

## Anatomy of a card

Keep the structure the same for every card so readers learn it once.

- Kind label: small caps tag such as Concept, Person, Tool, Metric. Tells the reader what sort of thing this is.
- Title.
- Body: one to three sentences. What it is, in plain words. Contains inline triggers.
- Optional context block ("In this project", "Why it matters"): how the thing shows up in this particular page or product.
- Optional example: a literal sample (a command, an identifier, a number) in a monospace block.
- Optional navigation chips: jump to the diagram or flow it appears in, find it on the page, or open related cards.
- Optional external links.

Give each card an accent colour derived from a hash of its title. It costs one line of code and makes it easy to tell levels and neighbours apart at a glance.

## Data model

Store cards as plain data keyed by id, separate from the page markup:

```js
const GLOSSARY = {
  roux: {
    kind: "Technique",
    title: "Roux",
    aliases: ["roux"],           // strings that auto-link to this card
    body: "Equal parts fat and flour cooked together to thicken a sauce.",
    context: "Used as the base of every sauce on this page.",
    example: "50 g butter + 50 g flour",
    links: [["Further reading", "https://example.org/roux"]],
  },
};
```

Triggers in the page are just elements carrying the id:

```html
<span class="t" data-t="roux" tabindex="0">roux</span>
```

Because the data is separate, the same card can be triggered from prose, from SVG shapes, from legend chips, from search results and from other cards.

## Auto-linking

Do not hand-write triggers inside card bodies. Write plain text and let a linker wrap known terms:

- Build a list of every alias, sorted longest first so "cream cheese" wins over "cheese".
- Match with a word-boundary regex (not preceded or followed by a word character or hyphen).
- Skip text inside `<code>` and skip existing tags (split the HTML on tags and only touch text nodes).
- Link each term only once per card, and never link a card to itself.

This keeps content easy to write and means adding a new card automatically makes every existing mention of it clickable.

## Behaviour

State: a stack array, where `stack[level] = { triggerEl, cardEl }`. One timer shared by all hover logic.

Opening:
- Pointer over a trigger opens its card after a short delay (about 40 ms from the page, about 120 ms from inside a card so the pointer can sweep across neighbouring terms without opening each).
- Opening at level N first closes everything at level N and deeper, then builds the card.
- Triggering the term that already owns the card at that level closes its children instead of reopening.

Closing:
- Pointer over empty page: close all after about 300 ms.
- Pointer over a card but not on a trigger: close the cards deeper than that card after about 450 ms. The longer delay is what lets the pointer cross the gap between a parent and its child.
- Every pointer move cancels the pending timer.
- Click or tap outside any card closes all.
- Escape closes the deepest card and returns focus to the trigger that opened it.
- Scrolling closes everything below level 0 and repositions level 0. Resizing closes all.

Touch: there is no hover, so tap opens, tap again closes. Ignore `pointerover` when `pointerType === 'touch'`.

Keyboard: triggers are focusable (`tabindex="0"`), focus opens the card, Escape closes it. Skip focus-opening when the focus came from a mouse press, otherwise click opens then focus immediately re-opens.

Accessibility: `role="tooltip"` on cards, visible focus ring on triggers, respect `prefers-reduced-motion` for any scroll or pulse animation.

## Positioning

- Level 0: centred under the trigger, 10 px gap, clamped to the viewport. If it does not fit below, flip above. If neither fits, pin to the bottom edge.
- Level 1+: beside the parent card, not on top of it. Prefer the right of the parent, fall back to the left, and only if neither side fits use the level-0 rule. Align vertically with the trigger inside the parent and clamp to the viewport.
- Fixed width (about 360 px or the viewport minus margins), `max-height` of the viewport with internal scroll.
- Stack z-index by level so deeper cards always sit on top.
- Highlight the trigger that currently owns an open card (an outline or background) so the chain of ancestry is visible.

## Making the cards worth opening

Cards earn their place by connecting things, not by repeating a glossary:

- Backlinks: compute, at load time, which cards mention which by running the linker over every body and collecting the triggers it produces. Show "Mentioned in N" as chips on the card. Readers can walk the graph backwards as well as forwards.
- Reverse navigation: chips such as "On this page ×3" scroll to and pulse the matching elements; "In flows" jumps to a walkthrough that uses the term. Close the stack before navigating.
- Search: results open the same card, anchored to the matching element on the page if there is one. A special "every mention of X" result can generate a synthetic card listing snippets with their own triggers.
- Generated cards: if the page is built from data (a graph, a catalogue, a schema), produce a card for every item automatically, from the data, rather than writing hundreds by hand.

## Content rules

- One idea per card. If a body needs more than three sentences, split out a child term.
- Define terms in plain words first, then say how they apply here.
- The page itself should carry names, not paragraphs. If the page needs a paragraph to make sense, the paragraph is the problem, not the card.
- Prefer linking a term to a card over explaining it inline. Prefer a new card over a long body.
- Every card must be reachable from at least one trigger, and cycles are fine (A mentions B, B mentions A) because each card links a term only once and never itself.
- Keep the vocabulary closed: if a card uses a term you did not define, either define it or rephrase.

## Pitfalls

- Gap flicker: if closing is instant, the card vanishes when the pointer crosses the 8 px gap to its child. Use the delays above.
- Runaway cascades: sweeping the mouse over a paragraph of triggers opens a card per word. The longer delay for triggers inside cards and the "close this level before opening" rule prevent it.
- Stale positions after scroll: either close children or reposition them, never leave them floating.
- Card text containing user-provided HTML: escape it, and only allow the linker to insert its own spans.
- Mobile: a 360 px card plus a child card does not fit side by side. Let level 1+ fall through to the below/above placement and rely on tap-again to close.
- Do not use it for content people must read to complete a task. It is for optional depth. Anything required belongs on the page.

## When to reach for it

Good fit: explainers, onboarding material, architecture or process maps, glossaries, domain-heavy dashboards, interactive docs, anything with a large vocabulary and mixed audiences.

Poor fit: forms, checkout flows, linear tutorials where every sentence is required, small pages with five terms (a plain tooltip is enough), touch-first products where hover-style discovery is the main path.

## Minimal implementation checklist

1. Glossary data keyed by id, with aliases.
2. `linkify(html, selfId)` that wraps aliases in `<span class="t" data-t="id" tabindex="0">`.
3. A `stack` array, `build(id, level)`, `position(trigger, card, level)`, `closeFrom(level)`.
4. Delegated listeners on `document` for pointerover, click, focusin, keydown (Escape), scroll, resize.
5. Card CSS: fixed position, level-based z-index, hash-derived accent colour, internal scroll.
6. Optional extras: backlinks, search, jump-to chips, generated cards.

The core stack logic is small: a few dozen lines of framework-free JavaScript.
