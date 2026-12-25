# Pote data pipeline

Builds the food dataset for Pote, a lunchbox (marmita) builder that adds up calories, protein, carbs, fat and fiber. It reads public food composition tables and a hand-reviewed list of foods, and writes one JSON file. The app is in `../pote`, a static site that loads this file in the browser. There is no server and no LLM at runtime.

The unit is the ingredient, not the dish: "parboiled rice, cooked" matters, "chicken stroganoff" matters less.

Read `docs/dataset.md` before changing the output, a column or a normalization rule. It is the contract with the app.

## Setup

Python 3.13 in `.venv`, with pip: `.venv/bin/pip install -r requirements.txt`. Use pandas for tables, `openpyxl` to read the TACO spreadsheet, Jupyter for experiments, `pytest` for tests and `ruff` for lint and format. Do not switch to uv, Poetry or Polars.

Run every command from the repository root:

```
.venv/bin/python -m pote_data            # check the data and write dist/foods.json
.venv/bin/python -m pote_data --release  # the same, and copy it to the app in ../pote
.venv/bin/pytest
.venv/bin/ruff check . && .venv/bin/ruff format --check .
```

`--release` writes nothing if the app would lose a food it uses today, or does not have one of our colors. It never commits or pushes in `../pote`: a push to `main` there deploys the site, so Marcus does it.

## Layout

| Path                       | Holds                                                                   |
| -------------------------- | ----------------------------------------------------------------------- |
| `data/raw/`                | Source files exactly as downloaded, committed. Never edit them          |
| `data/curated/foods.csv`   | One row per published food: names, category, portion group, state, swatch, raw food, aliases |
| `notebooks/`               | Experiments. The build never imports from here                          |
| `src/pote_data/`           | The build: read, normalize, join with the curated files, check, export  |
| `tests/`                   | Tests                                                                   |
| `dist/foods.json`          | The output, not committed here. `--release` copies it to `../pote/src/adapters/foods.json`, and it is committed there |

When a notebook finds a rule worth keeping, move it to `src/pote_data/` with a test.

## Traps in the source data

- Read TACO with `pd.read_excel(..., keep_default_na=False)`. By default pandas turns the text `NA` into NaN, the same as an empty cell, and here they mean different things: `NA` is zero, empty is unknown.
- `*` in TACO means "under review". Whole milk is one of those rows, so it comes from the USDA.
- TACO categories are separator rows in the sheet. Take the category from the row above, never from a range of food numbers.
- Use the USDA JSON files, not the CSV. The October 2026 Foundation CSV has no `food.csv` and no `food_nutrient.csv`.
- `fdc_id` can change when the USDA updates a food. Ids use the NDB number (`ndbNumber`).
- USDA energy: take nutrient `1008`, then `2048`, then `2047`. TACO also uses specific Atwater factors, so `2048` comes before `2047`.
- Foundation often has no fiber where SR Legacy does. Use a Foundation row only when it has all five values.
- TACO food 540 is called "L" in the spreadsheet. It is feijoada.
- Carbs are calculated by difference, so some meats come out slightly negative. Negative carbs become 0.
- Carbs include fiber in both sources. Never add fiber to carbs, and never compare them with Brazilian labels, where fiber is separate.

## Curation

An LLM drafts the rows in `data/curated/` and Marcus reviews them in the diff. The build never calls an LLM.

- Never invent a nutrient value, and never type one into a curated file. Values come only from `data/raw/`.
- Add a USDA food only when TACO does not have it or has no values for it.
- Copy `source_name` from the source file, never from memory. It is what proves the id is right. Put any doubt in `note`.
- Write `name_pt` the way people say it, with the preparation after a comma: "Peito de frango sem pele, grelhado", "Arroz branco, cozido". Do not copy TACO's inverted order ("Frango, peito, sem pele"). The app's search ranks foods by how early the word appears, so do not start with words people would not say.
- `aliases` is one cell with names split by `|`, such as `aipim|macaxeira`. An alias is another name for the same food, never for a similar one. Foods made from the same ingredient repeat its aliases.
- Fill `portion_group` only when the food differs from the default of its category. Choose by how people use the food in a lunchbox, with the rules in `docs/dataset.md`.
- Pick the swatch from the list in `docs/dataset.md`. Never write a hex color: the app owns the colors.
- The swatch names are kept by hand in two places: `SWATCHES` in `src/pote_data/curation.py` and `../pote/src/ui/styles/tokens.css`. When you add, rename or remove a color, change both, and the table in `docs/dataset.md`.
- A published id is permanent, because saved lunchboxes point to it. Never remove, reuse or renumber one.

## Language

Code, columns, comments and docs are in English. Food names have both languages, `name_pt` and `name_en`. Use the app's words: `Food`, `Lunchbox` (marmita), `swatch`.

## Credit

TACO is free to use in apps on the condition that NEPA/UNICAMP is credited, and that nobody presents the table as their own. The output carries the citations in `sources`; never drop them. Do not add data from TBCA, whose terms forbid commercial use and changes.

## Decisions and research

- `docs/decisions/` has the reasons behind the pipeline. Read it before changing sources, ids, null handling, curation or delivery. Accepted records are immutable: write a new one that supersedes the old. Use the `writing-madrs` skill, and only for decisions that are hard to reverse and had a real alternative.
- `docs/research/` has what was measured in the source files, with links, dates and checksums. Add an entry when external research changes the dataset, and link it from the ADR.
