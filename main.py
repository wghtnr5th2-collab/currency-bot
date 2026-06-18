import requests
import datetime
import os
from telegram import Update, ReplyKeyboardMarkup
from telegram.ext import Application, CommandHandler, MessageHandler, ContextTypes, filters

TOKEN = os.getenv("TOKEN")

user_state = {}

keyboard = ReplyKeyboardMarkup(
    [["EUR", "USD"]],
    resize_keyboard=True
)

def get_rates():
    xml = requests.get("https://www.cbr.ru/scripts/XML_daily.asp").text

    def extract(code):
        start = xml.find(f"<CharCode>{code}</CharCode>")
        start = xml.find("<Value>", start) + 7
        end = xml.find("</Value>", start)
        return float(xml[start:end].replace(",", "."))

    return extract("EUR"), extract("USD")


async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await update.message.reply_text(
        "Выберите валюту:",
        reply_markup=keyboard
    )


async def handle(update: Update, context: ContextTypes.DEFAULT_TYPE):
    user_id = update.message.from_user.id
    text = update.message.text.strip()

    eur, usd = get_rates()
    today = datetime.date.today().strftime("%d.%m.%Y")

    if text in ["EUR", "USD"]:
        user_state[user_id] = text
        await update.message.reply_text(f"Введите сумму в {text}")
        return

    if user_id not in user_state:
        await update.message.reply_text("Сначала выберите EUR или USD")
        return

    try:
        amount = float(text.replace(",", "."))
    except:
        await update.message.reply_text("Введите число, например 100 или 100.5")
        return

    currency = user_state[user_id]
    rate = eur if currency == "EUR" else usd

    base = amount * rate
    final = base * 1.05

    await update.message.reply_text(
        f"Курс ЦБ РФ {currency} на {today}: {rate} ₽\n\n"
        f"{amount} × {rate} = {base:.2f} ₽\n"
        f"Комиссия банка за конвертацию (5%): {final:.2f} ₽"
    )

    await update.message.reply_text(f"💰 ИТОГО: {round(final)} ₽")


app = Application.builder().token(TOKEN).build()
app.add_handler(CommandHandler("start", start))
app.add_handler(MessageHandler(filters.TEXT & ~filters.COMMAND, handle))

app.run_polling()