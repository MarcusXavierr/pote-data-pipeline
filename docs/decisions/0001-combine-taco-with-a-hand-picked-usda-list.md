---
status: accepted
date: 2026-12-24
decision-makers: Marcus Xavier
---

# Combine TACO with a hand-picked USDA list

## Context and Problem Statement

Pote needs many versions of each ingredient (white, parboiled, brown, Japanese rice) with values that can be trusted, for users in Brazil first. No single open table covers that. Which sources does the dataset use, and how much of each?

## Decision Drivers

* The license must allow a commercial app and changes to the data.
* Brazilian foods come first: local cuts of meat, cassava flour, carioca beans.
* Search results must be useful to a Brazilian user, not only complete.
* Every published food needs a reviewed Portuguese name, category and swatch.

## Considered Options

* TACO plus a hand-picked list of USDA foods
* TACO plus the USDA filtered by category
* TACO plus the whole USDA (Foundation and SR Legacy)
* TACO alone
* TBCA

## Decision Outcome

Chosen option: "TACO plus a hand-picked list of USDA foods", because it fills TACO's gaps without filling the search with foods Brazilians do not buy, and because one person can review every row.

A USDA food enters the list only when TACO does not have it or has no values for it. There is no fixed size; the list grows when someone misses a food.

### Consequences

* Good, because each search result is a food someone chose to include.
* Good, because the same food rarely appears twice, once from each source, so the app does not have to rank or merge duplicates.
* Bad, because a food nobody thought of is missing until someone adds it.
* Bad, because the choice of foods depends on one person's judgment.
* Bad, because the app must show credit to NEPA/UNICAMP. That is TACO's condition of use.
* Bad, because an international version needs this decision again: "only when TACO does not have it" makes sense only in Brazil.

### Confirmation

`data/curated/foods.csv` is the list of published foods. In review, a new `usda:` row needs a TACO gap that justifies it.

## Pros and Cons of the Options

### TACO plus a hand-picked list of USDA foods

* Good, because it covers known gaps: parboiled rice, short-grain rice, whole milk.
* Neutral, because starting with hundreds of rows instead of thousands makes the review possible but not quick.

### TACO plus the USDA filtered by category

* Good, because about 5,300 foods arrive with a rule instead of a choice for each one.
* Bad, because the noise is inside the useful categories too: SR Legacy has 954 beef items, mostly American cuts.
* Bad, because thousands of translated names would go out without a real review.

### TACO plus the whole USDA (Foundation and SR Legacy)

* Good, because nothing is missing, and 8,217 foods are only about 205 KB with gzip.
* Bad, because baby food, fast food and American brands would compete with rice and beans in the search.

### TACO alone

* Good, because there is one source, already in Portuguese.
* Bad, because it has no parboiled or Japanese rice, and whole milk has no values.

### TBCA

* Good, because it is the most complete Brazilian table and is still updated.
* Bad, because its terms forbid commercial use and any change to the content.

## More Information

Measurements and license texts are in [the research on food composition sources](../research/2026-12-24-food-composition-sources.md). Revisit when Pote leaves Brazil or adds packaged products, where Open Food Facts becomes a candidate.
