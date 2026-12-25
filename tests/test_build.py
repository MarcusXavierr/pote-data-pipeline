"""Run the real command on the real source files, in a folder of its own.

A build takes seconds, so each test runs it once and checks everything it can.
"""

import json
import os
import subprocess
import sys
from pathlib import Path

import pytest

from pote_data.curation import SWATCHES

RAW = Path(__file__).parents[1] / "data/raw"

HEADER = "id,source_name,name_pt,name_en,category,portion_group,state,swatch,raw_id,aliases,note"
COOKED_RICE = 'taco:3,"Arroz, tipo 1, cozido","Arroz branco, cozido","White rice, cooked",,,cooked,rice,taco:4,agulhinha|arroz agulhinha,'
RAW_RICE = 'taco:4,"Arroz, tipo 1, cru","Arroz branco, cru","White rice, raw",,,raw,rice,,agulhinha,a doubt'
OLIVE_OIL = 'taco:260,"Azeite, de oliva, extra virgem",Azeite de oliva extra virgem,Extra virgin olive oil,,,,avocado,,,'
CHICKEN_LIVER = 'taco:400,"Frango, fígado, cru","Fígado de frango, cru","Chicken liver, raw",,,raw,beef,,,'
QUINOA = 'usda:20035,"Quinoa, uncooked","Quinoa, crua","Quinoa, raw",cereals,,raw,wheat,,quinua,'
MILK = 'usda:1077,"Milk, whole, 3.25% milkfat, with added vitamin D",Leite integral,Whole milk,dairy,drink,,dairy,,,'
SHORT_GRAIN_RICE = 'usda:20053,"Rice, white, short-grain, enriched, cooked","Arroz japonês, cozido","Short-grain white rice, cooked",cereals,,cooked,rice,,,'
ORANGE_JUICE = 'taco:209,"Laranja, baía, suco",Suco de laranja-baía,Navel orange juice,,drink,,carrot,,,'
BAKING_POWDER = 'taco:513,"Fermento em pó, químico",Fermento químico em pó,Baking powder,,,,dairy,,,'
OATS = "usda:20038,Oats (Includes foods for USDA's Food Distribution Program),Aveia,Oats,cereals,,raw,wheat,,,"


class Workspace:
    """A pipeline folder with the app next to it, like in ~/Projects."""

    def __init__(self, folder: Path):
        self.pipeline = folder / "pote-data-pipeline"
        self.output = self.pipeline / "dist/foods.json"
        self.tokens = folder / "pote/src/ui/styles/tokens.css"
        self.app_foods = folder / "pote/src/adapters/foods.json"

        (self.pipeline / "data/curated").mkdir(parents=True)
        (self.pipeline / "data/raw").symlink_to(RAW)
        self.app_foods.parent.mkdir(parents=True)
        self.tokens.parent.mkdir(parents=True)
        self.tokens.write_text(css(SWATCHES), encoding="utf-8")

    def curate(self, *rows: str) -> None:
        path = self.pipeline / "data/curated/foods.csv"
        path.write_text("\n".join([HEADER, *rows, ""]), encoding="utf-8")

    def write_last_output(self) -> None:
        self.output.parent.mkdir()
        self.output.write_text("the last good build")

    def build(self, *args: str) -> subprocess.CompletedProcess:
        return subprocess.run(
            [sys.executable, "-m", "pote_data", *args],
            cwd=self.pipeline,
            env={**os.environ, "PYTHONIOENCODING": "utf-8"},
            check=False,
            capture_output=True,
            encoding="utf-8",
        )


def css(swatches: list[str]) -> str:
    rules = "".join(
        f"  --food-{name}: #aabbcc;\n  --food-{name}-tint: #ddeeff;\n"
        for name in swatches
    )
    return f":root {{\n{rules}}}\n"


@pytest.fixture
def workspace(tmp_path):
    return Workspace(tmp_path)


def test_builds_the_file_the_app_reads(workspace):
    workspace.app_foods.write_text("the one in use")
    workspace.curate(
        COOKED_RICE, RAW_RICE, OLIVE_OIL, QUINOA, MILK, ORANGE_JUICE,
        SHORT_GRAIN_RICE, OATS, CHICKEN_LIVER, BAKING_POWDER,
    )  # fmt: skip

    result = workspace.build()

    assert result.returncode == 0, result.stderr
    text = workspace.output.read_text(encoding="utf-8")
    data = json.loads(text)
    assert data["version"] == 1
    assert "NEPA/UNICAMP" in data["sources"]["taco"]
    assert "FoodData Central" in data["sources"]["usda"]
    assert data["cols"] == [
        "id", "name_pt", "name_en", "category", "portion_group", "state", "swatch",
        "kcal", "protein_g", "carb_g", "fat_g", "fiber_g", "raw_id", "aliases",
    ]  # fmt: skip
    assert data["rows"][:6] == [
        ["taco:3", "Arroz branco, cozido", "White rice, cooked", "cereals", "starch", "cooked", "rice", 128, 2.5, 28.1, 0.2, 1.6, "taco:4", ["agulhinha", "arroz agulhinha"]],
        ["taco:4", "Arroz branco, cru", "White rice, raw", "cereals", "starch", "raw", "rice", 358, 7.2, 78.8, 0.3, 1.6, None, ["agulhinha"]],
        # Zero protein, carbs and fiber: "NA" in TACO is not unknown.
        ["taco:260", "Azeite de oliva extra virgem", "Extra virgin olive oil", "fats", "fat", None, "avocado", 884, 0, 0, 100, 0, None, []],
        ["usda:20035", "Quinoa, crua", "Quinoa, raw", "cereals", "starch", "raw", "wheat", 368, 14.1, 64.2, 6.1, 7.0, None, ["quinua"]],
        ["usda:1077", "Leite integral", "Whole milk", "dairy", "drink", None, "dairy", 61, 3.2, 4.8, 3.2, 0, None, []],
        # Zero fat and fiber: "Tr" in TACO is a trace.
        ["taco:209", "Suco de laranja-baía", "Navel orange juice", "fruits", "drink", None, "carrot", 37, 0.7, 8.7, 0, 0, None, []],
    ]  # fmt: skip

    short_grain, oats, liver, baking_powder = [
        dict(zip(data["cols"], row)) for row in data["rows"][6:]
    ]
    assert short_grain["fiber_g"] is None  # the USDA does not know it
    assert oats["fiber_g"] > 10  # only SR Legacy knows it
    assert liver["carb_g"] == 0  # -0.02 in TACO
    assert liver["portion_group"] == "protein"
    assert baking_powder["portion_group"] == "sauce"
    assert "-0.0" not in text  # equal to 0 in Python, but the app would show "-0"

    # Published, but reported: its calories are far from what the macros add up to.
    assert baking_powder["kcal"] == 90
    assert isinstance(baking_powder["kcal"], int)
    assert "taco:513" in result.stdout
    assert "taco:3" not in result.stdout

    assert workspace.app_foods.read_text() == "the one in use"


def test_refuses_bad_curation_and_says_why(workspace):
    workspace.write_last_output()
    workspace.curate(
        COOKED_RICE.replace("tipo 1", "tipo 2"),
        RAW_RICE.replace(",rice,", ",blue,"),
        SHORT_GRAIN_RICE.replace(",rice,,", ",rice,taco:3,"),
        'taco:458,"Leite, de vaca, integral",Leite integral,Whole milk,,,,dairy,,,',
        'taco:472,"Cana, aguardente 1",Cachaça,Cachaça,,,,dairy,,,',
        OLIVE_OIL.replace(",,,,avocado,", ",,oils,,avocado,"),
    )

    result = workspace.build()

    assert result.returncode == 1
    for problem in [
        "taco:3: source_name is not the name of this id",
        "taco:4: unknown swatch",
        "usda:20053: raw_id is not a published raw food",
        "taco:458: missing calories or a macro",  # "*" in TACO
        "taco:472: missing calories or a macro",  # an empty cell
        "taco:260: unknown portion_group",
    ]:
        assert problem in result.stderr.splitlines()
    assert workspace.output.read_text() == "the last good build"


def test_releases_to_the_app(workspace):
    workspace.curate(COOKED_RICE, RAW_RICE)

    result = workspace.build("--release")

    assert result.returncode == 0, result.stderr
    released = workspace.app_foods.read_bytes()
    assert released == workspace.output.read_bytes()
    lines = [line.strip() for line in released.decode("utf-8").splitlines()]
    foods = [line for line in lines if line.startswith('["taco:')]
    assert [json.loads(line.rstrip(","))[0] for line in foods] == ["taco:3", "taco:4"]

    workspace.curate(COOKED_RICE, RAW_RICE, OLIVE_OIL)
    update = workspace.build("--release")

    assert update.returncode == 0, update.stderr
    assert "taco:260" in workspace.app_foods.read_text(encoding="utf-8")


def test_never_releases_without_an_id_the_app_uses(workspace):
    in_use = '{"cols": ["name_pt", "id"], "rows": [["Arroz", "taco:3"], ["Feijoada", "taco:540"]]}'
    workspace.app_foods.write_text(in_use, encoding="utf-8")
    workspace.write_last_output()
    workspace.curate(COOKED_RICE, RAW_RICE)

    result = workspace.build("--release")

    assert result.returncode == 1
    assert "taco:540" in result.stderr
    assert "taco:3" not in result.stderr
    assert workspace.app_foods.read_text(encoding="utf-8") == in_use
    assert workspace.output.read_text() == "the last good build"


def test_never_releases_a_color_the_app_does_not_have(workspace):
    # Both names are still in the file, but neither color exists.
    dairy, fish = "--food-dairy: #aabbcc;", "--food-fish: #aabbcc;"
    tokens = css(SWATCHES).replace(dairy, f"/* {dairy} */")
    tokens = tokens.replace(fish, fish.replace("--food", "--old-food"))
    workspace.tokens.write_text(tokens, encoding="utf-8")
    workspace.app_foods.write_text("the one in use")
    workspace.curate(COOKED_RICE, RAW_RICE)

    result = workspace.build("--release")

    assert result.returncode == 1
    assert "dairy" in result.stderr
    assert "fish" in result.stderr
    assert "rice" not in result.stderr
    assert workspace.app_foods.read_text() == "the one in use"
    assert not workspace.output.exists()


def test_never_releases_to_a_folder_that_is_not_the_app(workspace):
    workspace.tokens.unlink()
    workspace.curate(COOKED_RICE, RAW_RICE)

    result = workspace.build("--release")

    assert result.returncode == 1
    assert "tokens.css" in result.stderr
    assert not workspace.app_foods.exists()
    assert not workspace.output.exists()
