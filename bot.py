
import logging
from telegram import Update, InlineKeyboardButton, InlineKeyboardMarkup
from telegram.ext import Application, CommandHandler, MessageHandler, CallbackQueryHandler, filters, ContextTypes
import json
import sys
BOT_TOKEN = "8532057479:AAFmAQ1yUIfjnjBFtFw9iBGo8ASegRM46g8"





# ====== SETUP ======
logging.basicConfig(
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    level=logging.INFO
)
logger = logging.getLogger(__name__)

print("=" * 50)
print("🤖 TELEGRAM BOT STARTING")
print("=" * 50)

# User data storage
USER_DATA_FILE = 'user_data.json'

def load_user_data():
    """Load user data from JSON file"""
    try:
        with open(USER_DATA_FILE, 'r', encoding='utf-8') as f:
            return json.load(f)
    except (FileNotFoundError, json.JSONDecodeError):
        return {}

def save_user_data(data):
    """Save user data to JSON file"""
    with open(USER_DATA_FILE, 'w', encoding='utf-8') as f:
        json.dump(data, f, indent=2, ensure_ascii=False)

user_data = load_user_data()
print(f"✅ Loaded {len(user_data)} user records")

# ====== COMMANDS LIST ======
COMMANDS_LIST = """
📋 **AVAILABLE COMMANDS:**

/start - Start the bot and show main menu
/help - Show this help message with all commands
/balance - Check your current balance
/deposit - Make a deposit to your account
/profile - View your profile information
/invite - Get your personal invite link
/commission - Check your commission earnings
/register - Register your account

💰 **Deposit Options:**
• Use /deposit command to see deposit menu
• Or click Deposit button for quick deposits

👥 **Referral System:**
• Share your invite link to invite friends
• Earn 10% commission on their deposits
• Track your invited members

📊 **Features:**
• Real-time balance tracking
• Secure deposit system
• Commission earnings
• User profile management
"""

# ====== BUTTON CREATION FUNCTIONS ======
def create_main_menu_buttons():
    """Create main menu buttons"""
    return [
        [InlineKeyboardButton("💰 Balance", callback_data="balance"),
         InlineKeyboardButton("💳 Deposit", callback_data="deposit")],
        [InlineKeyboardButton("👤 Profile", callback_data="profile"),
         InlineKeyboardButton("👥 Invited", callback_data="invited")],
        [InlineKeyboardButton("📊 Commission", callback_data="commission"),
         InlineKeyboardButton("📝 Register", callback_data="register")],
        [InlineKeyboardButton("📋 Commands", callback_data="commands")]
    ]

def create_deposit_buttons():
    """Create deposit buttons"""
    return [
        [InlineKeyboardButton("$10", callback_data="deposit_10"),
         InlineKeyboardButton("$50", callback_data="deposit_50"),
         InlineKeyboardButton("$100", callback_data="deposit_100")],
        [InlineKeyboardButton("Custom Amount", callback_data="deposit_custom")],
        [InlineKeyboardButton("📋 All Commands", callback_data="commands"),
         InlineKeyboardButton("🏠 Main Menu", callback_data="main_menu")]
    ]

# ====== HANDLERS ======

async def welcome_new_member(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Welcome new members with buttons"""
    for member in update.message.new_chat_members:
        if member.id == context.bot.id:
            await update.message.reply_text(
                "🤖 Thanks for adding me! I'll welcome new members and provide services."
            )
        else:
            user_id = str(member.id)
            username = member.username or member.first_name
            
            # Initialize user if new
            if user_id not in user_data:
                user_data[user_id] = {
                    "username": username,
                    "balance": 0.0,
                    "deposits": [],
                    "commission": 0.0,
                    "invited_by": None,
                    "invited_members": [],
                    "registered": False
                }
                save_user_data(user_data)
            
            # Welcome message with commands
            welcome_text = f"""
🎉 Welcome {member.first_name} to the group!

🤖 **I'm your personal assistant bot with these features:**

💰 **Balance & Deposits:**
• Check your balance anytime
• Make secure deposits
• Track your transactions

👤 **Profile & Account:**
• View your profile info
• Register your account
• Manage your settings

👥 **Referral System:**
• Invite friends with your link
• Earn 10% commission
• Track invited members

📊 **Commission:**
• Real-time commission tracking
• See your earnings
• Withdraw your commission

📋 **Available Commands:**
• /start - Show main menu
• /help - Show all commands
• /balance - Check balance
• /deposit - Make deposit
• /profile - View profile
• /invite - Get invite link
• /commission - Check commission
• /register - Register account

Use buttons below or type commands to get started!
            """
            
            reply_markup = InlineKeyboardMarkup(create_main_menu_buttons())
            
            await update.message.reply_text(
                welcome_text,
                reply_markup=reply_markup,
                parse_mode='Markdown'
            )

async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Handle /start command"""
    user = update.effective_user
    user_id = str(user.id)
    
    # Check for referral
    if context.args and len(context.args) > 0:
        arg = context.args[0]
        if arg.startswith('ref_'):
            referrer_id = arg.replace('ref_', '')
            if user_id != referrer_id and referrer_id in user_data:
                if user_id not in user_data:
                    user_data[user_id] = {
                        "username": user.username or user.first_name,
                        "balance": 0.0,
                        "deposits": [],
                        "commission": 0.0,
                        "invited_by": referrer_id,
                        "invited_members": [],
                        "registered": False
                    }
                    user_data[referrer_id]["invited_members"].append(user_id)
                    save_user_data(user_data)
                    await update.message.reply_text(f"👋 You were invited by user {referrer_id}!")
    
    # Initialize user if not exists
    if user_id not in user_data:
        user_data[user_id] = {
            "username": user.username or user.first_name,
            "balance": 0.0,
            "deposits": [],
            "commission": 0.0,
            "invited_by": None,
            "invited_members": [],
            "registered": False
        }
        save_user_data(user_data)
    
    start_text = f"""
👋 Hello {user.first_name}!

🤖 **Welcome to your personal assistant bot!**

📋 **Here are all available commands:**

**💰 Account Commands:**
• /balance - Check your current balance
• /deposit - Make a deposit to your account
• /profile - View your profile information
• /register - Register your account

**👥 Referral Commands:**
• /invite - Get your personal invite link
• /commission - Check your commission earnings

**📊 General Commands:**
• /start - Show this main menu
• /help - Show detailed help with all commands

**💡 Quick Actions:**
• Click buttons below for instant access
• Share your invite link to earn commission
• Deposit to unlock all features

Use the buttons below or type any command!
    """
    
    reply_markup = InlineKeyboardMarkup(create_main_menu_buttons())
    
    await update.message.reply_text(
        start_text,
        reply_markup=reply_markup,
        parse_mode='Markdown'
    )

async def help_command(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Handle /help command - show all commands"""
    await update.message.reply_text(
        COMMANDS_LIST,
        parse_mode='Markdown',
        reply_markup=InlineKeyboardMarkup(create_main_menu_buttons())
    )

async def balance_cmd(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Handle /balance command"""
    user_id = str(update.effective_user.id)
    if user_id in user_data:
        balance = user_data[user_id]["balance"]
        await update.message.reply_text(
            f"💰 *Your Balance:* `${balance:.2f}`\n\n"
            f"💡 *Commands you can use:*\n"
            f"• /deposit - Add funds to your account\n"
            f"• /profile - View your full profile\n"
            f"• /commission - Check your earnings\n"
            f"• /invite - Get your referral link\n\n"
            f"Or use buttons below:",
            parse_mode='Markdown',
            reply_markup=InlineKeyboardMarkup(create_main_menu_buttons())
        )
    else:
        await update.message.reply_text("⚠️ Please use /start first to initialize your account.")

async def deposit_cmd(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Handle /deposit command"""
    deposit_text = """
💳 **DEPOSIT MENU**

Choose a deposit amount or use custom deposit:

**Quick Deposit:**
• Click buttons for instant deposits
• $10, $50, or $100 options

**Custom Deposit:**
• Use /deposit [amount] command
• Example: /deposit 25

**Available Commands:**
• /balance - Check your balance
• /profile - View your profile
• /invite - Get referral link
• /commission - Check earnings
• /help - Show all commands

Select an option below:
    """
    
    reply_markup = InlineKeyboardMarkup(create_deposit_buttons())
    await update.message.reply_text(
        deposit_text,
        reply_markup=reply_markup,
        parse_mode='Markdown'
    )

async def profile_cmd(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Handle /profile command"""
    user_id = str(update.effective_user.id)
    if user_id in user_data:
        data = user_data[user_id]
        profile_text = (
            f"👤 *PROFILE INFORMATION*\n"
            f"━━━━━━━━━━━━━━━━━━━━\n"
            f"📛 *Name:* {data['username']}\n"
            f"💰 *Balance:* `${data['balance']:.2f}`\n"
            f"📊 *Commission:* `${data['commission']:.2f}`\n"
            f"👥 *Invited Members:* {len(data['invited_members'])}\n"
            f"📝 *Registered:* {'✅ Yes' if data['registered'] else '❌ No'}\n"
            f"🆔 *User ID:* `{user_id}`\n"
            f"━━━━━━━━━━━━━━━━━━━━\n\n"
            f"💡 *Available Commands:*\n"
            f"• /balance - Check balance\n"
            f"• /deposit - Add funds\n"
            f"• /invite - Get referral link\n"
            f"• /commission - Check earnings\n"
            f"• /register - Register account\n"
            f"• /help - Show all commands"
        )
        await update.message.reply_text(
            profile_text,
            parse_mode='Markdown',
            reply_markup=InlineKeyboardMarkup(create_main_menu_buttons())
        )
    else:
        await update.message.reply_text("⚠️ Please use /start first.")

async def invite_cmd(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Handle /invite command"""
    user = update.effective_user
    bot = await context.bot.get_me()
    invite_link = f"https://t.me/{bot.username}?start=ref_{user.id}"
    
    invite_text = f"""
👥 *YOUR INVITE LINK*

🔗 `{invite_link}`

💡 *How it works:*
1. Share this link with friends
2. They join using your link
3. You earn **10% commission** on their deposits!
4. Track your invited members

💰 *Commission Example:*
• Friend deposits $100 → You earn $10
• Friend deposits $50 → You earn $5

📋 *Available Commands:*
• /commission - Check your earnings
• /profile - View your profile
• /balance - Check your balance
• /deposit - Make a deposit
• /help - Show all commands

🎯 *Pro Tip:* Share your link in groups and with friends to maximize earnings!
    """
    
    await update.message.reply_text(
        invite_text,
        parse_mode='Markdown',
        reply_markup=InlineKeyboardMarkup(create_main_menu_buttons())
    )

async def commission_cmd(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Handle /commission command"""
    user_id = str(update.effective_user.id)
    if user_id in user_data:
        data = user_data[user_id]
        commission = data["commission"]
        invited = len(data["invited_members"])
        
        commission_text = f"""
📊 *COMMISSION DASHBOARD*
━━━━━━━━━━━━━━━━━━━━
💰 *Total Commission:* `${commission:.2f}`
👥 *Members Invited:* {invited}
📈 *Commission Rate:* 10% of their deposits
━━━━━━━━━━━━━━━━━━━━

💡 *How to earn more:*
1. Use /invite to get your link
2. Share it with friends
3. Earn 10% on every deposit they make

📋 *Available Commands:*
• /invite - Get your referral link
• /balance - Check your balance
• /profile - View your profile
• /deposit - Make a deposit
• /help - Show all commands

🚀 *Start inviting today and watch your earnings grow!*
        """
        
        await update.message.reply_text(
            commission_text,
            parse_mode='Markdown',
            reply_markup=InlineKeyboardMarkup(create_main_menu_buttons())
        )
    else:
        await update.message.reply_text("⚠️ Please use /start first.")

async def register_cmd(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Handle /register command"""
    user_id = str(update.effective_user.id)
    if user_id in user_data:
        if user_data[user_id]["registered"]:
            await update.message.reply_text(
                "✅ *You are already registered!*\n\n"
                "💡 *Available Commands:*\n"
                "• /balance - Check your balance\n"
                "• /deposit - Make a deposit\n"
                "• /invite - Get referral link\n"
                "• /commission - Check earnings\n"
                "• /profile - View your profile\n"
                "• /help - Show all commands",
                parse_mode='Markdown',
                reply_markup=InlineKeyboardMarkup(create_main_menu_buttons())
            )
        else:
            user_data[user_id]["registered"] = True
            save_user_data(user_data)
            await update.message.reply_text(
                "🎉 *REGISTRATION SUCCESSFUL!*\n\n"
                "✅ *You now have access to all features:*\n\n"
                "💰 *Deposit System:*\n"
                "• Make secure deposits\n"
                "• Withdraw your funds\n"
                "• Track transactions\n\n"
                "👥 *Referral System:*\n"
                "• Invite friends\n"
                "• Earn 10% commission\n"
                "• Track your team\n\n"
                "📊 *Account Features:*\n"
                "• Full profile access\n"
                "• Commission tracking\n"
                "• Balance management\n\n"
                "📋 *Available Commands:*\n"
                "• /deposit - Start depositing\n"
                "• /invite - Get your link\n"
                "• /commission - Check earnings\n"
                "• /balance - View balance\n"
                "• /profile - See profile\n"
                "• /help - All commands",
                parse_mode='Markdown',
                reply_markup=InlineKeyboardMarkup(create_main_menu_buttons())
            )
    else:
        await update.message.reply_text("⚠️ Please use /start first.")

async def button_handler(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Handle all button clicks"""
    query = update.callback_query
    await query.answer()
    user_id = str(query.from_user.id)
    
    if query.data == "balance":
        if user_id in user_data:
            balance = user_data[user_id]["balance"]
            await query.edit_message_text(
                f"💰 *Your Balance:* `${balance:.2f}`\n\n"
                f"💡 *Commands you can use:*\n"
                f"• /deposit - Add funds\n"
                f"• /profile - View profile\n"
                f"• /commission - Check earnings\n"
                f"• /invite - Get referral link\n"
                f"• /help - Show all commands",
                parse_mode='Markdown',
                reply_markup=InlineKeyboardMarkup(create_main_menu_buttons())
            )
        else:
            await query.edit_message_text("⚠️ Use /start first to initialize your account.")
    
    elif query.data == "deposit":
        deposit_text = """
💳 **DEPOSIT MENU**

Choose a deposit amount or use custom deposit:

**Quick Deposit:**
• $10, $50, or $100 options

**Custom Deposit:**
• Use /deposit [amount] command
• Example: /deposit 25

**Available Commands:**
• /balance - Check balance
• /profile - View profile
• /invite - Get referral link
• /commission - Check earnings
• /help - Show all commands

Select an option below:
        """
        await query.edit_message_text(
            deposit_text,
            parse_mode='Markdown',
            reply_markup=InlineKeyboardMarkup(create_deposit_buttons())
        )
    
    elif query.data == "profile":
        if user_id in user_data:
            data = user_data[user_id]
            profile_text = (
                f"👤 *PROFILE INFORMATION*\n"
                f"━━━━━━━━━━━━━━━━━━━━\n"
                f"📛 *Name:* {data['username']}\n"
                f"💰 *Balance:* `${data['balance']:.2f}`\n"
                f"📊 *Commission:* `${data['commission']:.2f}`\n"
                f"👥 *Invited Members:* {len(data['invited_members'])}\n"
                f"📝 *Registered:* {'✅ Yes' if data['registered'] else '❌ No'}\n"
                f"🆔 *User ID:* `{user_id}`\n"
                f"━━━━━━━━━━━━━━━━━━━━\n\n"
                f"💡 *Available Commands:*\n"
                f"• /balance - Check balance\n"
                f"• /deposit - Add funds\n"
                f"• /invite - Get referral link\n"
                f"• /commission - Check earnings\n"
                f"• /register - Register account\n"
                f"• /help - Show all commands"
            )
            await query.edit_message_text(
                profile_text,
                parse_mode='Markdown',
                reply_markup=InlineKeyboardMarkup(create_main_menu_buttons())
            )
        else:
            await query.edit_message_text("⚠️ Use /start first.")
    
    elif query.data == "invited":
        if user_id in user_data:
            invited = user_data[user_id]["invited_members"]
            if invited:
                text = f"👥 *Your Invited Members ({len(invited)}):*\n━━━━━━━━━━━━━━━━━━━━\n"
                for i, uid in enumerate(invited[:5], 1):
                    text += f"{i}. User ID: `{uid}`\n"
                if len(invited) > 5:
                    text += f"... and {len(invited) - 5} more\n"
                text += f"\n━━━━━━━━━━━━━━━━━━━━\n"
                text += f"💡 *Earn 10% on their deposits!*\n\n"
                text += f"📋 *Commands:*\n• /invite - Get your link\n• /commission - Check earnings\n• /help - All commands"
                await query.edit_message_text(
                    text,
                    parse_mode='Markdown',
                    reply_markup=InlineKeyboardMarkup(create_main_menu_buttons())
                )
            else:
                await query.edit_message_text(
                    "📭 *You haven't invited anyone yet.*\n\n"
                    "💡 *How to start:*\n"
                    "1. Use /invite to get your link\n"
                    "2. Share it with friends\n"
                    "3. Earn 10% commission!\n\n"
                    "📋 *Commands:*\n"
                    "• /invite - Get your link\n"
                    "• /commission - Check earnings\n"
                    "• /help - Show all commands",
                    parse_mode='Markdown',
                    reply_markup=InlineKeyboardMarkup(create_main_menu_buttons())
                )
        else:
            await query.edit_message_text("⚠️ Use /start first.")
    
    elif query.data == "commission":
        if user_id in user_data:
            commission = user_data[user_id]["commission"]
            invited = len(user_data[user_id]["invited_members"])
            await query.edit_message_text(
                f"📊 *Commission:* `${commission:.2f}`\n"
                f"👥 *Invited:* {invited} members\n"
                f"📈 *Rate:* 10% commission\n\n"
                f"💡 *Available Commands:*\n"
                f"• /invite - Get your link\n"
                f"• /balance - Check balance\n"
                f"• /profile - View profile\n"
                f"• /deposit - Make deposit\n"
                f"• /help - Show all commands",
                parse_mode='Markdown',
                reply_markup=InlineKeyboardMarkup(create_main_menu_buttons())
            )
        else:
            await query.edit_message_text("⚠️ Use /start first.")
    
    elif query.data == "register":
        if user_id in user_data:
            if user_data[user_id]["registered"]:
                await query.edit_message_text(
                    "✅ *You are already registered!*\n\n"
                    "💡 *Available Commands:*\n"
                    "• /balance - Check balance\n"
                    "• /deposit - Make deposit\n"
                    "• /invite - Get referral link\n"
                    "• /commission - Check earnings\n"
                    "• /profile - View profile\n"
                    "• /help - Show all commands",
                    parse_mode='Markdown',
                    reply_markup=InlineKeyboardMarkup(create_main_menu_buttons())
                )
            else:
                user_data[user_id]["registered"] = True
                save_user_data(user_data)
                await query.edit_message_text(
                    "✅ *Registration successful!*\n"
                    "You can now use all features.\n\n"
                    "📋 *Available Commands:*\n"
                    "• /deposit - Start depositing\n"
                    "• /invite - Get your link\n"
                    "• /commission - Check earnings\n"
                    "• /balance - View balance\n"
                    "• /profile - See profile\n"
                    "• /help - All commands",
                    parse_mode='Markdown',
                    reply_markup=InlineKeyboardMarkup(create_main_menu_buttons())
                )
        else:
            await query.edit_message_text("⚠️ Use /start first.")
    
    elif query.data == "commands":
        # Show all commands when "Commands" button is clicked
        await query.edit_message_text(
            COMMANDS_LIST,
            parse_mode='Markdown',
            reply_markup=InlineKeyboardMarkup(create_main_menu_buttons())
        )
    
    elif query.data.startswith("deposit_"):
        if user_id in user_data:
            try:
                amount_str = query.data.split("_")[1]
                amount = float(amount_str)
                user_data[user_id]["balance"] += amount
                user_data[user_id]["deposits"].append(amount)
                
                # Give commission to referrer
                if user_data[user_id]["invited_by"]:
                    referrer_id = user_data[user_id]["invited_by"]
                    if referrer_id in user_data:
                        commission = amount * 0.10
                        user_data[referrer_id]["commission"] += commission
                        user_data[referrer_id]["balance"] += commission
                
                save_user_data(user_data)
                
                await query.edit_message_text(
                    f"✅ *Deposit Successful!*\n"
                    f"━━━━━━━━━━━━━━━━━━━━\n"
                    f"💰 *Amount:* `${amount:.2f}`\n"
                    f"📈 *New Balance:* `${user_data[user_id]['balance']:.2f}`\n"
                    f"━━━━━━━━━━━━━━━━━━━━\n\n"
                    f"💡 *Available Commands:*\n"
                    f"• /balance - Check balance\n"
                    f"• /deposit - Make another deposit\n"
                    f"• /profile - View profile\n"
                    f"• /commission - Check earnings\n"
                    f"• /help - Show all commands",
                    parse_mode='Markdown',
                    reply_markup=InlineKeyboardMarkup(create_main_menu_buttons())
                )
            except Exception as e:
                await query.edit_message_text(
                    "❌ *Error processing deposit*\n\n"
                    "💡 *Available Commands:*\n"
                    "• /deposit - Try again\n"
                    "• /balance - Check balance\n"
                    "• /help - Show all commands",
                    parse_mode='Markdown',
                    reply_markup=InlineKeyboardMarkup(create_main_menu_buttons())
                )
        else:
            await query.edit_message_text("⚠️ Use /start first.")
    
    elif query.data == "deposit_custom":
        await query.edit_message_text(
            "💳 *Custom Deposit*\n\n"
            "To make a custom deposit, use:\n"
            "`/deposit [amount]`\n\n"
            "*Examples:*\n"
            "• `/deposit 25` - Deposit $25\n"
            "• `/deposit 100` - Deposit $100\n"
            "• `/deposit 500` - Deposit $500\n\n"
            "💡 *Available Commands:*\n"
            "• /balance - Check balance\n"
            "• /profile - View profile\n"
            "• /invite - Get referral link\n"
            "• /commission - Check earnings\n"
            "• /help - Show all commands",
            parse_mode='Markdown',
            reply_markup=InlineKeyboardMarkup(create_main_menu_buttons())
        )
    
    elif query.data == "main_menu":
        main_menu_text = f"""
🏠 *MAIN MENU*

🤖 **Welcome back!**

📋 **Quick Access Commands:**

💰 *Account Commands:*
• /balance - Check your balance
• /deposit - Make a deposit
• /profile - View your profile
• /register - Register account

👥 *Referral Commands:*
• /invite - Get your invite link
• /commission - Check commission

📊 *General Commands:*
• /start - Show this menu
• /help - Detailed help with all commands

💡 *Click buttons below or type any command!*
        """
        await query.edit_message_text(
            main_menu_text,
            parse_mode='Markdown',
            reply_markup=InlineKeyboardMarkup(create_main_menu_buttons())
        )

async def deposit_amount(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Handle /deposit [amount] command"""
    if context.args and len(context.args) == 1:
        try:
            amount = float(context.args[0])
            user_id = str(update.effective_user.id)
            
            if user_id in user_data:
                user_data[user_id]["balance"] += amount
                user_data[user_id]["deposits"].append(amount)
                save_user_data(user_data)
                
                await update.message.reply_text(
                    f"✅ *Custom deposit of `${amount:.2f}` successful!*\n\n"
                    f"💡 *Available Commands:*\n"
                    f"• /balance - Check new balance\n"
                    f"• /deposit - Make another deposit\n"
                    f"• /profile - View profile\n"
                    f"• /commission - Check earnings\n"
                    f"• /help - Show all commands",
                    parse_mode='Markdown',
                    reply_markup=InlineKeyboardMarkup(create_main_menu_buttons())
                )
            else:
                await update.message.reply_text("⚠️ Use /start first.")
        except ValueError:
            await update.message.reply_text(
                "❌ *Invalid amount format.*\n\n"
                "💡 *Correct Usage:*\n"
                "`/deposit [amount]`\n\n"
                "*Examples:*\n"
                "• `/deposit 25`\n"
                "• `/deposit 100.50`\n"
                "• `/deposit 500`",
                parse_mode='Markdown',
                reply_markup=InlineKeyboardMarkup(create_main_menu_buttons())
            )
    else:
        await update.message.reply_text(
            "💳 *Deposit Command Help*\n\n"
            "📝 *Usage:*\n"
            "`/deposit [amount]`\n\n"
            "*Examples:*\n"
            "• `/deposit 25` - Deposit $25\n"
            "• `/deposit 100` - Deposit $100\n"
            "• `/deposit 500` - Deposit $500\n\n"
            "💡 *Available Commands:*\n"
            "• /balance - Check balance\n"
            "• /profile - View profile\n"
            "• /invite - Get referral link\n"
            "• /commission - Check earnings\n"
            "• /help - Show all commands",
            parse_mode='Markdown',
            reply_markup=InlineKeyboardMarkup(create_main_menu_buttons())
        )

def main():
    """Start the bot"""
    print(f"\n🔧 Initializing bot...")
    
    # Create application
    application = Application.builder().token(BOT_TOKEN).build()
    
    # Add command handlers
    application.add_handler(CommandHandler("start", start))
    application.add_handler(CommandHandler("help", help_command))
    application.add_handler(CommandHandler("balance", balance_cmd))
    application.add_handler(CommandHandler("deposit", deposit_cmd))
    application.add_handler(CommandHandler("profile", profile_cmd))
    application.add_handler(CommandHandler("invite", invite_cmd))
    application.add_handler(CommandHandler("commission", commission_cmd))
    application.add_handler(CommandHandler("register", register_cmd))
    
    # Handle /deposit [amount]
    application.add_handler(CommandHandler("deposit", deposit_amount))
    
    # Welcome new members
    application.add_handler(MessageHandler(
        filters.StatusUpdate.NEW_CHAT_MEMBERS,
        welcome_new_member
    ))
    
    # Button callbacks
    application.add_handler(CallbackQueryHandler(button_handler))
    
    print("✅ Bot setup complete")
    print("🟢 Bot is running... Press Ctrl+C to stop\n")
    
    # Start polling
    try:
        application.run_polling(allowed_updates=Update.ALL_TYPES)
    except Exception as e:
        print(f"❌ Error: {e}")
        print("\n💡 Try stopping all Python processes first:")
        print("Open PowerShell and run: taskkill /f /im python.exe")

if __name__ == '__main__':
    main()