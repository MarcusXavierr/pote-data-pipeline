"""Read the curated foods and check them against the sources."""

from pathlib import Path

import pandas as pd

from pote_data.sources import CATEGORIES, REQUIRED

STATES = ["raw", "cooked", ""]

# Each name is also a color in ../pote/src/ui/styles/tokens.css. Change both.
SWATCHES = [
    "rice",
    "wheat",
    "chicken",
    "raw-pink",
    "butter",
    "yolk",
    "beef",
    "red-bean",
    "bean",
    "coffee",
    "lentil",
    "cured-meat",
    "tomato",
    "beet",
    "carrot",
    "squash",
    "greens",
    "sprout",
    "avocado",
    "fish",
    "dairy",
]

# The role of a food in the lunchbox. The app divides the calories by it.
PORTION_GROUPS = [
    "starch",
    "beans",
    "protein",
    "dish",
    "vegetable",
    "fat",
    "sauce",
    "nuts",
    "cheese",
    "sweet",
    "fruit",
    "drink",
]

# The group of a food whose portion_group is empty in foods.csv.
DEFAULT_PORTION_GROUPS = {
    "cereals": "starch",
    "vegetables": "vegetable",
    "fruits": "fruit",
    "fats": "fat",
    "seafood": "protein",
    "meats": "protein",
    "dairy": "cheese",
    "beverages": "drink",
    "eggs": "protein",
    "sweets": "sweet",
    "miscellaneous": "sauce",
    "industrialized": "sauce",
    "dishes": "dish",
    "legumes": "beans",
    "nuts": "nuts",
}


def read_curated(path: Path) -> pd.DataFrame:
    """The published foods, all text. An empty cell is an empty string."""
    return pd.read_csv(path, dtype=str, keep_default_na=False)


def find_problems(curated: pd.DataFrame, source: pd.DataFrame) -> list[str]:
    """Every reason not to publish, one line for each. Empty means it is fine."""
    known = source.set_index("id")
    states = curated.drop_duplicates("id").set_index("id")["state"]
    problems = []

    def report(rows: pd.DataFrame, message: str) -> None:
        problems.extend(f"{food_id}: {message}" for food_id in rows["id"])

    report(curated[curated["id"].duplicated()], "repeated id")
    report(curated[~curated["swatch"].isin(SWATCHES)], "unknown swatch")
    report(curated[~curated["state"].isin(STATES)], "unknown state")

    padded = curated.apply(lambda column: column != column.str.strip()).any(axis=1)
    report(curated[padded], "a cell starts or ends with a space")

    unnamed = (curated["name_pt"] == "") | (curated["name_en"] == "")
    report(curated[unnamed], "missing name")
    report(
        curated[~unnamed & curated["name_pt"].duplicated(keep=False)],
        "another food has the same name_pt",
    )

    exists = curated["id"].isin(known.index)
    report(curated[~exists], "id does not exist in the sources")
    found = curated[exists]
    report(
        found[found["source_name"] != found["id"].map(known["source_name"])],
        "source_name is not the name of this id",
    )
    report(
        found[found["id"].map(known[REQUIRED].isna().any(axis=1))],
        "missing calories or a macro",
    )
    report(
        found[~category_of(found, source).isin(CATEGORIES.values())],
        "unknown category",
    )
    report(
        found[(found["category"] != "") & found["id"].map(known["category"]).notna()],
        "the source already has the category, leave it empty",
    )
    report(
        found[~portion_group_of(found, source).isin(PORTION_GROUPS)],
        "unknown portion_group",
    )
    default = category_of(found, source).map(DEFAULT_PORTION_GROUPS)
    report(
        found[found["portion_group"] == default],
        "portion_group is already the default of its category, leave it empty",
    )

    linked = curated[curated["raw_id"] != ""]
    report(
        linked[linked["raw_id"].map(states) != "raw"],
        "raw_id is not a published raw food",
    )
    report(linked[linked["state"] != "cooked"], "only a cooked food can have raw_id")
    return problems


def category_of(curated: pd.DataFrame, source: pd.DataFrame) -> pd.Series:
    """The curated category, or the one from the source when it is empty."""
    from_source = curated["id"].map(source.set_index("id")["category"])
    return curated["category"].where(curated["category"] != "", from_source)


def portion_group_of(curated: pd.DataFrame, source: pd.DataFrame) -> pd.Series:
    """The curated portion group, or the default of the category when it is empty."""
    default = category_of(curated, source).map(DEFAULT_PORTION_GROUPS)
    return curated["portion_group"].where(curated["portion_group"] != "", default)
