import json
import zipfile

import pandas as pd
import pytest

from pote_data.sources import NUTRIENTS, merge_usda, read_usda


@pytest.mark.parametrize(
    ("nutrients", "kcal"),
    [
        ({2047: 300, 2048: 200, 1008: 100}, 100),
        ({2047: 300, 2048: 200}, 200),
        ({2047: 300}, 300),
        ({2047: 300, 1008: 0}, 0),
    ],
)
def test_usda_energy_uses_the_first_id_with_a_value(tmp_path, nutrients, kcal):
    food = {
        "ndbNumber": 1,
        "description": "Rice, raw",
        "foodNutrients": [
            {"nutrient": {"id": i}, "amount": amount} for i, amount in nutrients.items()
        ],
    }
    path = tmp_path / "usda.zip"
    with zipfile.ZipFile(path, "w") as archive:
        archive.writestr("foods.json", json.dumps({"Foods": [food]}))

    assert read_usda(path)["kcal"].tolist() == [kcal]


def usda_table(**foods):
    return pd.DataFrame(
        [[food_id, *values] for food_id, values in foods.items()],
        columns=["id", *NUTRIENTS],
    )


def test_foundation_wins_only_when_complete_or_alone():
    foundation = usda_table(
        both=[1, 1, 1, 1, 1], gap=[1, 1, 1, 1, None], alone=[1, 1, 1, 1, None]
    )
    legacy = usda_table(both=[2, 2, 2, 2, 2], gap=[2, 2, 2, 2, 2], old=[2, 2, 2, 2, 2])

    merged = merge_usda(foundation, legacy).sort_values("id", ignore_index=True)

    # Whole rows, because values from the two files are never mixed in one food.
    expected = usda_table(
        alone=[1, 1, 1, 1, None],
        both=[1, 1, 1, 1, 1],
        gap=[2, 2, 2, 2, 2],
        old=[2, 2, 2, 2, 2],
    )
    pd.testing.assert_frame_equal(merged, expected, check_dtype=False)
