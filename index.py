import discord
import logging
import config
from discord.ext import commands
from handlers import handle_message, DEBUG
from database import init_database

# Configure logging
logger = logging.getLogger("STFUBot")
# Set to DEBUG if debug mode is enabled
logger.setLevel(logging.DEBUG if DEBUG else logging.INFO)

# Create formatters and handlers
formatter = logging.Formatter(
    '%(asctime)s - %(levelname)s - %(message)s',
    datefmt='%Y-%m-%d %H:%M:%S'
)

# Console handler
console_handler = logging.StreamHandler()
console_handler.setLevel(logging.DEBUG if DEBUG else logging.INFO)
console_handler.setFormatter(formatter)

# File handler (with UTF-8 encoding for emoji support)
BOT_LOG_FILE = config.BOT_LOG_FILE if hasattr(config, 'BOT_LOG_FILE') else 'bot.log'
file_handler = logging.FileHandler(BOT_LOG_FILE, encoding='utf-8')
file_handler.setLevel(logging.DEBUG if DEBUG else logging.INFO)
file_handler.setFormatter(formatter)

logger.addHandler(console_handler)
logger.addHandler(file_handler)

# Set up intents
intents = discord.Intents.default()
intents.message_content = True

# Create bot without prefix (using app_commands/slash commands)
bot = commands.Bot(command_prefix=None, intents=intents)


@bot.event
async def on_ready() -> None:
    """Bot is ready and connected to Discord"""
    logger.info(f"Successfully logged in as {bot.user}")
    logger.info(f"Bot is ready to receive messages")
    # Load cogs
    await bot.load_extension("commands")
    # Sync slash commands
    try:
        # Check if we have a testing guild ID configured
        testing_guild_id = getattr(config, 'TESTING_GUILD_ID', None)
        
        if testing_guild_id:
            # Sync to specific guild (instant for testing)
            guild = discord.Object(id=testing_guild_id)
            synced = await bot.tree.sync(guild=guild)
            logger.info(f"Synced {len(synced)} command(s) to testing guild {testing_guild_id}")
        else:
            # Sync globally (can take up to 1 hour to propagate)
            synced = await bot.tree.sync()
            logger.info(f"Synced {len(synced)} command(s) globally with Discord")
            logger.warning(f"Global command sync can take up to 1 hour to propagate. Set TESTING_GUILD_ID in config.py for instant syncing during development.")
    except Exception as e:
        logger.error(f"Failed to sync commands: {e}")


@bot.event
async def on_message(message: discord.Message) -> None:
    """Handle incoming messages"""
    # Ignore messages from the bot itself
    if message.author == bot.user:
        return
    
    # Process message through handlers (filter checking)
    await handle_message(message)


@bot.event
async def on_message_edit(before: discord.Message, after: discord.Message) -> None:
    """Handle edited messages"""
    # Ignore edits made by the bot itself
    if after.author == bot.user:
        return
    
    # Process the edited message through handlers
    await handle_message(after)


if __name__ == "__main__":
    # Initialize database
    init_database()
    
    # Run the bot
    bot.run(config.CLIENT_TOKEN)