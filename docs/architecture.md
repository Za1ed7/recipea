# Architecture

RecipeA is a Telegram interface around a local, multilingual semantic recipe search engine.

## Request flow

1. A user sends a natural-language request to the Telegram bot.
2. `python-telegram-bot` routes the message to the text handler.
3. The dataset loader has already normalized the CSV rows into `Recipe` records.
4. The multilingual SentenceTransformer encodes the request into an embedding.
5. A lightweight lexical candidate filter is applied where it has enough matches; otherwise the search falls back to the full recipe collection so synonyms and inflected forms are not discarded prematurely.
6. Cosine similarity ranks the candidate recipe vectors and the best matches are returned.
7. The bot formats the selected recipe and exposes inline buttons for navigating recipes and long message pages.

## Components

- `data.py`: tolerant CSV column mapping and safe ingredient parsing.
- `embeddings.py`: model/dataset fingerprinted NumPy cache. It uses `.npy` with `allow_pickle=False`, not the original report's pickle cache.
- `search.py`: weighted recipe text, lexical candidate selection, vector similarity ranking.
- `formatting.py`: Telegram-length-aware text pagination.
- `telegram_bot.py`: Telegram handlers, per-user result state, inline navigation.
- `config.py`: environment-based settings.

## Index lifecycle

The first run downloads the pretrained multilingual model if it is not already cached and creates recipe embeddings. Later runs reuse the local embedding cache only when both the model identifier and SHA-256 digest of the CSV match. Changing the dataset invalidates the cache automatically.
