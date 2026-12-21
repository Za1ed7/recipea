"""Run the RecipeA Telegram bot."""

from .config import Settings
from .telegram_bot import run_bot


def main() -> None:
    settings = Settings.from_env()
    run_bot(settings)


if __name__ == "__main__":
    main()
