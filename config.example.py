# Discord bot token - get this from https://discord.com/developers/applications
# Replace the string value below with your bot token from the Developer Portal
CLIENT_TOKEN = "your_bot_token_here"

# When True, enables more verbose debug logging (embed inspection, debug messages)
DEBUG_MODE = False

# Path to the UTF-8 encoded log file (console always outputs as well)
BOT_LOG_FILE = 'bot.log'

# Optional: Set to an integer guild (server) ID to sync slash commands to that
# guild instantly during development. If left as None, commands are synced
# globally (may take up to 1 hour to appear).
# Example: TESTING_GUILD_ID = 123456789012345678
TESTING_GUILD_ID = None