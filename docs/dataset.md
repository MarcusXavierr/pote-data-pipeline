# Dataset reference

This is the contract between the pipeline and the app in `../pote`. A change here usually needs a change there.

## File format

The app keeps the file in `../pote/src/adapters/foods.json`, and `python -m pote_data --release` puts it there. Nothing in the app reads it yet. Import it with `?url`, so Vite puts a hash in its name and the browser can cache it for a year.

One JSON file, with arrays instead of objects so the column names are not repeated on every row. Each food is on its own line, so a diff in `../pote` shows exactly which foods changed.

```json
{
  "version": 1,
  "sources": { "taco": "…citation…", "usda": "…citation…" },
  "cols": ["id", "name_pt", "name_en", "category", "portion_group", "state", "swatch", "kcal", "protein_g", "carb_g", "fat_g", "fiber_g", "raw_id", "aliases"],
  "rows": [
    ["taco:3", "Arroz branco, cozido", "White rice, cooked", "cereals", "starch", "cooked", "rice", 128, 2.5, 28.1, 0.2, 1.6, "taco:4", ["agulhinha"]],
    ["taco:4", "Arroz branco, cru", "White rice, raw", "cereals", "starch", "raw", "rice", 358, 7.2, 78.8, 0.3, 1.6, null, ["agulhinha"]],
    ["usda:20047", "Arroz parboilizado, cozido", "Parboiled rice, cooked", "cereals", "starch", "cooked", "rice", 123, 2.9, 26.0, 0.4, 0.9, "usda:20046", []]
  ]
}
```

The values above are real. The names and the category are examples until the curation is done.

`version` is the version of the format, not of the data. Increase it when a column is removed, renamed or changes meaning.

## Columns

All nutrient values are per 100 g of the food as described.

| Column | Type | Meaning |
| --- | --- | --- |
| `id` | text | `taco:<food number>` or `usda:<NDB number>`. Permanent |
| `name_pt` | text | Name shown in the app, written the way people say it: "Peito de frango sem pele, grelhado" |
| `name_en` | text | English name |
| `category` | text | One of TACO's 15 food groups, also used for USDA foods. See the list below |
| `portion_group` | text | The role of the food in a lunchbox, which decides its portion. One of the 12 names in "Portion groups" |
| `state` | `raw`, `cooked` or null | `cooked` covers boiled, roasted, grilled, fried and sautéed. Null when it does not apply, such as bread or cheese |
| `swatch` | text | One of the names in the list below |
| `kcal` | integer | Energy, as published by the source |
| `protein_g`, `carb_g`, `fat_g` | 1 decimal | Carbs include fiber |
| `fiber_g` | 1 decimal or null | Null means the source does not know |
| `raw_id` | id or null | The same food before cooking. See the rule below |
| `aliases` | list of text | Other names for the same food (regional, everyday, other spellings), used only for search. In `foods.csv` it is one cell, split by `\|` |

Round only when exporting. The app adds up portions, so earlier rounding would accumulate.

## Values that are not numbers

| In the source | In the dataset |
| --- | --- |
| `Tr` in TACO (trace, below what the lab can quantify) | `0` |
| `NA` in TACO (not applicable, such as fiber in meat) | `0` |
| Empty cell in TACO (analysis not requested) | null |
| `*` in TACO (under review) | null |
| Nutrient missing from a USDA food | null |
| Negative carbs | `0` |

A food with null `kcal`, `protein_g`, `carb_g` or `fat_g` is not published. With these rules, 592 of the 597 TACO foods have all four. The five left out are whole milk, skimmed UHT milk, pineapple yogurt, green coconut and cachaça.

"Tipo 2" white rice (`taco:5` and `taco:6`) has all four but is left out too. Its values are almost the same as "tipo 1", which is published as "Arroz branco".

Boiled taro from the USDA (`usda:11519`) is left out: it has 142 kcal, against 97 in TACO's raw taro (`taco:126`). Boiling adds no calories, so it is probably another variety.

## USDA values

| Value | Nutrient id |
| --- | --- |
| `kcal` | `1008`, then `2048`, then `2047` |
| `protein_g` | `1003` |
| `fat_g` | `1004` |
| `carb_g` | `1005` |
| `fiber_g` | `1079` |

Foundation and SR Legacy share NDB numbers, so the same id can exist in both. Use the Foundation row when it has all five values; otherwise use SR Legacy, if the food is there. Foundation often has no fiber: oats have 10.6 g in SR Legacy and nothing in Foundation. Never mix values from the two in one food.

## Columns only in `foods.csv`

| Column | Meaning |
| --- | --- |
| `source_name` | The food's name in the source file, with single spaces. The build compares it with the name of that `id`, which catches a wrong id |
| `note` | Why a row is doubtful, for the review. Empty when there is no doubt |

`category` is empty for TACO foods, because the build reads it from the spreadsheet. USDA foods need one.

`portion_group` is empty when the food follows the default of its category, so the file shows only the exceptions. The build fills it in for every food.

## Categories

`cereals`, `vegetables`, `fruits`, `fats`, `seafood`, `meats`, `dairy`, `beverages`, `eggs`, `sweets`, `miscellaneous`, `industrialized`, `dishes`, `legumes`, `nuts`

They follow TACO, including its odd choices: potato, cassava and cassava flour are `vegetables`.

## Portion groups

The app will divide the calories of a lunchbox by portion group. Vegetable, fruit, drink, cheese, sweet, sauce, nuts and fat get a fixed portion, and starch, beans, protein and dish share the calories that are left. Choose by how people use the food in a lunchbox, not by its category.

| Group | Foods | Default of |
| --- | --- | --- |
| `starch` | rice, pasta, bread, potato, cassava, farofa, flours, plantain | `cereals` |
| `beans` | beans, lentils, chickpeas | `legumes` |
| `protein` | meat, fish, eggs, tofu, whey | `meats`, `seafood`, `eggs` |
| `dish` | feijoada, stroganoff, pastries filled with meat | `dishes` |
| `vegetable` | broccoli, tomato, pumpkin, onion | `vegetables` |
| `fat` | oils, butter, bacon | `fats` |
| `sauce` | garlic, lime, soy sauce, salt, powders mixed into milk | `miscellaneous`, `industrialized` |
| `nuts` | nuts, seeds, peanut butter | `nuts` |
| `cheese` | cheese, requeijão | `dairy` |
| `sweet` | sugar, honey, chocolate, cake, dried fruit | `sweets` |
| `fruit` | fresh fruit | `fruits` |
| `drink` | milk, yogurt, juice, coffee | `beverages` |

For the foods in doubt:

- Yogurt, fermented milk and dairy drinks are `drink`.
- Powders mixed into milk are `sauce`: powdered milk, soy milk powder, cocoa, chocolate drink powder, farinha láctea. Whey is `protein`.
- Batata palha and potato chips are `sauce`. Bacon and toucinho are `fat`.
- Flours and starches cooked as a base are `starch`, soy flour included. Almond flour is ground nuts, so it stays `nuts`.
- Dried fruit and fruit in heavy syrup or paste are `sweet`, because 100 g of raisins is not a portion. Dried coconut stays `nuts`. Canned peach has few calories and stays `fruit`.
- Plantain, breadfruit, pinhão and pupunha are `starch`.
- Lime and its juice are `sauce`. Other fruit juices are `drink`.
- Pastries filled with meat are `dish`. Cheese pastel is `starch`.
- Give a cooked food the same group as the raw food in its `raw_id`. The build does not check this.

## Raw food link

Batch mode in the app weighs the raw food, because the water absorbed in cooking changes from kitchen to kitchen. `raw_id` tells the app which raw food a cooked one comes from.

- Fill it when cooking adds nothing but water or salt: boiled, roasted, grilled.
- Leave it null for fried and sautéed foods. The oil they absorb is not in the raw value, so the link would undercount calories.
- It points to a published food whose `state` is `raw`.

## Swatches

The swatch is the color of the food in the app. The dataset carries only the name, and the app turns it into `var(--food-<name>)`. Choose by how the food looks on the plate, not by its food group: carioca beans are `lentil`, black beans are `coffee`. Raw and cooked meat can have different colors. Every published food has one, so when nothing matches, use the closest color.

| Swatch | Foods |
| --- | --- |
| `rice` | rice, pasta, tapioca, couscous, potato |
| `wheat` | bread, oats, granola, farofa, breaded or fried fish, poultry roasted with skin |
| `chicken` | cooked chicken and turkey without skin, cooked pork loin, cooked white fish such as tilapia |
| `raw-pink` | raw chicken, turkey and pork |
| `butter` | butter, margarine, vegetable oils, banana, pineapple |
| `yolk` | egg, corn, polenta |
| `beef` | beef, lamb, fried or grilled fresh sausage |
| `red-bean` | red, purple and adzuki beans, liver, heart |
| `bean` | chocolate, cocoa, dried fruit |
| `coffee` | coffee, black beans, feijoada, soy sauce, cola, black olives |
| `lentil` | carioca beans, lentils, chickpeas, nuts, pork shoulder roast |
| `cured-meat` | sausage, calabresa, hot dog, ham, bacon, stroganoff, salmon, cooked shrimp |
| `tomato` | tomato, strawberry, red bell pepper |
| `beet` | beetroot, açaí, grape, eggplant |
| `carrot` | carrot, orange, papaya |
| `squash` | pumpkin, sweet potato, mango, passion fruit, honey |
| `greens` | broccoli, collard greens, spinach |
| `sprout` | lettuce, cucumber, zucchini, green beans |
| `avocado` | avocado, olive oil, green olives |
| `fish` | raw white fish, sardine |
| `dairy` | milk, yogurt, white cheese, tofu, salt |

A new swatch goes in the app's `src/ui/styles/tokens.css` and in `SWATCHES`, in `src/pote_data/curation.py`, and then in this table.

## Checks

The build fails when:

- an id is repeated, does not exist in the source files, or does not match its `source_name`;
- `raw_id` points to a food that is not published or is not raw, or is on a food that is not cooked;
- `swatch`, `state` or `category` is not in the lists above;
- a TACO food has a `category` in `foods.csv`;
- the `portion_group` of a food is not in the list above, or its cell in `foods.csv` repeats the default of its category;
- a food has no `kcal`, protein, carbs or fat;
- a food has no name, or two foods have the same `name_pt`, because the user could not tell them apart;
- a cell in `foods.csv` starts or ends with a space, which would hide a repeated name.

With `--release`, it also fails when:

- an id in the dataset that `../pote` uses today is missing from the new one;
- a swatch in the list above is not a color in the app's `tokens.css`.

The build only reports foods whose `kcal` is far from 4 × protein + 4 × carbs + 9 × fat, by more than 20 kcal and more than 20%. It cannot fail on that: TACO uses specific factors for each food, and 121 of the 519 foods compared differ by more than 10%, mostly vegetables.
