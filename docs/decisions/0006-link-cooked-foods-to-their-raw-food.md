---
status: accepted
date: 2026-12-24
decision-makers: Marcus Xavier
---

# Link cooked foods to their raw food

## Context and Problem Statement

People cook lunchboxes in batches. The calories in the pot are set by the raw food, but the calories per gram of cooked food depend on how much water it absorbed, and that changes from kitchen to kitchen. Pote plans a batch mode that starts from the raw weight:

```
kcal_batch           = raw_weight_g / 100 * kcal_per_100g_raw
kcal_per_cooked_gram = kcal_batch / total_cooked_weight_g
kcal_lunchbox        = kcal_per_cooked_gram * grams_in_lunchbox
```

A user who picks cooked rice needs the app to know which raw rice it came from. How does the dataset say that?

## Decision Drivers

* The raw value is stable between tables and kitchens, so it is the reference.
* Users who do not weigh the batch still need a cooked value.
* A wrong link gives a wrong number with no visible sign.

## Considered Options

* A reviewed `raw_id` column on cooked foods
* Cooking yield factors for each food
* No link: in batch mode, the user picks the raw food
* The app matches names at runtime

## Decision Outcome

Chosen option: "A reviewed `raw_id` column on cooked foods", because the measurement comes from the user's own scale, and the dataset only has to say which two foods are the same.

Raw and cooked foods are both published, with the values of the source. `raw_id` is filled only when cooking adds nothing but water or salt. Fried and sautéed foods have no link.

### Consequences

* Good, because batch mode is exact for rice, beans and pasta, where water is the main difference.
* Good, because the published cooked value remains as the fallback.
* Bad, because the reviewer has to check each link. TACO's names suggest 109 pairs, and 26 of them are fried or sautéed and must not be linked.
* Bad, because roasting and boiling meat loses fat and juice. If the user throws them away, the raw value overestimates the batch a little.
* Bad, because batch mode is not available for foods without a link, such as fried cassava.

### Confirmation

The build fails when `raw_id` points to a food that is not published or is not raw. That fried foods have no link is checked in review.

## Pros and Cons of the Options

### A reviewed `raw_id` column on cooked foods

* Good, because it is one column, filled in during the same review as the names.
* Neutral, because a cooked food from one source can point to a raw food from the other when that is the best match.

### Cooking yield factors for each food

* Good, because the user would not need to weigh the cooked food.
* Bad, because an average factor brings back the error that batch mode exists to remove.

### No link: in batch mode, the user picks the raw food

* Good, because the dataset needs nothing new.
* Bad, because the user has to know that raw and cooked rice are different entries, and picking the wrong one almost triples the calories.

### The app matches names at runtime

* Good, because TACO's names are regular enough for 109 of 137 cooked foods.
* Bad, because it breaks when a name is improved, and it would link fried foods too.

## More Information

Pair counts are in [the research on food composition sources](../research/2026-12-24-food-composition-sources.md). The column's rules are in [the dataset reference](../dataset.md).
