---
status: accepted
date: 2026-12-24
decision-makers: Marcus Xavier
---

# Build food ids from TACO and NDB numbers

## Context and Problem Statement

The app saves lunchboxes in the user's browser, and each one points to foods by id. If an id changes between two versions of the dataset, a saved lunchbox loses a food or, worse, silently shows another one. Nobody can fix that from the server, because there is no server. What identifies a food?

## Decision Drivers

* An id must survive new source releases and new pipeline runs.
* Running the pipeline twice must give the same ids.
* Foundation Foods and SR Legacy describe some of the same foods.

## Considered Options

* The source's own food number: TACO number and USDA NDB number
* The USDA `fdc_id` for USDA foods
* A sequential number assigned by the pipeline
* A slug made from the name

## Decision Outcome

Chosen option: "The source's own food number", because it is the only identifier here that is stable, readable and needs no extra state.

Ids are `taco:<food number>` and `usda:<NDB number>`. A published id is permanent: it is never removed, reused or renumbered.

Foundation and SR Legacy share NDB numbers, so they share the `usda:` prefix. When both have the food, the Foundation row is used if it has energy, the three macros and fiber; otherwise the SR Legacy row is used.

### Consequences

* Good, because anyone can trace an id back to the row in the source file.
* Good, because a food that moves from SR Legacy to Foundation keeps its id, and saved lunchboxes get the newer values.
* Bad, because a saved lunchbox can show slightly different calories after an update, without warning.
* Bad, because the id does not say whether a USDA value came from Foundation or SR Legacy.
* Bad, because a food added by mistake has to stay in the dataset.

### Confirmation

The build fails on a repeated id, and when an id in the dataset that the app uses today is missing from the new one.

## Pros and Cons of the Options

### The source's own food number

* Good, because TACO's edition is closed, so its numbers will not change.
* Good, because NDB numbers stayed the same across the Foundation releases compared, from April 2023 to October 2026.
* Neutral, because NDB numbers come from the older USDA database. New Foundation foods still receive them, but the USDA could stop.

### The USDA `fdc_id` for USDA foods

* Good, because it is the official key of FoodData Central, used by its API and its web pages.
* Bad, because it changes: two breads received a new `fdc_id` between April 2025 and October 2026.

### A sequential number assigned by the pipeline

* Good, because it depends on no source.
* Bad, because it needs a file that maps numbers to foods, and losing or reordering that file breaks every saved lunchbox.

### A slug made from the name

* Good, because it is the easiest to read.
* Bad, because fixing a typo or improving a translation would change the id.

## More Information

Based on [the research on food composition sources](../research/2026-12-24-food-composition-sources.md). How the app stores lunchboxes is in `../pote/docs/decisions/0003-keep-user-data-in-local-storage-behind-tanstack-query.md`.
