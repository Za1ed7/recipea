# Testing

Run unit tests from the project root:

```powershell
python -m pip install -e ".[dev]"
python -m pytest
```

The tests use a deterministic fake embedding model. They cover ingredient parsing, the weighted text representation, semantic ranking, keyword-filter fallback, empty queries and text pagination. They do not download the pretrained model or contact Telegram.

A live integration test requires a Telegram bot token, the pretrained model, and a valid dataset. The included sample CSV can be used for a smoke test.
