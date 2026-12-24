---
status: accepted
date: 2026-12-24
decision-makers: Marcus Xavier
---

# Publish not-applicable values as zero and missing values as null

## Context and Problem Statement

TACO has cells without a number: `Tr` (trace), `NA` (not applicable), `*` (under review) and empty (analysis not requested). The app adds up foods, so each of these has to become a number or an explicit "unknown". Turning an unknown into zero undercounts a lunchbox without telling anyone. Which ones are zero?

## Decision Drivers

* A total must never look exact when part of it is unknown.
* Common lunchboxes, such as chicken, rice and olive oil, must have complete totals.
* The rule must follow the source's own definitions.

## Considered Options

* `Tr` and `NA` are zero; `*` and empty are null
* Only `Tr` is zero; `NA`, `*` and empty are null
* Everything that is not a number is zero

## Decision Outcome

Chosen option: "`Tr` and `NA` are zero; `*` and empty are null", because "not applicable" is a statement about the food (meat has no fiber), while `*` and empty say that nobody knows.

A food with null energy, protein, carbs or fat is not published. Fiber may be null.

### Consequences

* Good, because every meat, egg and oil has a complete set of values.
* Good, because null has a single meaning in the dataset: unknown.
* Bad, because five TACO foods are left out, whole milk among them. It has to come from the USDA.
* Bad, because the app must handle null fiber, in 12 TACO foods and in some USDA foods.
* Bad, because pandas reads `NA` as missing by default. One forgotten argument undoes this decision without an error.

### Confirmation

A test reads the real TACO file and checks four foods: fiber of a raw meat is 0 (`NA`), fat of corn starch is 0 (`Tr`), cachaça is left out (empty), and whole milk is left out (`*`).

## Pros and Cons of the Options

### `Tr` and `NA` are zero; `*` and empty are null

* Good, because it follows the legend printed in the table.
* Neutral, because it trusts NEPA's use of `NA`. The 221 foods with `NA` fiber were checked by category, and none is a food where fiber is expected.

### Only `Tr` is zero; `NA`, `*` and empty are null

* Good, because it never states a zero that the source did not write.
* Bad, because 221 foods, including almost all meat, would have unknown fiber, and pure oils would have unknown protein and carbs. Most lunchboxes would show an incomplete total.

### Everything that is not a number is zero

* Good, because the app would never deal with null.
* Bad, because whole milk would have 0 kcal.

## More Information

Counts and definitions are in [the research on food composition sources](../research/2026-12-24-food-composition-sources.md). The full table of rules is in [the dataset reference](../dataset.md).
