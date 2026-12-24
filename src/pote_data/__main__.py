"""Check the food data and write dist/foods.json. Run it from the repository root."""

import argparse
import re
import sys
from pathlib import Path

from pote_data.curation import SWATCHES, find_problems, read_curated
from pote_data.dataset import far_from_macros, join_values, removed_ids, to_json
from pote_data.sources import load_sources

OUTPUT = Path("dist/foods.json")
APP_TOKENS = Path("../pote/src/ui/styles/tokens.css")
APP_FOODS = Path("../pote/src/adapters/foods.json")


def main() -> int:
    parser = argparse.ArgumentParser(prog="pote_data", description=__doc__)
    parser.add_argument(
        "--release",
        action="store_true",
        help=f"also write {APP_FOODS}, if nothing the app uses would break",
    )
    release = parser.parse_args().release

    if release:
        if not APP_TOKENS.exists():
            return fail([f"{APP_TOKENS} does not exist, so the app is not there"])
        colors = declared_colors(APP_TOKENS.read_text(encoding="utf-8"))
        missing = [name for name in SWATCHES if name not in colors]
        if missing:
            return fail(
                [f"{name}: {APP_TOKENS} has no such swatch" for name in missing]
            )

    source = load_sources(Path("data/raw"))
    curated = read_curated(Path("data/curated/foods.csv"))
    if problems := find_problems(curated, source):
        return fail(problems)

    foods = join_values(curated, source)
    text = to_json(foods)

    if release and APP_FOODS.exists():
        removed = removed_ids(text, APP_FOODS.read_text(encoding="utf-8"))
        if removed:
            return fail([f"{i}: the app uses this id, but it is gone" for i in removed])
    elif release:
        print("first release: the app has no dataset to compare with")

    # Every check is above this line, so a failed check changes no file.
    for path in [OUTPUT, APP_FOODS] if release else [OUTPUT]:
        path.parent.mkdir(exist_ok=True)
        path.write_text(text, encoding="utf-8")
        print(f"wrote {len(foods)} foods, {len(text.encode()) / 1024:.1f} KB: {path}")

    for food in far_from_macros(foods).itertuples():
        print(
            f"check {food.id} {food.name_pt}: {food.kcal} kcal, macros say {food.estimate}"
        )
    return 0


def declared_colors(css: str) -> set[str]:
    without_comments = re.sub(r"/\*.*?\*/", "", css, flags=re.DOTALL)
    return set(re.findall(r"(?<![\w-])--food-([\w-]+)\s*:", without_comments))


def fail(problems: list[str]) -> int:
    print("\n".join(problems), file=sys.stderr)
    print(f"{len(problems)} problems, nothing was written", file=sys.stderr)
    return 1


if __name__ == "__main__":
    sys.exit(main())
