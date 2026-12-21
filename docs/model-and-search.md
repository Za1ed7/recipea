# Model and search method

## Embedding model

The implementation uses the pretrained checkpoint:

`sentence-transformers/paraphrase-multilingual-MiniLM-L12-v2`

This is a sentence-embedding model used to represent queries and recipe text in the same vector space. The source report describes generating embeddings and comparing them with cosine similarity. It does not provide model weights, a reproducible fine-tuning script, training configuration files, or a trained checkpoint. This repository therefore does not claim that the embedding model was fine-tuned as part of this project.

## Text weighting

To reflect the report's method, the searchable text repeats:

- recipe name twice;
- ingredients three times;
- instructions twice.

This is a transparent heuristic that gives ingredient terms more influence. It is not a learned attention mechanism.

## Ranking

The selected model encodes the user query. Vectors are L2-normalized and ranked by their dot product, which is cosine similarity for normalized vectors. A lexical prefilter is used when it returns enough candidates; otherwise the engine falls back to all recipes to reduce false negatives caused by synonyms and morphology.

The similarity score is a ranking signal, not a probability that the result is correct.
