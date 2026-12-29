import os
import logging
from contextlib import asynccontextmanager
from fastapi import FastAPI, Request, HTTPException
from telegram import Update, LabeledPrice, InlineKeyboardButton, InlineKeyboardMarkup
from telegram.ext import Application, CommandHandler, CallbackQueryHandler, PreCheckoutQueryHandler, MessageHandler, filters, ContextTypes

logging.basicConfig(level=logging.INFO)
log = logging.getLogger(__name__)
BOT_TOKEN = os.environ["BOT_TOKEN"]
WEBHOOK_SECRET = os.environ["WEBHOOK_SECRET"]
HOSTNAME = os.environ.get("RENDER_EXTERNAL_HOSTNAME")
if not HOSTNAME:
    raise RuntimeError("Falta RENDER_EXTERNAL_HOSTNAME.")
WEBHOOK_URL = f"https://{HOSTNAME}/telegram/{WEBHOOK_SECRET}"
PDF_PATH = os.path.join(os.path.dirname(__file__), "organiza_tu_dinero_30_dias.pdf")
PRICE_STARS = 100  # Precio de ejemplo; confirmar antes de vender.
tg = Application.builder().token(BOT_TOKEN).build()

async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    keyboard = [[InlineKeyboardButton("📘 Ver guía · 100 ⭐", callback_data="buy_guide")]]
    await update.message.reply_text("¡Bienvenido/a a Dinero Inteligente!\\nGuías digitales para organizar tus finanzas.", reply_markup=InlineKeyboardMarkup(keyboard))

async def catalogo(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await update.message.reply_text("📘 Organiza tu dinero en 30 días. Usa /start para ver la opción de compra.")

async def ayuda(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await update.message.reply_text("Ayuda: configura aquí un correo o usuario real de soporte antes de vender.")

async def terms(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await update.message.reply_text("Condiciones provisionales: guía digital educativa entregada por Telegram tras el pago. Completa identidad del vendedor, contacto, condiciones de compra y política de reembolsos antes de vender.")

async def buy(update: Update, context: ContextTypes.DEFAULT_TYPE):
    q = update.callback_query
    await q.answer()
    await context.bot.send_invoice(chat_id=q.message.chat_id, title="Organiza tu dinero en 30 días",
        description="Guía digital práctica en PDF.", payload="guia_dinero_30_dias_v1",
        provider_token="", currency="XTR", prices=[LabeledPrice("Guía PDF", PRICE_STARS)])

async def precheckout(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await update.pre_checkout_query.answer(ok=True)

async def paid(update: Update, context: ContextTypes.DEFAULT_TYPE):
    payment = update.message.successful_payment
    log.info("Pago recibido: %s", payment.telegram_payment_charge_id)
    if not os.path.exists(PDF_PATH):
        await update.message.reply_text("Pago recibido, pero hubo un problema con la entrega. Contacta con soporte.")
        return
    with open(PDF_PATH, "rb") as f:
        await update.message.reply_document(document=f, caption="¡Gracias por tu compra! Aquí tienes tu guía.")

tg.add_handler(CommandHandler("start", start))
tg.add_handler(CommandHandler("catalogo", catalogo))
tg.add_handler(CommandHandler("ayuda", ayuda))
tg.add_handler(CommandHandler("terms", terms))
tg.add_handler(CallbackQueryHandler(buy, pattern="^buy_guide$"))
tg.add_handler(PreCheckoutQueryHandler(precheckout))
tg.add_handler(MessageHandler(filters.SUCCESSFUL_PAYMENT, paid))

@asynccontextmanager
async def lifespan(app: FastAPI):
    await tg.initialize()
    await tg.start()
    await tg.bot.set_webhook(url=WEBHOOK_URL, secret_token=WEBHOOK_SECRET)
    yield
    await tg.bot.delete_webhook()
    await tg.stop()
    await tg.shutdown()

app = FastAPI(lifespan=lifespan)

@app.get("/")
async def health():
    return {"status":"ok","service":"Dinero Inteligente"}

@app.post("/telegram/{secret}")
async def webhook(secret: str, request: Request):
    if secret != WEBHOOK_SECRET:
        raise HTTPException(status_code=403, detail="Forbidden")
    update = Update.de_json(await request.json(), tg.bot)
    await tg.process_update(update)
    return {"ok":True}
