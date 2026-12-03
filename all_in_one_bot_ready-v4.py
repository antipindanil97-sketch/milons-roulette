import asyncio
import json
import os
import sqlite3
import threading
import uuid
from http.server import BaseHTTPRequestHandler, HTTPServer
from aiogram import Bot, Dispatcher, F
from aiogram.filters import Command, CommandStart
from aiogram.types import (
    BotCommand,
    CallbackQuery,
    InlineKeyboardButton,
    InlineKeyboardMarkup,
    Message,
    WebAppInfo,
)

# === НАСТРОЙКИ ===
BOT_TOKEN = "9186384096:AAGAS_8hSZtIxTi2vp1n2Lolia1QmQqG4ZA"
ADMIN_ID = 9284253720
WEBAPP_URL = "https://boisterous-brioche-ffa798.netlify.app"
SBP_PHONE = "79243429699"
SBP_BANK = "ЮMoney"
INITIAL_TICKETS = 3

bot = Bot(token=BOT_TOKEN)
dp = Dispatcher()

conn = sqlite3.connect("roulette_bot.db", check_same_thread=False)
cur = conn.cursor()
cur.execute('''
CREATE TABLE IF NOT EXISTS orders (
    order_id TEXT PRIMARY KEY,
    user_id INTEGER NOT NULL,
    username TEXT NOT NULL,
    tickets INTEGER NOT NULL,
    price INTEGER NOT NULL,
    status TEXT NOT NULL
)
''')
conn.commit()


def start_health_server():
    port = int(os.environ.get("PORT", 10000))

    class HealthHandler(BaseHTTPRequestHandler):
        def do_GET(self):
            self.send_response(200)
            self.send_header("Content-Type", "text/plain; charset=utf-8")
            self.end_headers()
            self.wfile.write(b"OK")

        def log_message(self, format, *args):
            return

    server = HTTPServer(("0.0.0.0", port), HealthHandler)
    threading.Thread(target=server.serve_forever, daemon=True).start()


async def setup_bot_commands():
    commands = [
        BotCommand(command="start", description="Главное меню и покупка билетов"),
        BotCommand(command="roulette", description="Открыть UC Рулетку"),
        BotCommand(command="help", description="Реквизиты и как получить билеты"),
    ]
    await bot.set_my_commands(commands)


def main_menu() -> InlineKeyboardMarkup:
    return InlineKeyboardMarkup(
        inline_keyboard=[
            [
                InlineKeyboardButton(
                    text="Открыть UC Рулетку",
                    web_app=WebAppInfo(url=WEBAPP_URL),
                )
            ],
            [
                InlineKeyboardButton(text="1 билет • 100 ₽", callback_data="buy:1:100"),
                InlineKeyboardButton(text="3 билета • 270 ₽", callback_data="buy:3:270"),
            ],
            [
                InlineKeyboardButton(text="5 билетов • 425 ₽", callback_data="buy:5:425"),
                InlineKeyboardButton(text="10 билетов • 800 ₽", callback_data="buy:10:800"),
            ],
        ]
    )


@dp.message(CommandStart())
async def cmd_start(message: Message):
    text = (
        f"Привет, {message.from_user.first_name}! Это **MILONS UC Roulette**.\n\n"
        f"• Старт в игре: **{INITIAL_TICKETS} билета**\n"
        f"• Оплата: **{SBP_BANK} / СБП** на номер `{SBP_PHONE}`\n\n"
        f"Жми кнопку ниже, чтобы открыть рулетку или оформить билеты."
    )
    await message.answer(text, reply_markup=main_menu(), parse_mode="Markdown")


@dp.message(Command("roulette"))
async def cmd_roulette(message: Message):
    kb = InlineKeyboardMarkup(
        inline_keyboard=[
            [
                InlineKeyboardButton(
                    text="Открыть UC Рулетку",
                    web_app=WebAppInfo(url=WEBAPP_URL),
                )
            ]
        ]
    )
    await message.answer("Запускай рулетку:", reply_markup=kb)


@dp.message(Command("help"))
async def cmd_help(message: Message):
    text = (
        f"**Как пополнить билеты:**\n"
        f"1. Выбери пакет в меню (`/start`) и нажми оплату.\n"
        f"2. Переведи нужную сумму по **СБП / {SBP_BANK}** на `{SBP_PHONE}`.\n"
        f"3. Нажми **«Я оплатил, отправить на проверку»** и жди подтверждения админа.\n"
        f"4. После подтверждения бот пришлёт код активации и кнопку запуска."
    )
    await message.answer(text, parse_mode="Markdown")


@dp.callback_query(F.data.startswith("buy:"))
async def on_buy_click(callback: CallbackQuery):
    _, tickets_s, price_s = callback.data.split(":")
    tickets = int(tickets_s)
    price = int(price_s)
    order_id = f"TX{uuid.uuid4().hex[:6].upper()}"

    cur.execute(
        "INSERT INTO orders (order_id, user_id, username, tickets, price, status) VALUES (?, ?, ?, ?, ?, ?)",
        (order_id, callback.from_user.id, callback.from_user.username or "", tickets, price, "pending"),
    )
    conn.commit()

    kb = InlineKeyboardMarkup(
        inline_keyboard=[
            [
                InlineKeyboardButton(
                    text="Я оплатил, отправить на проверку",
                    callback_data=f"sent:{order_id}",
                )
            ]
        ]
    )

    text = (
        f"Заявка `{order_id}` на **{tickets} билетов** (**{price} ₽**):\n"
        f"1. Переведи **{price} ₽** по **СБП / {SBP_BANK}** на `{SBP_PHONE}`\n"
        f"2. Нажми кнопку **«Я оплатил, отправить на проверку»** ниже"
    )
    await callback.message.answer(text, reply_markup=kb, parse_mode="Markdown")
    await callback.answer()


@dp.callback_query(F.data.startswith("sent:"))
async def on_paid_sent(callback: CallbackQuery):
    order_id = callback.data.split(":", 1)[1]
    row = cur.execute(
        "SELECT user_id, username, tickets, price, status FROM orders WHERE order_id = ?",
        (order_id,),
    ).fetchone()

    if not row:
        await callback.answer("Заявка не найдена", show_alert=True)
        return

    user_id, username, tickets, price, status = row
    if status != "pending":
        await callback.answer("Эта заявка уже обработана", show_alert=True)
        return

    user_label = f"@{username}" if username else f"ID {user_id}"
    admin_kb = InlineKeyboardMarkup(
        inline_keyboard=[
            [
                InlineKeyboardButton(
                    text=f"Выдать +{tickets} бил.",
                    callback_data=f"ok:{order_id}",
                ),
                InlineKeyboardButton(
                    text="Отклонить",
                    callback_data=f"no:{order_id}",
                ),
            ]
        ]
    )

    await bot.send_message(
        ADMIN_ID,
        f"Оплата по заявке `{order_id}`\n"
        f"Игрок: {user_label} (`{user_id}`)\n"
        f"Пакет: **{tickets} билетов** — **{price} ₽**\n"
        f"Реквизиты: {SBP_BANK} / СБП `{SBP_PHONE}`",
        reply_markup=admin_kb,
        parse_mode="Markdown",
    )

    await callback.message.edit_text(
        f"Заявка `{order_id}` отправлена админу. Ожидай подтверждения перевода.",
        parse_mode="Markdown",
    )
    await callback.answer("Отправлено админу")


@dp.callback_query(F.data.startswith("ok:"))
async def on_admin_ok(callback: CallbackQuery):
    if callback.from_user.id != ADMIN_ID:
        await callback.answer("Только для админа", show_alert=True)
        return

    order_id = callback.data.split(":", 1)[1]
    row = cur.execute(
        "SELECT user_id, tickets, status FROM orders WHERE order_id = ?",
        (order_id,),
    ).fetchone()

    if not row:
        await callback.answer("Заявка не найдена", show_alert=True)
        return

    user_id, tickets, status = row
    if status != "pending":
        await callback.answer("Уже обработано", show_alert=True)
        return

    cur.execute("UPDATE orders SET status = 'approved' WHERE order_id = ?", (order_id,))
    conn.commit()

    topup_url = f"{WEBAPP_URL}/?add_tickets={tickets}&code={order_id}"
    promo_code = f"PAY{order_id[2:]}-{tickets}"

    await bot.send_message(
        user_id,
        f"Оплата `{order_id}` подтверждена! Тебе доступно **+{tickets} билетов**.\n\n"
        f"Нажми кнопку ниже, чтобы открыть рулетку с начисленными билетами, либо введи код `{promo_code}` в игре.",
        parse_mode="Markdown",
        reply_markup=InlineKeyboardMarkup(
            inline_keyboard=[
                [
                    InlineKeyboardButton(
                        text=f"Открыть игру (+{tickets} бил.)",
                        web_app=WebAppInfo(url=topup_url),
                    )
                ]
            ]
        ),
    )

    await callback.message.edit_text(
        callback.message.text + f"\n\n✅ Выдано. Код: `{promo_code}`",
        parse_mode="Markdown",
    )
    await callback.answer("Билеты выданы")


@dp.callback_query(F.data.startswith("no:"))
async def on_admin_no(callback: CallbackQuery):
    if callback.from_user.id != ADMIN_ID:
        await callback.answer("Только для админа", show_alert=True)
        return

    order_id = callback.data.split(":", 1)[1]
    row = cur.execute(
        "SELECT user_id, status FROM orders WHERE order_id = ?",
        (order_id,),
    ).fetchone()

    if not row:
        await callback.answer("Заявка не найдена", show_alert=True)
        return

    user_id, status = row
    if status != "pending":
        await callback.answer("Уже обработано", show_alert=True)
        return

    cur.execute("UPDATE orders SET status = 'rejected' WHERE order_id = ?", (order_id,))
    conn.commit()

    await bot.send_message(
        user_id,
        f"Платёж по заявке `{order_id}` не найден. Проверь перевод на `{SBP_PHONE}` ({SBP_BANK} / СБП) и напиши в бот.",
        parse_mode="Markdown",
    )

    await callback.message.edit_text(callback.message.text + "\n\n❌ Отклонено")
    await callback.answer("Отклонено")


@dp.message(F.web_app_data)
async def on_webapp_data(message: Message):
    raw = message.web_app_data.data
    try:
        data = json.loads(raw)
        text_out = (
            f"Заявка на выигрыш из Mini App:\n"
            f"Игрок: @{message.from_user.username or message.from_user.id} (`{message.from_user.id}`)\n"
            f"Код: `{data.get('ticket')}`\n"
            f"PUBG ID: `{data.get('pubg_id')}`\n"
            f"Приз: **{data.get('uc_amount')} UC**"
        )
    except Exception:
        text_out = f"Данные из Mini App от `{message.from_user.id}`:\n`{raw}`"

    await bot.send_message(ADMIN_ID, text_out, parse_mode="Markdown")
    await message.answer("Заявка на выигрыш отправлена! Ожидай выдачи UC.")


@dp.message(F.text)
async def on_text(message: Message):
    txt = message.text.strip()
    user_tag = f"@{message.from_user.username}" if message.from_user.username else f"ID {message.from_user.id}"

    if txt.startswith("WIN-") or "Заявка на приз:" in txt or txt.startswith("Оплата СБП"):
        await bot.send_message(
            ADMIN_ID,
            f"От {user_tag} (`{message.from_user.id}`):\n\n{txt}",
            parse_mode="Markdown",
        )
        await message.answer("Принято и передано администратору.")
    else:
        await message.answer(
            "Выбери действие в меню ниже:",
            reply_markup=main_menu(),
        )


async def main():
    start_health_server()
    await setup_bot_commands()
    await dp.start_polling(bot)


if __name__ == "__main__":
    asyncio.run(main())
