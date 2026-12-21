"""Telegram interface for RecipeA, built with python-telegram-bot 20.x API."""

from __future__ import annotations

import asyncio
import logging
from typing import Any

from telegram import InlineKeyboardButton, InlineKeyboardMarkup, Update
from telegram.constants import ChatAction
from telegram.ext import (
    Application,
    CallbackQueryHandler,
    CommandHandler,
    ContextTypes,
    MessageHandler,
    filters,
)

from .config import Settings
from .formatting import _steps, paginate_text
from .search import RecipeSearch

logger = logging.getLogger(__name__)


WELCOME = (
    "Привет! Я RecipeA — помощник по поиску рецептов.\n\n"
    "Напиши название блюда, продукты, которые есть дома, или опиши, "
    "что хотелось бы приготовить.\n\n"
    "Например: «пирог с вишней» или «что приготовить из картофеля и яиц».\n"
    "Я найду подходящие варианты из подключённой базы рецептов."
)

HELP = (
    "Как пользоваться RecipeA:\n"
    "• Напиши название блюда или список ингредиентов.\n"
    "• Получи до пяти подходящих рецептов.\n"
    "• Переключай рецепты кнопками под сообщением.\n"
    "\nРезультаты зависят от состава подключённого набора данных."
)


def _keyboard(index: int, page: int, page_count: int, total: int) -> InlineKeyboardMarkup:
    row: list[InlineKeyboardButton] = []
    if index > 0:
        row.append(InlineKeyboardButton("⬅ Предыдущий рецепт", callback_data=f"recipe:{index - 1}:0"))
    if index < total - 1:
        row.append(InlineKeyboardButton("Следующий рецепт ➡", callback_data=f"recipe:{index + 1}:0"))
    rows = [row] if row else []
    if page_count > 1:
        page_row: list[InlineKeyboardButton] = []
        if page > 0:
            page_row.append(InlineKeyboardButton("⬆ Предыдущая часть", callback_data=f"recipe:{index}:{page - 1}"))
        if page < page_count - 1:
            page_row.append(InlineKeyboardButton("Следующая часть ⬇", callback_data=f"recipe:{index}:{page + 1}"))
        if page_row:
            rows.append(page_row)
    return InlineKeyboardMarkup(rows)


def _render_page(result: Any, index: int, total: int, page: int) -> tuple[str, int]:
    # A 3,600-character limit leaves headroom under Telegram's 4,096-character limit.
    recipe = result.recipe
    content = [f"🍽 {recipe.name}", f"Результат {index + 1} из {total}", ""]
    if recipe.cook_time:
        content.append(f"Время приготовления: {recipe.cook_time}")
    if recipe.servings:
        content.append(f"Порции: {recipe.servings}")
    if recipe.difficulty:
        content.append(f"Сложность: {recipe.difficulty}")
    if recipe.cook_time or recipe.servings or recipe.difficulty:
        content.append("")
    content.append("Ингредиенты:")
    content.extend(f"• {value}" for value in (recipe.ingredients or ("Не указаны в наборе данных",)))
    content.extend(["", "Приготовление:"])
    instructions = recipe.instructions or "Инструкция в наборе данных отсутствует."
    content.extend(f"{idx}. {step}" for idx, step in enumerate(_steps(instructions), start=1))
    pages = paginate_text("\n".join(content), limit=3600)
    safe_page = min(max(page, 0), len(pages) - 1)
    header = f"\n\nЧасть {safe_page + 1}/{len(pages)}" if len(pages) > 1 else ""
    return pages[safe_page] + header, len(pages)



async def start(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    if update.message:
        await update.message.reply_text(WELCOME)


async def help_command(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    if update.message:
        await update.message.reply_text(HELP)


async def handle_text(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    if not update.message or not update.message.text:
        return
    query = update.message.text.strip()
    if not query:
        await update.message.reply_text("Напиши название блюда или ингредиенты для поиска.")
        return
    engine: RecipeSearch = context.application.bot_data["recipe_search"]
    top_n: int = context.application.bot_data["top_results"]
    if update.effective_chat:
        await context.bot.send_chat_action(chat_id=update.effective_chat.id, action=ChatAction.TYPING)
    try:
        results = await asyncio.to_thread(engine.find_recipes, query, top_n)
    except Exception:
        logger.exception("Recipe search failed")
        await update.message.reply_text("Не удалось выполнить поиск. Проверь набор рецептов и модель.")
        return
    if not results:
        await update.message.reply_text("Подходящие рецепты не найдены. Попробуй изменить запрос.")
        return
    context.user_data["last_results"] = results
    await _send_result(update, context, 0, 0, edit=False)


async def _send_result(
    update: Update,
    context: ContextTypes.DEFAULT_TYPE,
    index: int,
    page: int,
    *,
    edit: bool,
) -> None:
    results = context.user_data.get("last_results", [])
    if not results or index < 0 or index >= len(results):
        if update.effective_message:
            await update.effective_message.reply_text("Результаты поиска устарели. Отправь запрос ещё раз.")
        return
    text, page_count = _render_page(results[index], index, len(results), page)
    markup = _keyboard(index, page, page_count, len(results))
    if edit and update.callback_query:
        await update.callback_query.edit_message_text(text=text, reply_markup=markup)
    elif update.effective_message:
        await update.effective_message.reply_text(text=text, reply_markup=markup)


async def button_handler(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    query = update.callback_query
    if not query:
        return
    await query.answer()
    try:
        _, index_text, page_text = (query.data or "").split(":", maxsplit=2)
        index, page = int(index_text), int(page_text)
    except (ValueError, TypeError):
        await query.edit_message_text("Кнопка устарела. Отправь запрос ещё раз.")
        return
    await _send_result(update, context, index, page, edit=True)


def build_application(settings: Settings, engine: RecipeSearch) -> Application:
    application = Application.builder().token(settings.telegram_bot_token).build()
    application.bot_data["recipe_search"] = engine
    application.bot_data["top_results"] = settings.top_results
    application.add_handler(CommandHandler("start", start))
    application.add_handler(CommandHandler("help", help_command))
    application.add_handler(CallbackQueryHandler(button_handler, pattern=r"^recipe:\d+:\d+$"))
    application.add_handler(MessageHandler(filters.TEXT & ~filters.COMMAND, handle_text))
    return application


def run_bot(settings: Settings) -> None:
    logging.basicConfig(
        level=getattr(logging, settings.log_level, logging.INFO),
        format="%(asctime)s %(levelname)s %(name)s: %(message)s",
    )
    logger.info("Loading recipe dataset and multilingual embedding model")
    engine = RecipeSearch.from_csv(
        str(settings.dataset_path), model_name=settings.model_name, cache_dir=str(settings.cache_dir)
    )
    logger.info("Loaded %d recipes", len(engine.recipes))
    application = build_application(settings, engine)
    application.run_polling(allowed_updates=Update.ALL_TYPES)
