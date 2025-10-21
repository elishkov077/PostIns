import os
import pandas as pd
import datetime
from telegram import Update
from telegram.ext import ApplicationBuilder, CommandHandler, MessageHandler, filters, ContextTypes

# === 🔹 Konfiqurasiya ===
TOKEN = "8357517270:AAEr6SEmr3o7ojU-X1fa-g-HuSNstQa0B5c"

# 💾 Faylların saxlandığı əsas qovluq (müstəqil və portativ)
BASE_DIR = os.path.join(os.path.expanduser("~"), "Telegram_PostBot")
POSTS_FOLDER = os.path.join(BASE_DIR, "posts")
EXCEL_FILE = os.path.join(BASE_DIR, "orders.xlsx")

COLUMNS = ["Post", "Say"]

# === 🔹 Ətraf mühitin hazırlanması ===
os.makedirs(POSTS_FOLDER, exist_ok=True)

if not os.path.exists(EXCEL_FILE):
    today = str(datetime.date.today())
    df = pd.DataFrame(columns=COLUMNS)
    with pd.ExcelWriter(EXCEL_FILE, engine="openpyxl") as writer:
        df.to_excel(writer, sheet_name=today, index=False)

# === 🔹 Funksiyalar ===
def get_post_link(post_number):
    folder_path = os.path.join(POSTS_FOLDER, str(post_number))
    link_file = os.path.join(folder_path, "link.txt")
    if os.path.exists(link_file):
        with open(link_file, "r", encoding="utf-8") as f:
            return f.read().strip()
    return None


def update_excel(post_number):
    today = str(datetime.date.today())
    try:
        df = pd.read_excel(EXCEL_FILE, sheet_name=today)
    except:
        df = pd.DataFrame(columns=COLUMNS)

    post_str = str(post_number)
    if post_str in df["Post"].astype(str).values:
        df.loc[df["Post"].astype(str) == post_str, "Say"] += 1
    else:
        df = pd.concat([df, pd.DataFrame([[post_str, 1]], columns=COLUMNS)], ignore_index=True)

    with pd.ExcelWriter(EXCEL_FILE, engine="openpyxl", mode="a", if_sheet_exists="replace") as writer:
        df.to_excel(writer, sheet_name=today, index=False)


def create_table_text():
    today = str(datetime.date.today())
    try:
        df = pd.read_excel(EXCEL_FILE, sheet_name=today)
        if df.empty:
            return None
    except:
        return None

    table = "📊 Bu günün statistikası:\n\n"
    table += f"{'Post':<6} | {'Say':<3}\n"
    table += "───────┼────\n"
    for _, row in df.iterrows():
        table += f"{str(row['Post']):<6} | {str(row['Say']):<3}\n"
    return table


# === 🔹 Komandalar ===
async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await update.message.reply_text(
        "👋 Salam! Sadəcə post nömrəsini yaz (məs: 2, 10 və s.)\n"
        "Mən linki göndərəcəyəm və Excel-də sayını qeyd edəcəm.\n\n"
        "📊 Statistikaya baxmaq üçün yaz: goster"
    )


async def handle_message(update: Update, context: ContextTypes.DEFAULT_TYPE):
    text = update.message.text.strip()

    if text.lower() == "goster":
        table_text = create_table_text()
        if table_text:
            await update.message.reply_text(f"```\n{table_text}\n```", parse_mode="Markdown")
        else:
            await update.message.reply_text("📭 Bu gün üçün heç bir məlumat yoxdur.")
        return

    if text.isdigit():
        post_number = text
        folder_path = os.path.join(POSTS_FOLDER, post_number)
        link = get_post_link(post_number)

        if os.path.exists(folder_path) and link:
            update_excel(post_number)
            await update.message.reply_text(f"✅ {post_number} nömrəli post:\n{link}")
        else:
            await update.message.reply_text("❌ Bu post üçün link.txt tapılmadı və ya qovluq yoxdur.")
    else:
        await update.message.reply_text("📩 Sadəcə post nömrəsini yaz (məs: 1, 2, 3...) və ya 'goster' yaz.")


# === 🔹 Botu işə sal ===
app = ApplicationBuilder().token(TOKEN).build()
app.add_handler(CommandHandler("start", start))
app.add_handler(MessageHandler(filters.TEXT & (~filters.COMMAND), handle_message))

print("🚀 Bot hazırdır. Telegramda mesaj göndər və yoxla!")
app.run_polling()
