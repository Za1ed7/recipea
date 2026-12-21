# Dataset notes

## Included demonstration data

`data/sample_recipes.csv` is a small, original demonstration dataset authored for this repository. It allows the loading, search and Telegram flow to be exercised without redistributing the much larger dataset mentioned in the source report.

## Full dataset described in the source report

The report identifies an external CSV dataset called `List_of_Recipes.csv`. It states:

- 64,263 rows and approximately 121.86 MB before cleaning;
- 56,801 rows and approximately 107.42 MB after cleaning and deduplication;
- an average of 8.2 ingredients per recipe;
- an average instruction length of 642 characters and a maximum of 7,494 characters.

These are figures reported in the supplied report; the CSV itself was not included with the upload, so they have not been independently recalculated in this repository. The original source listing references columns such as `name`, `nor_ingridients`, `pure_ingridients` and `instructions`. The loader accepts these legacy spellings as well as common corrected alternatives.

To use a full dataset, place a legally obtained CSV at `data/List_of_Recipes.csv` and set `RECIPE_DATASET_PATH=data/List_of_Recipes.csv` in `.env`. The dataset is ignored by Git and must not be committed unless its license explicitly permits redistribution.
