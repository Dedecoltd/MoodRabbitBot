import requests
from datetime import datetime, timezone
from telegram import Update
from telegram.ext import ApplicationBuilder, CommandHandler, ContextTypes

# --- Membit API configuration ---
MEMBIT_API_KEY = "u-hneQab5PoJhgTqYJCgZCIflBnLW4trXFeshH4Pcfy6Gy0guJ"
BASE_URL = "https://api.membit.ai/v1"

# --- Telegram Bot Token ---
BOT_TOKEN = "8372934649:AAHFwCRpAjg8gE01YOF6DxzGYBALn7yjZdY"


# ------------------ COMMAND HANDLERS ------------------

async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    message = (
        "🐇 Welcome to MoodRabbitBot!\n\n"
        "Powered by Membit & SentimAI 🧠\n"
        "I analyze the crypto market’s sentiment and trending data in real time.\n\n"
        "Try these commands:\n"
        "• /mood — Get the current market mood\n"
        "• /trend — View trending crypto topics\n"
        "• /time — Check the current UTC and local time\n"
        "• /about — Learn more about Membit & SentimAI\n"
        "• /help — See all available commands"
    )
    await update.message.reply_text(message)


async def about(update: Update, context: ContextTypes.DEFAULT_TYPE):
    message = (
        "🌐 *About Membit & SentimAI*\n\n"
        "Membit is an AI-powered Web3 data network that clusters real conversations, "
        "news, and social data to reveal what the crypto market is *feeling*.\n\n"
        "SentimAI analyzes this data to detect sentiment and trending topics — "
        "helping users understand whether the market mood is bullish 🟢 or bearish 🔴."
    )
    await update.message.reply_text(message, parse_mode="Markdown")


async def help_command(update: Update, context: ContextTypes.DEFAULT_TYPE):
    message = (
        "📘 *MoodRabbitBot Help*\n\n"
        "Available commands:\n"
        "• /start — Intro & quick guide\n"
        "• /mood — Analyze the current crypto market mood\n"
        "• /trend — Show top trending crypto topics\n"
        "• /time — Check the current UTC and local time\n"
        "• /about — Learn about Membit & SentimAI\n\n"
        "💡 Tip: Use /mood and /trend to see how the crypto community feels in real time.\n"
        "🧠 Powered by Membit & SentimAI"
    )
    await update.message.reply_text(message, parse_mode="Markdown")


async def time_command(update: Update, context: ContextTypes.DEFAULT_TYPE):
    utc_time = datetime.now(timezone.utc).strftime("%Y-%m-%d %H:%M:%S UTC")
    local_time = datetime.now().strftime("%Y-%m-%d %H:%M:%S Local")
    message = (
        f"⏰ *Current Time:*\n"
        f"• {utc_time}\n"
        f"• {local_time}"
    )
    await update.message.reply_text(message, parse_mode="Markdown")


# --- /trend command ---
async def trend(update: Update, context: ContextTypes.DEFAULT_TYPE):
    url = f"{BASE_URL}/clusters/search?q=crypto&limit=5"
    headers = {"X-Membit-Api-Key": MEMBIT_API_KEY}

    try:
        response = requests.get(url, headers=headers, timeout=10)
        data = response.json()
        clusters = data.get("clusters", [])

        if not clusters:
            await update.message.reply_text("⚠️ No trending data found right now.")
            return

        msg = "*🔥 Top Trending Topics on Membit:*\n\n"
        for c in clusters:
            label = c.get("label", "Unknown")
            score = round(c.get("search_score", 0), 2)
            msg += f"• {label} ({score})\n"

        await update.message.reply_text(msg, parse_mode="Markdown")

    except Exception as e:
        await update.message.reply_text(f"⚠️ Error fetching trends: {e}")


# --- /mood command ---
async def mood(update: Update, context: ContextTypes.DEFAULT_TYPE):
    url = f"{BASE_URL}/clusters/search?q=crypto&limit=15"
    headers = {"X-Membit-Api-Key": MEMBIT_API_KEY}

    try:
        response = requests.get(url, headers=headers, timeout=10)
        data = response.json()
        clusters = data.get("clusters", [])

        if not clusters:
            await update.message.reply_text("⚠️ Couldn't detect market mood right now.")
            return

        bullish_count = bearish_count = neutral_count = 0

        for c in clusters:
            label = c.get("label", "").lower()
            sentiment = c.get("sentiment", "").lower()

            if not sentiment:
                if any(word in label for word in ["bull", "up", "rally", "gain", "rise", "moon"]):
                    sentiment = "bullish"
                elif any(word in label for word in ["bear", "down", "crash", "fear", "loss", "drop"]):
                    sentiment = "bearish"
                else:
                    sentiment = "neutral"

            if "bull" in sentiment or "positive" in sentiment:
                bullish_count += 1
            elif "bear" in sentiment or "negative" in sentiment:
                bearish_count += 1
            else:
                neutral_count += 1

        total = bullish_count + bearish_count + neutral_count
        if total == 0:
            await update.message.reply_text("⚠️ No valid sentiment data available.")
            return

        bullish_percent = round((bullish_count / total) * 100, 1)
        bearish_percent = round((bearish_count / total) * 100, 1)
        neutral_percent = round((neutral_count / total) * 100, 1)

        if bullish_percent > bearish_percent + 5:
            overall = "🟢 *Market Mood: Bullish*"
        elif bearish_percent > bullish_percent + 5:
            overall = "🔴 *Market Mood: Bearish*"
        else:
            overall = "⚪ *Market Mood: Neutral*"

        msg = (
            f"{overall}\n\n"
            f"📊 Sentiment Breakdown:\n"
            f"🟢 Bullish: {bullish_percent}%\n"
            f"🔴 Bearish: {bearish_percent}%\n"
            f"⚪ Neutral: {neutral_percent}%\n"
            f"\n(Analyzed {total} clusters from Membit)"
        )

        await update.message.reply_text(msg, parse_mode="Markdown")

    except Exception as e:
        await update.message.reply_text(f"⚠️ Error fetching mood: {e}")


# ------------------ MAIN ------------------

def main():
    app = ApplicationBuilder().token(BOT_TOKEN).build()

    app.add_handler(CommandHandler("start", start))
    app.add_handler(CommandHandler("about", about))
    app.add_handler(CommandHandler("help", help_command))
    app.add_handler(CommandHandler("time", time_command))
    app.add_handler(CommandHandler("trend", trend))
    app.add_handler(CommandHandler("mood", mood))

    print("🐇 MoodRabbitBot is running...")
    app.run_polling()


if __name__ == "__main__":
    main()
