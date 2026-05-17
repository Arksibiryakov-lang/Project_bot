import asyncio
import logging
import random
import sys

from aiogram import Bot, Dispatcher, F, Router
from aiogram.client.default import DefaultBotProperties
from aiogram.enums import ParseMode
from aiogram.filters import Command, CommandStart
from aiogram.types import (
    BotCommand,
    CallbackQuery,
    InlineKeyboardButton,
    InlineKeyboardMarkup,
    Message,
)

# =========================
# НАСТРОЙКИ
# =========================

BOT_TOKEN = '8982648778:AAHulg74B3-MXmIlXbqHjPLma9tZllPrsIQ'

logging.basicConfig(
    level=logging.INFO,
    stream=sys.stdout,
    format="%(asctime)s - %(name)s - %(levelname)s - %(message)s",
)

logger = logging.getLogger(__name__)

# =========================
# ХРАНИЛИЩЕ ДАННЫХ
# =========================

router = Router()

games_data: dict[int, dict] = {}
cities: set[str] = set()


# =========================
# ВСПОМОГАТЕЛЬНЫЕ ФУНКЦИИ
# =========================

def load_initial_cities() -> None:
    initial = [
        "москва",
        "санкт-петербург",
        "новосибирск",
        "екатеринбург",
        "казань",
        "нижний новгород",
        "челябинск",
        "самара",
        "омск",
        "ростов-на-дону",
        "уфа",
        "красноярск",
        "пермь",
        "воронеж",
        "волгоград",
        "сочи",
        "тверь",
        "ярославль",
        "рязань",
        "тула",
        "калуга",
        "смоленск",
        "псков",
        "владимир",
        "иркутск",
        "кострома",
        "архангельск",
        "курск",
        "краснодар",
        "астрахань",
        "нальчик",
        "киров",
        "владивосток",
        "томск",
        "орёл",
        "орел",
        "липецк",
        "кемерово",
        "барнаул",
        "саратов",
        "тамбов",
    ]

    cities.update(initial)


def get_last_letter(word: str) -> str:
    word = word.lower().strip()

    if not word:
        return ""

    last = word[-1]

    if last in "ьъый":
        return word[-2] if len(word) > 1 else last

    return last


def init_gold_game() -> dict:
    total_blocks = random.randint(10, 20)

    return {
        "total_blocks": total_blocks,
        "remaining": total_blocks,
    }


def get_chat_id_from_callback(callback: CallbackQuery) -> int:
    if callback.message:
        return callback.message.chat.id

    return callback.from_user.id


# =========================
# КЛАВИАТУРЫ
# =========================

def main_menu_keyboard() -> InlineKeyboardMarkup:
    return InlineKeyboardMarkup(
        inline_keyboard=[
            [
                InlineKeyboardButton(
                    text="🏙 Города",
                    callback_data="game_cities",
                ),
                InlineKeyboardButton(
                    text="🔢 Угадай число",
                    callback_data="game_guess",
                ),
            ],
            [
                InlineKeyboardButton(
                    text="✊ Камень-ножницы-бумага",
                    callback_data="game_rps",
                ),
            ],
            [
                InlineKeyboardButton(
                    text="🟨 Забери золото",
                    callback_data="game_gold",
                ),
            ],
        ]
    )


def rps_keyboard() -> InlineKeyboardMarkup:
    return InlineKeyboardMarkup(
        inline_keyboard=[
            [
                InlineKeyboardButton(
                    text="Камень",
                    callback_data="rps_rock",
                ),
                InlineKeyboardButton(
                    text="Ножницы",
                    callback_data="rps_scissors",
                ),
                InlineKeyboardButton(
                    text="Бумага",
                    callback_data="rps_paper",
                ),
            ],
            [
                InlineKeyboardButton(
                    text="Выйти",
                    callback_data="cancel",
                ),
            ],
        ]
    )


def gold_keyboard() -> InlineKeyboardMarkup:
    return InlineKeyboardMarkup(
        inline_keyboard=[
            [
                InlineKeyboardButton(
                    text="Взять 1 блок",
                    callback_data="gold_1",
                ),
                InlineKeyboardButton(
                    text="Взять 2 блока",
                    callback_data="gold_2",
                ),
            ],
            [
                InlineKeyboardButton(
                    text="Выйти",
                    callback_data="cancel",
                ),
            ],
        ]
    )


def gold_again_keyboard() -> InlineKeyboardMarkup:
    return InlineKeyboardMarkup(
        inline_keyboard=[
            [
                InlineKeyboardButton(
                    text="Сыграть ещё раз",
                    callback_data="gold_again",
                ),
            ],
            [
                InlineKeyboardButton(
                    text="В главное меню",
                    callback_data="main_menu",
                ),
            ],
        ]
    )


# =========================
# ОБЩИЕ КОМАНДЫ
# =========================

@router.message(CommandStart())
async def command_start(message: Message) -> None:
    chat_id = message.chat.id
    games_data.pop(chat_id, None)

    text = (
        "🎮 <b>Добро пожаловать в игрового бота!</b>\n\n"
        "Выбери игру кнопкой ниже:\n\n"
        "🏙 <b>Города</b> — называй города на последнюю букву.\n"
        "🔢 <b>Угадай число</b> — я загадаю число от 1 до 100.\n"
        "✊ <b>Камень-ножницы-бумага</b> — классическая игра.\n"
        "🟨 <b>Забери золото</b> — тактическая игра с блоками.\n\n"
        "Во время игры можно написать /cancel, чтобы выйти."
    )

    await message.answer(
        text,
        reply_markup=main_menu_keyboard(),
    )


@router.message(Command("cancel"))
async def command_cancel(message: Message) -> None:
    chat_id = message.chat.id
    games_data.pop(chat_id, None)

    await message.answer(
        "Игра прервана.\n\n"
        "Напиши /start, чтобы открыть меню."
    )


@router.callback_query(F.data == "cancel")
async def callback_cancel(callback: CallbackQuery) -> None:
    await callback.answer()

    chat_id = get_chat_id_from_callback(callback)
    games_data.pop(chat_id, None)

    if callback.message:
        await callback.message.edit_text(
            "Игра прервана.\n\n"
            "Напиши /start, чтобы открыть меню."
        )


@router.callback_query(F.data == "main_menu")
async def callback_main_menu(callback: CallbackQuery) -> None:
    await callback.answer()

    chat_id = get_chat_id_from_callback(callback)
    games_data.pop(chat_id, None)

    if callback.message:
        await callback.message.edit_text(
            "🎮 <b>Главное меню</b>\n\n"
            "Выбери игру:",
            reply_markup=main_menu_keyboard(),
        )


# =========================
# ЗАПУСК ИГР
# =========================

@router.callback_query(F.data.startswith("game_"))
async def callback_select_game(callback: CallbackQuery) -> None:
    await callback.answer()

    if not callback.data:
        return

    game_name = callback.data.replace("game_", "", 1)
    chat_id = get_chat_id_from_callback(callback)

    logger.info("Пользователь %s выбрал игру: %s", chat_id, game_name)

    if game_name == "cities":
        games_data[chat_id] = {
            "game": "cities",
            "last_letter": None,
            "used_cities": set(),
        }

        if callback.message:
            await callback.message.edit_text(
                "🏙 <b>Игра «Города»</b>\n\n"
                "Правила:\n"
                "ты называешь город, а следующий город должен начинаться "
                "на последнюю букву предыдущего.\n\n"
                "Города повторять нельзя.\n\n"
                "Назови первый город сообщением.\n"
                "Для выхода напиши /cancel."
            )
        return

    if game_name == "guess":
        number = random.randint(1, 100)

        games_data[chat_id] = {
            "game": "guess",
            "number": number,
            "attempts": 0,
        }

        if callback.message:
            await callback.message.edit_text(
                "🔢 <b>Игра «Угадай число»</b>\n\n"
                "Я загадал число от 1 до 100.\n"
                "Попробуй его угадать.\n\n"
                "Введи число сообщением.\n"
                "Для выхода напиши /cancel."
            )
        return

    if game_name == "rps":
        games_data[chat_id] = {
            "game": "rps",
        }

        if callback.message:
            await callback.message.edit_text(
                "✊ <b>Игра «Камень-ножницы-бумага»</b>\n\n"
                "Выбери свой ход:",
                reply_markup=rps_keyboard(),
            )
        return

    if game_name == "gold":
        game = init_gold_game()

        games_data[chat_id] = {
            "game": "gold",
            "data": game,
        }

        if callback.message:
            await callback.message.edit_text(
                "🟨 <b>Игра «Забери золото»</b>\n\n"
                f"Всего блоков: <b>{game['total_blocks']}</b>\n"
                f"Золото лежит в последнем блоке: <b>{game['total_blocks']}</b>.\n\n"
                "За один ход можно взять 1 или 2 блока.\n"
                "Кто заберёт последний блок с золотом — победит.\n\n"
                f"Осталось блоков: <b>{game['remaining']}</b>\n\n"
                "Твой ход!",
                reply_markup=gold_keyboard(),
            )
        return

    if callback.message:
        await callback.message.edit_text(
            "Неизвестная игра.\n\n"
            "Напиши /start, чтобы открыть меню."
        )


# =========================
# ИГРА: ГОРОДА
# =========================

async def handle_cities(message: Message) -> None:
    chat_id = message.chat.id

    if chat_id not in games_data:
        await message.answer(
            "Сейчас нет активной игры.\n"
            "Напиши /start, чтобы выбрать игру."
        )
        return

    game = games_data[chat_id]

    city = message.text.strip().lower() if message.text else ""

    if not city:
        await message.answer("Введи название города.")
        return

    if len(city) < 2:
        await message.answer("Название города слишком короткое.")
        return

    used = game["used_cities"]
    last_letter = game["last_letter"]

    if city in used:
        await message.answer(
            "Этот город уже был.\n"
            "Попробуй другой."
        )
        return

    if last_letter is not None:
        first_letter = city[0]

        if first_letter != last_letter:
            await message.answer(
                f"Город должен начинаться на букву "
                f"«<b>{last_letter.upper()}</b>».\n\n"
                "Попробуй ещё раз."
            )
            return

    cities.add(city)
    used.add(city)

    user_last = get_last_letter(city)

    possible_cities = [
        c for c in cities
        if c not in used and c[0] == user_last
    ]

    if not possible_cities:
        await message.answer(
            f"Принято: <b>{city.title()}</b>.\n\n"
            "Я не смог подобрать город на эту букву.\n"
            "Ты победил! 🎉\n\n"
            "Напиши /start, чтобы сыграть ещё раз."
        )

        games_data.pop(chat_id, None)
        return

    bot_city = random.choice(possible_cities)
    used.add(bot_city)

    bot_last = get_last_letter(bot_city)
    game["last_letter"] = bot_last

    await message.answer(
        f"Принято: <b>{city.title()}</b>.\n\n"
        f"Мой город: <b>{bot_city.title()}</b>.\n\n"
        f"Теперь тебе нужен город на букву "
        f"«<b>{bot_last.upper()}</b>».\n\n"
        "Для выхода напиши /cancel."
    )


# =========================
# ИГРА: УГАДАЙ ЧИСЛО
# =========================

async def handle_guess(message: Message) -> None:
    chat_id = message.chat.id

    if chat_id not in games_data:
        await message.answer(
            "Сейчас нет активной игры.\n"
            "Напиши /start, чтобы выбрать игру."
        )
        return

    game = games_data[chat_id]

    text = message.text.strip() if message.text else ""

    try:
        guess = int(text)
    except ValueError:
        await message.answer(
            "Нужно ввести целое число от 1 до 100."
        )
        return

    if guess < 1 or guess > 100:
        await message.answer(
            "Число должно быть от 1 до 100."
        )
        return

    game["attempts"] += 1
    number = game["number"]

    if guess < number:
        await message.answer(
            "Моё число больше.\n"
            "Попробуй ещё раз."
        )
        return

    if guess > number:
        await message.answer(
            "Моё число меньше.\n"
            "Попробуй ещё раз."
        )
        return

    await message.answer(
        "Верно! 🎉\n\n"
        f"Я загадал число <b>{number}</b>.\n"
        f"Количество попыток: <b>{game['attempts']}</b>.\n\n"
        "Напиши /start, чтобы сыграть ещё раз."
    )

    games_data.pop(chat_id, None)


# =========================
# ИГРА: КАМЕНЬ-НОЖНИЦЫ-БУМАГА
# =========================

@router.callback_query(F.data.startswith("rps_"))
async def callback_rps(callback: CallbackQuery) -> None:
    await callback.answer()

    if not callback.data:
        return

    chat_id = get_chat_id_from_callback(callback)

    if chat_id not in games_data or games_data[chat_id].get("game") != "rps":
        if callback.message:
            await callback.message.edit_text(
                "Игра не активна.\n\n"
                "Напиши /start, чтобы начать заново."
            )
        return

    player = callback.data.replace("rps_", "", 1)
    bot = random.choice(["rock", "paper", "scissors"])

    names = {
        "rock": "Камень",
        "paper": "Бумага",
        "scissors": "Ножницы",
    }

    if player == bot:
        result = "Ничья!"
    elif (
            (player == "rock" and bot == "scissors")
            or (player == "paper" and bot == "rock")
            or (player == "scissors" and bot == "paper")
    ):
        result = "Ты победил! 🎉"
    else:
        result = "Бот победил."

    if callback.message:
        await callback.message.edit_text(
            "✊ <b>Игра «Камень-ножницы-бумага»</b>\n\n"
            f"Твой выбор: <b>{names[player]}</b>\n"
            f"Выбор бота: <b>{names[bot]}</b>\n\n"
            f"{result}\n\n"
            "Напиши /start, чтобы сыграть ещё раз."
        )

    games_data.pop(chat_id, None)


# =========================
# ИГРА: ЗАБЕРИ ЗОЛОТО
# =========================

@router.callback_query(F.data == "gold_again")
async def callback_gold_again(callback: CallbackQuery) -> None:
    await callback.answer()

    chat_id = get_chat_id_from_callback(callback)
    game = init_gold_game()

    games_data[chat_id] = {
        "game": "gold",
        "data": game,
    }

    if callback.message:
        await callback.message.edit_text(
            "🟨 <b>Игра «Забери золото»</b>\n\n"
            f"Всего блоков: <b>{game['total_blocks']}</b>\n"
            f"Золото лежит в последнем блоке: <b>{game['total_blocks']}</b>.\n\n"
            "За один ход можно взять 1 или 2 блока.\n"
            "Кто заберёт последний блок с золотом — победит.\n\n"
            f"Осталось блоков: <b>{game['remaining']}</b>\n\n"
            "Твой ход!",
            reply_markup=gold_keyboard(),
        )


@router.callback_query(F.data.startswith("gold_"))
async def callback_gold(callback: CallbackQuery) -> None:
    await callback.answer()

    if not callback.data:
        return

    chat_id = get_chat_id_from_callback(callback)

    if chat_id not in games_data or games_data[chat_id].get("game") != "gold":
        if callback.message:
            await callback.message.edit_text(
                "Игра уже не активна.\n\n"
                "Напиши /start, чтобы начать заново."
            )
        return

    game = games_data[chat_id]["data"]

    raw_take = callback.data.replace("gold_", "", 1)

    try:
        take = int(raw_take)
    except ValueError:
        if callback.message:
            await callback.message.edit_text(
                "Некорректный ход.\n\n"
                "Напиши /start, чтобы начать заново."
            )
        return

    if take not in [1, 2]:
        if callback.message:
            await callback.message.edit_text(
                "Можно взять только 1 или 2 блока."
            )
        return

    if take > game["remaining"]:
        if callback.message:
            await callback.message.edit_text(
                f"Осталось только {game['remaining']} блоков.\n"
                f"Нельзя взять {take}."
            )
        return

    # Ход игрока
    game["remaining"] -= take

    if game["remaining"] == 0:
        if callback.message:
            await callback.message.edit_text(
                "Ты забрал последний блок с золотом! 🟨\n\n"
                "Ты победил! 🎉\n\n"
                f"Всего блоков было: <b>{game['total_blocks']}</b>",
                reply_markup=gold_again_keyboard(),
            )

        games_data.pop(chat_id, None)
        return

    # Ход бота
    if game["remaining"] % 3 == 0:
        bot_take = 2
    else:
        bot_take = 1

    if bot_take > game["remaining"]:
        bot_take = game["remaining"]

    game["remaining"] -= bot_take

    if game["remaining"] == 0:
        if callback.message:
            await callback.message.edit_text(
                f"Ты взял блоков: <b>{take}</b>.\n"
                f"Бот взял блоков: <b>{bot_take}</b>.\n\n"
                "Бот забрал последний блок с золотом. 🟨\n"
                "Бот победил.\n\n"
                f"Всего блоков было: <b>{game['total_blocks']}</b>",
                reply_markup=gold_again_keyboard(),
            )

        games_data.pop(chat_id, None)
        return

    if callback.message:
        await callback.message.edit_text(
            "🟨 <b>Игра «Забери золото»</b>\n\n"
            f"Всего блоков: <b>{game['total_blocks']}</b>\n"
            f"Золото в последнем блоке: <b>{game['total_blocks']}</b>\n\n"
            f"Твой ход: <b>{take}</b> блок(а).\n"
            f"Ход бота: <b>{bot_take}</b> блок(а).\n\n"
            f"Осталось блоков: <b>{game['remaining']}</b>.\n\n"
            "Твой ход!",
            reply_markup=gold_keyboard(),
        )


# =========================
# ОБРАБОТКА ТЕКСТОВЫХ СООБЩЕНИЙ
# =========================

@router.message(F.text)
async def text_message_handler(message: Message) -> None:
    chat_id = message.chat.id

    if chat_id not in games_data:
        await message.answer(
            "Сейчас нет активной игры.\n\n"
            "Напиши /start, чтобы выбрать игру."
        )
        return

    game_type = games_data[chat_id].get("game")

    if game_type == "cities":
        await handle_cities(message)
        return

    if game_type == "guess":
        await handle_guess(message)
        return

    await message.answer(
        "Сейчас активна игра с кнопками.\n\n"
        "Используй кнопки или напиши /cancel, чтобы выйти."
    )


# =========================
# ОБРАБОТКА ПРОЧИХ СООБЩЕНИЙ
# =========================

@router.message()
async def unknown_message_handler(message: Message) -> None:
    await message.answer(
        "Я понимаю только текстовые сообщения и кнопки.\n\n"
        "Напиши /start, чтобы открыть меню."
    )


# =========================
# ЗАПУСК БОТА
# =========================

async def set_commands(bot: Bot) -> None:
    commands = [
        BotCommand(command="start", description="Открыть меню игр"),
        BotCommand(command="cancel", description="Прервать текущую игру"),
    ]

    await bot.set_my_commands(commands)


async def main() -> None:
    load_initial_cities()

    bot = Bot(
        token=BOT_TOKEN,
        default=DefaultBotProperties(
            parse_mode=ParseMode.HTML,
        ),
    )

    dp = Dispatcher()
    dp.include_router(router)

    await set_commands(bot)

    logger.info("Бот запущен.")
    logger.info("Игры: Города, Угадай число, Камень-ножницы-бумага, Забери золото")

    await dp.start_polling(bot)


if __name__ == "__main__":
    asyncio.run(main())