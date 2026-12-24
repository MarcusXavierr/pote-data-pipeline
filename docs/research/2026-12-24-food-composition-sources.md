# Research: food composition sources

- **Slug:** `2026-12-24-food-composition-sources`
- **Date:** 2026-12-24
- **Status:** complete
- **Triggered by:** Pipeline kickoff. The project brief chose TACO and the USDA; this checks that choice against the real files.
- **Informed:** ADRs [0001](../decisions/0001-combine-taco-with-a-hand-picked-usda-list.md), [0002](../decisions/0002-build-food-ids-from-taco-and-ndb-numbers.md), [0003](../decisions/0003-publish-not-applicable-as-zero-and-missing-as-null.md), [0005](../decisions/0005-commit-the-dataset-to-the-frontend-repository.md), [0006](../decisions/0006-link-cooked-foods-to-their-raw-food.md), and [the dataset reference](../dataset.md)

## Question

Which food composition tables can Pote use in an app that may become commercial, what is actually inside their files, and which details would produce wrong numbers if the pipeline ignored them?

## Files measured

All counts in this page come from these files, downloaded on 2026-12-24.

| File | Size | SHA-256 |
| --- | --- | --- |
| [Taco-4a-Edicao.xlsx](https://www.nepa.unicamp.br/wp-content/uploads/sites/27/2023/10/Taco-4a-Edicao.xlsx) | 315 KB | `a66b8ec528daeabc63bc2b015fc9bd8c6d76b941c2fc0ed93a4311d449302d14` |
| [Foundation Foods, October 2026, JSON](https://fdc.nal.usda.gov/fdc-datasets/FoodData_Central_foundation_food_json_2026-10-29.zip) | 681 KB | `dd414cc9f1a132626bad354ef6655972c78b44aff14f16114dc899708663c579` |
| [SR Legacy, April 2018, JSON](https://fdc.nal.usda.gov/fdc-datasets/FoodData_Central_sr_legacy_food_json_2018-04.zip) | 12.8 MB | `0fe8ae486a2c8eb42cb96413f058deb51863a46c8fb8eeb4b1fb45006dd338ef` |

## Sources

### [Publicações: orientações para utilização da TACO](https://nepa.unicamp.br/publicacoes/)
- **Authors / Org:** NEPA, Universidade Estadual de Campinas
- **Type:** terms of use
- **Published:** page from 2023, terms undated
- **Accessed:** 2026-12-24
- **Relevance:** high
- **What this contributed:** Permission to use TACO in an app without asking, and the condition that comes with it: visible credit to NEPA/UNICAMP.
- **Quoted:**
  > "observadas as orientações aqui estabelecidas, a utilização da base de dados da TACO independe de autorização adicional ou de procedimento específico de licenciamento junto ao NEPA/UNICAMP"

  > "É indispensável, entretanto, que a TACO não seja apresentada como produto originalmente desenvolvido pelo aplicativo ou pela ferramenta que a incorpora, devendo sua procedência e autoria institucional ser claramente identificadas."

### [Tabela Brasileira de Composição de Alimentos, 4ª edição (PDF)](https://nepa.unicamp.br/wp-content/uploads/sites/27/2023/10/taco_4_edicao_ampliada_e_revisada.pdf)
- **Authors / Org:** NEPA, Universidade Estadual de Campinas
- **Type:** reference table and methodology
- **Published:** 2011
- **Accessed:** 2026-12-24
- **Relevance:** high
- **What this contributed:** The meaning of `Tr`, `NA`, `*` and empty cells, and how carbs and energy are calculated. Carbs are 100 minus water, protein, fat, ash and alcohol, with fiber included. Energy uses specific Atwater factors.

### [FoodData Central: download page](https://fdc.nal.usda.gov/download-datasets)
- **Authors / Org:** USDA Agricultural Research Service
- **Type:** vendor doc
- **Published:** ongoing
- **Accessed:** 2026-12-24
- **Relevance:** high
- **What this contributed:** The files, and the fact that SR Legacy is frozen since April 2018 while Foundation Foods gets new releases. The page says the October 2026 Foundation CSV was corrected on 2026-11-19, but the linked file is dated 2026-10-28 and has no `food.csv` or `food_nutrient.csv`.

### [FoodData Central: API guide, licensing](https://fdc.nal.usda.gov/api-guide)
- **Authors / Org:** USDA Agricultural Research Service
- **Type:** vendor doc
- **Published:** ongoing
- **Accessed:** 2026-12-24
- **Relevance:** high
- **What this contributed:** Confirmation that the data is in the public domain, plus the suggested citation.
- **Quoted:**
  > "USDA FoodData Central data are in the public domain and they are not copyrighted. They are published under CC0 1.0 Universal (CC0 1.0)"

### [FoodData Central: FAQ](https://fdc.nal.usda.gov/faq)
- **Authors / Org:** USDA Agricultural Research Service
- **Type:** vendor doc
- **Published:** ongoing
- **Accessed:** 2026-12-24
- **Relevance:** medium
- **What this contributed:** The difference between the two Atwater energy values in Foundation Foods, and that carbs are also calculated by difference.

### [TBCA](https://www.tbca.net.br/)
- **Authors / Org:** Universidade de São Paulo and Food Research Center (FoRC)
- **Type:** terms of use
- **Published:** ongoing
- **Accessed:** 2026-12-24
- **Relevance:** medium
- **What this contributed:** The reason the most complete Brazilian table stays out.
- **Quoted:**
  > "Não é permitida a comercialização. Não é permitido a alteração total ou mesmo parcial do conteúdo."

### [Open Food Facts: terms of use](https://world.openfoodfacts.org/terms-of-use)
- **Authors / Org:** Open Food Facts
- **Type:** terms of use
- **Published:** ongoing
- **Accessed:** 2026-12-24
- **Relevance:** low
- **What this contributed:** The database uses the Open Database License. It covers packaged products, which are outside the first version.

### [brolesi/taco](https://github.com/brolesi/taco)
- **Authors / Org:** GitHub user brolesi and contributors
- **Type:** open-source project (MIT), secondary source
- **Published:** ongoing
- **Accessed:** 2026-12-24
- **Relevance:** low
- **What this contributed:** A warning that TACO food numbers do not follow the categories, so the category has to come from the separator rows.

## Synthesis

### TACO first, USDA for the gaps

TACO has 597 foods in 15 categories. It covers Brazilian cuts and preparations, but it has only brown rice and "tipo 1" and "tipo 2" white rice. There is no parboiled or short-grain rice, and SR Legacy has both. Whole milk is listed in TACO, but every value is `*`, "under review". SR Legacy and Foundation both have it.

SR Legacy has 7,793 foods and Foundation 424, or 8,217 together. As compact JSON that is about 950 KB, or 205 KB with gzip, so size does not limit the choice. Relevance does: SR Legacy has 954 beef items, mostly American cuts, plus baby food, fast food and branded products. Removing 11 categories such as those, sweets and beverages still leaves 5,323 foods.

For basic foods the two sources agree, so mixing them is safe:

| Rice, kcal per 100 g | TACO | SR Legacy |
| --- | --- | --- |
| White, raw | 358 | 365 |
| White, cooked | 128 | 130 |
| Brown, cooked | 124 | 123 |

Water absorbed in cooking matters more than the source. Inside SR Legacy, plain cooked brown rice goes from 112 kcal (medium grain) to 123 kcal (long grain).

### What TACO's special values mean

The legend of the table defines them: `Tr` is a trace, `NA` is "não aplicável", `*` is an analysis under review, and an empty cell is an analysis that was not requested.

`NA` is the most common one. It is the fiber value of 221 foods, all of them meat, fish, eggs, dairy, fats, sugars, drinks, condiments or dishes made from those. It is also the protein and carb value of the 8 pure oils, and every macro of the 2 salts. In all of them the real value is zero or close to it, so `NA` can be published as zero. `*` and empty cells are unknown.

By default pandas reads the text `NA` as NaN, the same as an empty cell. Tested with this file: `keep_default_na=False` keeps the difference.

### Energy in Foundation Foods

SR Legacy always has nutrient `1008`. Of the 424 Foundation foods, 95 have `1008`, 200 have both `2048` (specific factors) and `2047` (general factors), 79 have only `2047`, and 50 have no energy and no carbs. Where both exist, they differ by a median of 6%, and by up to 29% in spinach and mushrooms. TACO uses specific factors, so `2048` is the closer match.

### Identifiers

Between the April 2025 and October 2026 Foundation releases, two breads received a new `fdc_id` and kept their NDB number. NDB numbers are unique within each file. 212 of them exist in both Foundation and SR Legacy, for the same food, and 15 of those Foundation rows are missing energy or a macro. Another 90 have no fiber while SR Legacy does, oats among them (10.6 g).

### A wrong name in the TACO spreadsheet

Food 540 is called only "L" in the main sheet. The PDF and the fatty acid sheet of the same file call it "Feijoada".

### Negative carbs

Carbs by difference go slightly below zero in meat and fish: 4 foods in TACO (down to -0.05 g) and 10 in Foundation (down to -0.7 g). These are measurement noise, so zero is the right value.

### Raw and cooked pairs

137 TACO foods have a cooking word in the name and no "cru". 109 of them have a raw food with exactly the same name otherwise. 26 of those 109 are fried or sautéed, so they absorb oil that the raw value does not include.

## Downstream uses

- [ADR-0001](../decisions/0001-combine-taco-with-a-hand-picked-usda-list.md): which sources, and how much of the USDA.
- [ADR-0002](../decisions/0002-build-food-ids-from-taco-and-ndb-numbers.md): NDB number instead of `fdc_id`.
- [ADR-0003](../decisions/0003-publish-not-applicable-as-zero-and-missing-as-null.md): `NA` as zero.
- [ADR-0005](../decisions/0005-commit-the-dataset-to-the-frontend-repository.md): size of the file.
- [ADR-0006](../decisions/0006-link-cooked-foods-to-their-raw-food.md): raw and cooked pairs.
- [Dataset reference](../dataset.md): null rules, nutrient ids and checks.
