# Security and privacy notes

- Keep `TELEGRAM_BOT_TOKEN` in `.env`; never commit it.
- The bot does not need Telegram user names or IDs in application logs. Logs record operational events only.
- User search results are held in Telegram's in-memory per-user context for navigation; no long-term user profile database is included.
- CSV files and generated vectors remain local and are excluded from Git by default.
- Treat recipe CSV files as data, not executable code. Ingredient parsing uses `ast.literal_eval` only for literal list strings and never uses `eval`.
- The bot is a recipe discovery demonstrator. It does not verify allergens, nutritional suitability, food safety, cooking temperatures or medical dietary requirements. Users must independently verify those matters.
- This project has not undergone a professional security audit.
