"""Join the curated foods with their values and write the file the app reads."""

import json

import pandas as pd

from pote_data.curation import category_of, portion_group_of
from pote_data.sources import GRAMS, NUTRIENTS

FORMAT_VERSION = 1

# Calories further than both of these from 4/4/9 are worth a look.
FAR_KCAL = 20
FAR_SHARE = 0.2

# TACO's terms of use require its citation.
CITATIONS = {
    "taco": "NEPA/UNICAMP. Tabela Brasileira de Composição de Alimentos (TACO). 4ª edição revisada e ampliada. Campinas, 2011.",
    "usda": "U.S. Department of Agriculture, Agricultural Research Service. FoodData Central. fdc.nal.usda.gov.",
}

COLUMNS = [
    "id",
    "name_pt",
    "name_en",
    "category",
    "portion_group",
    "state",
    "swatch",
    *NUTRIENTS,
    "raw_id",
    "aliases",
]


def join_values(curated: pd.DataFrame, source: pd.DataFrame) -> pd.DataFrame:
    """The published foods with their values, in the order of the curated file."""
    foods = curated.assign(
        category=category_of(curated, source),
        portion_group=portion_group_of(curated, source),
    ).merge(source[["id", *NUTRIENTS]], on="id", validate="one_to_one")
    foods["kcal"] = foods["kcal"].round().astype(int)
    foods[GRAMS] = foods[GRAMS].round(1)
    return foods


def far_from_macros(foods: pd.DataFrame) -> pd.DataFrame:
    """Foods whose calories are far from 4/4/9. Worth a look, but often correct."""
    estimate = 4 * foods["protein_g"] + 4 * foods["carb_g"] + 9 * foods["fat_g"]
    difference = (estimate - foods["kcal"]).abs()
    far = (difference > FAR_KCAL) & (difference > FAR_SHARE * foods["kcal"])
    return foods.assign(estimate=estimate.round().astype(int))[far]


def to_json(foods: pd.DataFrame) -> str:
    """One food per line, so a diff shows which foods changed."""
    rows = ",\n    ".join(compact(to_row(food)) for _, food in foods.iterrows())
    return f"""{{
  "version": {FORMAT_VERSION},
  "sources": {compact(CITATIONS)},
  "cols": {compact(COLUMNS)},
  "rows": [
    {rows}
  ]
}}
"""


def to_row(food: pd.Series) -> list:
    # Empty text and unknown numbers both become null.
    values = [
        None if pd.isna(food[name]) or food[name] == "" else food[name]
        for name in COLUMNS[:-1]
    ]
    return [*values, food["aliases"].split("|") if food["aliases"] else []]


def compact(value: object) -> str:
    return json.dumps(value, ensure_ascii=False)


def removed_ids(new: str, in_use: str) -> list[str]:
    """Ids the app uses today that the new file does not have."""
    return sorted(food_ids(in_use) - food_ids(new))


def food_ids(text: str) -> set[str]:
    data = json.loads(text)
    position = data["cols"].index("id")
    return {row[position] for row in data["rows"]}
