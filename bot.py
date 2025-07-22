import logging
from telegram import Update, ReplyKeyboardMarkup, InlineKeyboardButton, InlineKeyboardMarkup
from telegram.ext import ApplicationBuilder, CommandHandler, ContextTypes, ConversationHandler, MessageHandler, filters, CallbackQueryHandler
from users import register_user, get_profile, increment_games_played, increment_wins, get_leaderboard, can_claim_daily, claim_daily
from coins import get_user_coins, add_coins, deduct_coins
from games.eight_ball import eight_ball
from games.uno import uno
from games.chess import chess
from games.rps import rps
from dotenv import load_dotenv
import os
import sqlite3

load_dotenv()
BOT_TOKEN = os.getenv("TELEGRAM_BOT_TOKEN")

logging.basicConfig(
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s', level=logging.INFO
)
logger = logging.getLogger(__name__)

GAMES = ['8ball', 'uno', 'chess', 'rps']
GAME_ENTRY_FEES = {'8ball': 5, 'uno': 5, 'chess': 5, 'rps': 0}
GAME_PAYOUTS = {'8ball': 10, 'uno': 15, 'chess': 20, 'rps': 10}

pending_matches = {}
CHOOSE_GAME = 0

async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    user = update.effective_user
    register_user(user.id, user.username)
    logger.info(f"/start used by {user.id} (@{user.username})")
    await update.message.reply_text(
        f"Welcome to Telegram Casino, {user.first_name}! Use /play to start a game."
    )

async def profile(update: Update, context: ContextTypes.DEFAULT_TYPE):
    user = update.effective_user
    logger.info(f"/profile used by {user.id} (@{user.username})")
    profile = get_profile(user.id)
    if profile:
        await update.message.reply_text(
            f"Profile:\nUsername: {profile['username']}\nCoins: {get_user_coins(user.id)}"
        )
    else:
        await update.message.reply_text("Profile not found. Use /start to register.")

async def coins_cmd(update: Update, context: ContextTypes.DEFAULT_TYPE):
    user = update.effective_user
    logger.info(f"/coins used by {user.id} (@{user.username})")
    coins = get_user_coins(user.id)
    await update.message.reply_text(f"You have {coins} coins.")

async def leaderboard(update: Update, context: ContextTypes.DEFAULT_TYPE):
    logger.info(f"/leaderboard used by {update.effective_user.id} (@{update.effective_user.username})")
    conn = sqlite3.connect("db.sqlite")
    c = conn.cursor()
    c.execute("SELECT username, (SELECT coins FROM coins WHERE coins.user_id = users.user_id) as coins FROM users ORDER BY coins DESC LIMIT 5")
    rows = c.fetchall()
    conn.close()
    msg = "🏆 Leaderboard:\n"
    for i, (username, coins) in enumerate(rows, 1):
        msg += f"{i}. @{username or 'Unknown'} - {coins or 0} coins\n"
    await update.message.reply_text(msg)

async def leaderboard_wins(update: Update, context: ContextTypes.DEFAULT_TYPE):
    logger.info(f"/leaderboard_wins used by {update.effective_user.id} (@{update.effective_user.username})")
    leaders = get_leaderboard()
    if not leaders:
        await update.message.reply_text("No leaderboard data yet.")
        return
    msg = "🏆 Top 5 by Wins:\n"
    for i, (username, wins) in enumerate(leaders, 1):
        msg += f"{i}. @{username or 'Unknown'} - {wins} wins\n"
    await update.message.reply_text(msg)

async def daily(update: Update, context: ContextTypes.DEFAULT_TYPE):
    user = update.effective_user
    logger.info(f"/daily used by {user.id} (@{user.username})")
    if can_claim_daily(user.id):
        add_coins(user.id, 10)
        claim_daily(user.id)
        await update.message.reply_text("🎁 You claimed your daily 10 coins!")
    else:
        await update.message.reply_text("⏳ You've already claimed your daily reward. Try again later.")

async def choose_game(update: Update, context: ContextTypes.DEFAULT_TYPE):
    query = update.callback_query
    user = update.effective_user
    await query.answer()
    data = query.data  # e.g., "/play 8ball"
    if not data.startswith("/play "):
        await query.edit_message_text("❌ Invalid selection.")
        return ConversationHandler.END
    game = data.split(" ", 1)[1].strip().lower()
    entry_fee = GAME_ENTRY_FEES.get(game, 0)
    coins = get_user_coins(user.id)
    if coins < entry_fee:
        await query.edit_message_text(f"❌ You need at least {entry_fee} coins to play {game}. You have {coins}.")
        return ConversationHandler.END
    # Deduct entry fee if needed
    if entry_fee > 0:
        deduct_coins(user.id, entry_fee)
    # Play the selected game
    if game == "8ball":
        win, result_str = eight_ball(user.id)
        payout = GAME_PAYOUTS["8ball"]
    elif game == "uno":
        win, result_str = uno(user.id)
        payout = GAME_PAYOUTS["uno"]
    elif game == "chess":
        win, result_str = chess(user.id)
        payout = GAME_PAYOUTS["chess"]
    elif game == "rps":
        win, result_str = rps(user.id)
        payout = GAME_PAYOUTS["rps"]
    else:
        await query.edit_message_text("❌ Unknown game.")
        return ConversationHandler.END
    if win:
        add_coins(user.id, payout)
        await query.edit_message_text(f"{result_str} (+{payout} coins)")
    else:
        await query.edit_message_text(result_str)
    return ConversationHandler.END

async def play(update: Update, context: ContextTypes.DEFAULT_TYPE):
    user = update.effective_user
    logger.info(f"/play used by {user.id} (@{user.username})")
    if not hasattr(context, 'args') or not context.args or len(context.args) == 0:
        keyboard = [
            [InlineKeyboardButton("🎱 8Ball", callback_data="/play 8ball")],
            [InlineKeyboardButton("🃏 Uno", callback_data="/play uno")],
            [InlineKeyboardButton("♟️ Chess", callback_data="/play chess")],
            [InlineKeyboardButton("✊🖐✌ Rock Paper Scissors", callback_data="/play rps")],
        ]
        reply_markup = InlineKeyboardMarkup(keyboard)
        await update.message.reply_text(
            "Choose a game to play:",
            reply_markup=reply_markup
        )
        return CHOOSE_GAME
    # ... handle /play with arguments if needed ...

async def handle_button(update: Update, context: ContextTypes.DEFAULT_TYPE):
    query = update.callback_query
    user = update.effective_user
    await query.answer()

    game_choice = query.data

    if game_choice == "play_8ball":
        winner_id = eight_ball(user.id)
        game_name = "8 Ball"
    elif game_choice == "play_uno":
        winner_id = uno(user.id)
        game_name = "Uno"
    elif game_choice == "play_chess":
        winner_id = chess(user.id)
        game_name = "Chess"
    else:
        await query.edit_message_text("❌ Invalid game.")
        return

    if winner_id == user.id:
        add_coins(user.id, 10)
        await query.edit_message_text(f"🏆 You won 10 coins playing {game_name}!")
    else:
        await query.edit_message_text(f"😢 You lost in {game_name}. Try again!")

def main():
    app = ApplicationBuilder().token(BOT_TOKEN).build()
    app.add_handler(CommandHandler("start", start))
    app.add_handler(CommandHandler("profile", profile))
    app.add_handler(CommandHandler("coins", coins_cmd))
    app.add_handler(CommandHandler("leaderboard", leaderboard))
    app.add_handler(CommandHandler("leaderboard_wins", leaderboard_wins))
    app.add_handler(CommandHandler("daily", daily))
    play_conv = ConversationHandler(
        entry_points=[CommandHandler('play', play)],
        states={
            CHOOSE_GAME: [CallbackQueryHandler(choose_game)],
        },
        fallbacks=[],
    )
    app.add_handler(play_conv)
    print("Bot is running...")
    app.run_polling()

if __name__ == "__main__":
    main()