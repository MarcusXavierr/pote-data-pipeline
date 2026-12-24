# Architecture Decision Records

Each file records one architecturally significant decision, in [MADR](https://adr.github.io/madr/) format.

An accepted ADR is immutable. When a decision changes, do not edit the old record: write a new ADR and set the old one's `status` to `superseded by ADR-NNNN`.

| ADR | Decision | Status |
| --- | --- | --- |
| [0001](0001-combine-taco-with-a-hand-picked-usda-list.md) | Combine TACO with a hand-picked USDA list | accepted |
| [0002](0002-build-food-ids-from-taco-and-ndb-numbers.md) | Build food ids from TACO and NDB numbers | accepted |
| [0003](0003-publish-not-applicable-as-zero-and-missing-as-null.md) | Publish not-applicable values as zero and missing values as null | accepted |
| [0004](0004-keep-curation-in-a-reviewed-csv-file.md) | Keep curation in a reviewed CSV file | accepted |
| [0005](0005-commit-the-dataset-to-the-frontend-repository.md) | Commit the dataset to the frontend repository | accepted |
| [0006](0006-link-cooked-foods-to-their-raw-food.md) | Link cooked foods to their raw food | accepted |

The app has its own records in `../pote/docs/decisions/`.

## Adding one

Use the `writing-madrs` skill, number the record next in sequence, and add its row above in the same commit.
