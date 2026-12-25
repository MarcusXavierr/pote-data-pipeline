import pandas as pd
import pytest

from pote_data.curation import find_problems


@pytest.fixture
def source():
    return pd.DataFrame(
        [
            ["taco:1", "Arroz, cozido", "cereals", 128.26, 2.52, 28.06, 0.23, 1.56],
            ["taco:2", "Arroz, cru", "cereals", 357.8, 7.16, 78.76, 0.33, 1.64],
            ["taco:9", "Leite", "dairy", 61.0, None, 4.8, 3.25, 0.0],
            ["usda:5", "Quinoa, uncooked", None, 368.0, 14.12, 64.16, 6.07, None],
        ],
        columns=["id", "source_name", "category", "kcal", "protein_g", "carb_g", "fat_g", "fiber_g"],
    )  # fmt: skip


@pytest.fixture
def curated():
    return pd.DataFrame(
        [
            ["taco:1", "Arroz, cozido", "Arroz, cozido", "Rice, cooked", "", "", "cooked", "rice", "taco:2", "agulhinha"],
            ["taco:2", "Arroz, cru", "Arroz, cru", "Rice, raw", "", "", "raw", "rice", "", ""],
            ["usda:5", "Quinoa, uncooked", "Quinoa, crua", "Quinoa, raw", "cereals", "", "raw", "wheat", "", ""],
        ],
        columns=["id", "source_name", "name_pt", "name_en", "category", "portion_group", "state", "swatch", "raw_id", "aliases"],
    )  # fmt: skip


def test_good_rows_have_no_problems(curated, source):
    assert find_problems(curated, source) == []


@pytest.mark.parametrize(
    ("row", "changes", "problem"),
    [
        (0, {"id": "taco:2"}, "taco:2: repeated id"),
        (0, {"id": "taco:77"}, "taco:77: id does not exist in the sources"),
        (0, {"source_name": "Feijão"}, "taco:1: source_name is not the name of this id"),
        (1, {"id": "taco:9", "source_name": "Leite"}, "taco:9: missing calories or a macro"),
        (0, {"swatch": "blue"}, "taco:1: unknown swatch"),
        (0, {"state": "fried"}, "taco:1: unknown state"),
        (2, {"category": ""}, "usda:5: unknown category"),
        (2, {"category": "grains"}, "usda:5: unknown category"),
        (0, {"category": "meats"}, "taco:1: the source already has the category, leave it empty"),
        (0, {"portion_group": "carbs"}, "taco:1: unknown portion_group"),
        (0, {"portion_group": "starch"}, "taco:1: portion_group is already the default of its category, leave it empty"),
        (2, {"portion_group": "starch"}, "usda:5: portion_group is already the default of its category, leave it empty"),
        (0, {"name_en": ""}, "taco:1: missing name"),
        (0, {"name_pt": ""}, "taco:1: missing name"),
        (0, {"name_pt": "Arroz, cru"}, "taco:1: another food has the same name_pt"),
        (0, {"name_pt": "Arroz, cru "}, "taco:1: a cell starts or ends with a space"),
        (0, {"raw_id": "taco:1"}, "taco:1: raw_id is not a published raw food"),
        (0, {"raw_id": "taco:3"}, "taco:1: raw_id is not a published raw food"),
        (2, {"raw_id": "taco:2"}, "usda:5: only a cooked food can have raw_id"),
    ],
)  # fmt: skip
def test_reports_a_broken_row(curated, source, row, changes, problem):
    curated.loc[row, list(changes)] = list(changes.values())
    assert problem in find_problems(curated, source)
