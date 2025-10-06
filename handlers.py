from telegram import Update, InlineKeyboardMarkup, InlineKeyboardButton
from telegram.ext import ContextTypes
from settings import (
    TELEGRAM_SUPPORT_CHAT_ID,
    FORWARD_MODE,
    PERSONAL_ACCOUNT_CHAT_ID,
    WELCOME_MESSAGE,
)
import logging


async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Send a welcome message when the command /start is issued."""
    welcome_text = (
        "👋 Вітаємо! Ви звернулися до служби підтримки BlackSea. \n"
        "Я допоможу вам розібратись із платформою, продажами або оплатами. \n\n"
        "Щоб почати, виберіть, що вас цікавить 👇  \n\n"
        "Або просто напишіть своє запитання у чаті 💬"
    )
    keyboard = [
        [InlineKeyboardButton("1️⃣ Проблема з оплатою", callback_data="payment_issue")],
        [InlineKeyboardButton("2️⃣ Не можу увійти в акаунт", callback_data="login_issue")],
        [InlineKeyboardButton("3️⃣ Хочу дізнатися про умови продажу", callback_data="sales_info")],
        [InlineKeyboardButton("4️⃣ Інше питання", callback_data="other_issue")],
    ]
    reply_markup = InlineKeyboardMarkup(keyboard)
    await update.message.reply_text(
        welcome_text,
        reply_markup=reply_markup
    )


async def forward_to_group(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Forward user messages to the support group or personal account."""
    if FORWARD_MODE == "support_chat":
        forwarded_msg = await update.message.forward(TELEGRAM_SUPPORT_CHAT_ID)
    elif FORWARD_MODE == "personal_account":
        forwarded_msg = await update.message.forward(PERSONAL_ACCOUNT_CHAT_ID)
    else:
        await update.message.reply_text("Invalid forwarding mode.")
        return

    if forwarded_msg:
        # Store the user_id in the conversation context
        context.bot_data[str(forwarded_msg.message_id)] = update.effective_user.id
        await update.message.reply_text(
            "Ваше повідомлення надіслано. Ми зв'яжемося з вами найближчим часом!"
        )
        logging.info(
            f"Forwarded message ID: {forwarded_msg.message_id} from user ID: {update.effective_user.id}"
        )
    else:
        await update.message.reply_text(
            "На жаль, сталася помилка при відправці повідомлення. Будь ласка, спробуйте пізніше."
        )


async def forward_to_user(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Forward messages from the group or personal account back to the user."""
    logging.info("forward_to_user called")
    if update.message.reply_to_message and update.message.reply_to_message.from_user:
        logging.info("Message is a reply to another message")
        # Retrieve the user_id from the bot_data using the original message_id
        original_message_id = str(update.message.reply_to_message.message_id)
        user_id = context.bot_data.get(original_message_id)
        logging.info(f"Original message ID: {original_message_id}, User ID: {user_id}")
        if user_id:
            try:
                await context.bot.send_message(
                    chat_id=user_id, text=update.message.text
                )
                await update.message.reply_text(
                    "Ваше повідомлення успішно надіслано користувачу."
                )
                # Clean up the stored user_id
                del context.bot_data[original_message_id]
            except Exception as e:
                logging.error(f"Error sending message to user: {str(e)}")
                await update.message.reply_text(
                    "На жаль, сталася помилка при відправці повідомлення користувачу. Будь ласка, спробуйте пізніше."
                )
        else:
            logging.warning("Could not find the user to reply to.")
            await update.message.reply_text(
                "На жаль, не вдалося знайти користувача, якому потрібно відповісти. Будь ласка, спробуйте пізніше."
            )
    else:
        logging.warning("This message is not a reply to a forwarded message.")
        await update.message.reply_text(
            "Це повідомлення не є відповіддю на надіслане повідомлення. Будь ласка, спробуйте пізніше."
        )


async def button_callback_handler(update: Update, context: ContextTypes.DEFAULT_TYPE):
    query = update.callback_query
    await query.answer()

    if query.data == "payment_issue":
        await query.edit_message_text(text="Вы обрали 'Проблема с оплатой'. Будь ласка, опишіть вашу проблему детальніше.")
    elif query.data == "login_issue":
        await query.edit_message_text(text="Вы обрали 'Не можу увійти в аккаунт'. Будь ласка, опишіть, що саме відбувається коли ви намагаєтесь увійти.")
    elif query.data == "sales_info":
        await query.edit_message_text(text="Вы обрали 'Хочу дізнатись про умови продажу'. Яка інформація вас цікавить?")
    elif query.data == "other_issue":
        await query.edit_message_text(text="Вы обрали 'Інше питання'. Будь ласка, напишіть своє запитання.")
