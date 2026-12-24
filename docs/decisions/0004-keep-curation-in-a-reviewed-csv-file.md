---
status: accepted
date: 2026-12-24
decision-makers: Marcus Xavier
---

# Keep curation in a reviewed CSV file

## Context and Problem Statement

The sources give numbers, but the app also needs a clean Portuguese name, an English name, a category, raw or cooked, a swatch color, the raw food behind a cooked one, and regional names such as aipim and macaxeira. An LLM is good at drafting these for hundreds of foods, and also makes confident mistakes. Where does this data live, and how does it get there?

## Decision Drivers

* The same input must always give the same dataset.
* A wrong name or swatch must be easy to find and fix, and the fix must not be lost on the next run.
* One person maintains this, so typing hundreds of rows by hand is a real cost.

## Considered Options

* A CSV file in git, drafted by an LLM and reviewed by a person
* The build calls an LLM and caches the answers
* A CSV file in git, written by hand
* Rules in code, with keywords that infer state, category and swatch

## Decision Outcome

Chosen option: "A CSV file in git, drafted by an LLM and reviewed by a person", because the LLM does the typing, and the build only reads rows that someone approved.

`data/curated/foods.csv` has one row per published food and is also the list of what gets published. Regional names are a column in it, so a new name for an ingredient has to be added to each of its foods. The file has no nutrient values.

### Consequences

* Good, because the build is deterministic, runs offline and needs no API key.
* Good, because every correction is a line in a diff, with an author and a date.
* Bad, because every row has to be read by a person, and attention drops after the first hundred. Small batches help.
* Bad, because the list of swatches exists in two repositories, here and in the app's CSS, and nothing keeps them equal automatically.
* Bad, because a new column means going through every row again.

### Confirmation

The build fails when a swatch or state is not in the allowed list, or when an id does not exist in the sources. Nothing in `src/pote_data/` calls the network.

## Pros and Cons of the Options

### A CSV file in git, drafted by an LLM and reviewed by a person

* Good, because which model drafted a row does not matter after the review.
* Neutral, because a CSV opens in any spreadsheet, which helps the review but makes it easy to break the encoding when saving.

### The build calls an LLM and caches the answers

* Good, because a new food is filled in with no manual step.
* Bad, because the result depends on the model and on the cache, and nobody has to look at it before it reaches users.

### A CSV file in git, written by hand

* Good, because every value is a deliberate choice.
* Bad, because it is days of typing before the first dataset exists.

### Rules in code, with keywords that infer state, category and swatch

* Good, because "cru" and "cozido" in TACO names already give the state of many foods.
* Bad, because color does not follow the name: carioca and black beans need different swatches. The exceptions would become a CSV anyway.
