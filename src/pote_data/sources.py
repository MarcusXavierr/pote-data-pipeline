"""Read TACO and the USDA files into one table, with values per 100 g."""

import json
import zipfile
from pathlib import Path

import pandas as pd

TACO_FILE = "Taco-4a-Edicao.xlsx"
FOUNDATION_FILE = "FoodData_Central_foundation_food_json_2026-10-29.zip"
LEGACY_FILE = "FoodData_Central_sr_legacy_food_json_2018-04.zip"

GRAMS = ["protein_g", "carb_g", "fat_g", "fiber_g"]
NUTRIENTS = ["kcal", *GRAMS]

# A food without one of these is not published.
REQUIRED = ["kcal", "protein_g", "carb_g", "fat_g"]

CATEGORIES = {
    "Cereais e derivados": "cereals",
    "Verduras, hortaliças e derivados": "vegetables",
    "Frutas e derivados": "fruits",
    "Gorduras e óleos": "fats",
    "Pescados e frutos do mar": "seafood",
    "Carnes e derivados": "meats",
    "Leite e derivados": "dairy",
    "Bebidas (alcoólicas e não alcoólicas)": "beverages",
    "Ovos e derivados": "eggs",
    "Produtos açucarados": "sweets",
    "Miscelâneas": "miscellaneous",
    "Outros alimentos industrializados": "industrialized",
    "Alimentos preparados": "dishes",
    "Leguminosas e derivados": "legumes",
    "Nozes e sementes": "nuts",
}

TACO_COLUMNS = {"kcal": 3, "protein_g": 5, "carb_g": 8, "fat_g": 6, "fiber_g": 9}

# The first id with a value wins.
USDA_NUTRIENT_IDS = {
    "kcal": [1008, 2048, 2047],
    "protein_g": [1003],
    "carb_g": [1005],
    "fat_g": [1004],
    "fiber_g": [1079],
}


def load_sources(raw_dir: Path) -> pd.DataFrame:
    """Every food of every source, one row per id. USDA foods have no category."""
    usda = merge_usda(
        read_usda(raw_dir / FOUNDATION_FILE), read_usda(raw_dir / LEGACY_FILE)
    )
    return pd.concat([read_taco(raw_dir / TACO_FILE), usda], ignore_index=True)


def read_taco(path: Path) -> pd.DataFrame:
    # By default pandas reads the text "NA" as an empty cell. Here "NA" is zero and
    # an empty cell is unknown.
    sheet = pd.read_excel(path, sheet_name=0, header=None, keep_default_na=False)
    is_food = pd.to_numeric(sheet[0], errors="coerce").notna()

    # A category is a row of its own, above its foods.
    category = sheet[0].where(sheet[0].isin(CATEGORIES)).ffill().map(CATEGORIES)

    taco = pd.DataFrame(
        {
            "id": "taco:" + sheet.loc[is_food, 0].astype(int).astype(str),
            "source_name": sheet.loc[is_food, 1].map(single_spaced),
            "category": category[is_food],
        }
    )
    for name, column in TACO_COLUMNS.items():
        taco[name] = pd.to_numeric(sheet.loc[is_food, column].map(taco_number))
    return without_negative_carbs(taco).reset_index(drop=True)


def taco_number(cell: object) -> float | None:
    if cell in ("Tr", "NA"):  # a trace, or not applicable
        return 0.0
    if cell in ("*", ""):  # under review, or not analyzed
        return None
    return float(cell)


def read_usda(path: Path) -> pd.DataFrame:
    with zipfile.ZipFile(path) as archive:
        (foods,) = json.loads(archive.read(archive.namelist()[0])).values()

    rows = []
    for food in foods:
        amounts = {n["nutrient"]["id"]: n.get("amount") for n in food["foodNutrients"]}
        row = {
            "id": f"usda:{food['ndbNumber']}",
            "source_name": single_spaced(food["description"]),
        }
        for name, ids in USDA_NUTRIENT_IDS.items():
            row[name] = next(
                (amounts[i] for i in ids if amounts.get(i) is not None), None
            )
        rows.append(row)
    return without_negative_carbs(
        pd.DataFrame(rows).astype(dict.fromkeys(NUTRIENTS, float))
    )


def merge_usda(foundation: pd.DataFrame, legacy: pd.DataFrame) -> pd.DataFrame:
    """Prefer Foundation, unless it lacks a value and SR Legacy has the food."""
    complete = foundation[NUTRIENTS].notna().all(axis=1)
    preferred = foundation[complete | ~foundation["id"].isin(legacy["id"])]
    return pd.concat(
        [preferred, legacy[~legacy["id"].isin(preferred["id"])]], ignore_index=True
    )


def without_negative_carbs(foods: pd.DataFrame) -> pd.DataFrame:
    # Carbs are calculated by difference, so foods without carbs can go below zero.
    return foods.assign(carb_g=foods["carb_g"].clip(lower=0))


def single_spaced(text: str) -> str:
    return " ".join(text.split())
