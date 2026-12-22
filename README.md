# RecipeA

[![Tests](https://github.com/Za1ed7/recipea/actions/workflows/tests.yml/badge.svg)](https://github.com/Za1ed7/recipea/actions/workflows/tests.yml)
![CI Python](https://img.shields.io/badge/CI%20Python-3.12-blue?logo=python&logoColor=white)
[![License](https://img.shields.io/github/license/Za1ed7/recipea?label=license)](https://github.com/Za1ed7/recipea/blob/main/LICENSE)

**Author:** `Za1ed7`
**Project type:** Telegram recipe discovery bot
**Language:** Python
**NLP method:** Multilingual sentence embeddings and cosine similarity

RecipeA is a Telegram bot that searches a recipe collection using natural-language queries. A user can ask for a dish by name, describe ingredients available at home, or enter a short cooking request. The bot returns up to five ranked matches and provides inline navigation between recipes and long instruction pages.

## Features

- Semantic search using `sentence-transformers/paraphrase-multilingual-MiniLM-L12-v2`.
- Ingredient-aware text weighting: recipe title ×2, ingredients ×3, instructions ×2.
- Lightweight keyword prefilter followed by cosine-similarity ranking, with a full-dataset fallback.
- Telegram `/start` and `/help` commands.
- Inline navigation through result recipes and long recipe instructions.
- CSV column compatibility for the legacy spellings found in the report (`nor_ingridients`, `pure_ingridients`).
- Dataset/model-aware embedding cache stored as NumPy arrays without pickle loading.
- Small demonstration dataset included.

## Visual evidence

The following images are retained from the project report and linked to the feature or workflow they illustrate. The dataset charts reproduce the report's analysis and were not recalculated from the small demonstration dataset in this repository.

### Dataset analysis

The first chart summarizes the distribution of ingredient counts per recipe; the second shows the distribution of instruction lengths.

![Ingredient-count distribution from the source report](docs/evidence/01-ingredient-count-distribution.png)

![Instruction-length distribution from the source report](docs/evidence/02-instruction-length-distribution.png)

### Semantic-search workflow

This diagram illustrates the query-to-embedding and cosine-similarity ranking flow used to find relevant recipes.

![Recipe semantic-search workflow](docs/evidence/03-search-workflow.jpg)

### Telegram bot interface and recipe results

The welcome capture shows the bot entry point. The remaining captures show example cherry-pie results and the long-instructions view.

![RecipeA Telegram welcome interaction](docs/evidence/04-telegram-welcome.png)

![Summer cherry-pie result](docs/evidence/05-summer-cherry-pie.png)

![Cottage-cheese cherry-pie result](docs/evidence/06-cottage-cheese-cherry-pie.png)

![Recipe instructions view](docs/evidence/07-recipe-instructions.png)

![Viennese cherry-pie result](docs/evidence/08-viennese-cherry-pie.png)

![Sponge cherry-pie result](docs/evidence/09-sponge-cherry-pie.png)

## Project structure

```text
recipea/
├── data/
│   └── sample_recipes.csv
├── docs/
│   ├── evidence/
│   ├── architecture.md
│   ├── dataset.md
│   ├── model-and-search.md
│   ├── source-review.md
│   └── testing.md
├── src/recipea/
│   ├── config.py
│   ├── data.py
│   ├── embeddings.py
│   ├── formatting.py
│   ├── search.py
│   ├── telegram_bot.py
│   └── __main__.py
├── tests/
├── .env.example
├── pyproject.toml
└── requirements.txt
```

## Requirements

- Python 3.10 or newer (Python 3.12 is the version described in the source report).
- A Telegram bot token created through BotFather.
- Internet access on the first run to download the pretrained sentence-embedding model, unless the model is already cached locally.
- Enough memory to load the chosen recipe dataset and its embedding matrix. A large dataset may require additional RAM.

## Installation on Windows PowerShell

```powershell
py -3.12 -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install --upgrade pip
python -m pip install -e ".[dev]"
Copy-Item .env.example .env
```

Open `.env` and set `TELEGRAM_BOT_TOKEN`. The included sample dataset is selected by default.

## Build the embedding index

Optional: precompute embeddings before starting the Telegram bot. This downloads the model on first use and creates the local cache.

```powershell
python -m recipea.build_index
```

## Run the bot

```powershell
python -m recipea
```

On the first run, the selected SentenceTransformer checkpoint is downloaded and embeddings for the configured CSV are generated in `cache/`. Subsequent runs reuse this cache when the dataset and model fingerprint still match.

## Use the full recipe collection

The source report describes a larger CSV file named `List_of_Recipes.csv`, but that data file was not part of the uploaded materials and is not included here. Obtain a copy whose license permits your intended use, place it in `data/`, then set:

```dotenv
RECIPE_DATASET_PATH=data/List_of_Recipes.csv
```

The original report lists 64,263 rows before cleaning and 56,801 after cleaning. These figures are documented as report-reported values, not independently verified here. See [Dataset notes](docs/dataset.md).

## Tests

```powershell
python -m pytest
```

Tests use a fake model and do not require a Telegram token, model download or external dataset.

## Scope and limitations

This repository provides semantic recipe retrieval and Telegram navigation. The source report mentions broader ideas such as dietary personalization, user preference learning, adaptive portions, A/B testing and integration with smart kitchen devices. Those are not implemented as verified features in this codebase.

The embedding checkpoint is used as a pretrained model. The uploaded report did not include a reproducible fine-tuning script or trained weights, so this repository does not claim custom model training. Recipe relevance scores are ranking values, not calibrated confidence estimates.

Recipe content may be incomplete or inconsistent depending on the dataset. Always check ingredient information, allergies, food hygiene and cooking temperatures independently.

## Documentation

- [Architecture](docs/architecture.md)
- [Dataset notes](docs/dataset.md)
- [Model and search method](docs/model-and-search.md)
- [Source review](docs/source-review.md)
- [Testing](docs/testing.md)
- [Security and privacy](SECURITY.md)
