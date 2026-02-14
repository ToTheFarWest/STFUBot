# STFUBot

A Discord moderation bot that removes messages containing censored words. Features per-server filtered word lists stored in SQLite and management via slash commands.

The publicly hosted version of this bot can be added using [this link](https://discord.com/oauth2/authorize?client_id=1472165749601599592&permissions=2147493888&integration_type=0&scope=bot)

## Requirements

- Python 3.10+
- Install dependencies:

```bash
python -m venv .venv
.venv\Scripts\activate       # Windows
pip install -r requirements.txt
```

## Configuration

1. Copy `config.example.py` to `config.py`.
2. Edit `config.py`:
   - `CLIENT_TOKEN` — Bot token from the Discord Developer Portal (string).
   - `DEBUG_MODE` — `True` enables debug logging (embed inspection).
   - `BOT_LOG_FILE` — Path to the UTF-8 encoded log file (default `bot.log`).
   - `TESTING_GUILD_ID` — Optional integer guild ID for instant slash command syncing during development. If `None`, commands sync globally (may take up to 1 hour to appear).

Example `config.py` snippet:

```python
CLIENT_TOKEN = "your_bot_token_here"
DEBUG_MODE = False
BOT_LOG_FILE = 'bot.log'
TESTING_GUILD_ID = 123456789012345678  # or None
```

## Intents & Permissions

- Enable the **Message Content Intent** in the Discord Developer Portal if you want the bot to read message text.
- When inviting the bot, include the `applications.commands` scope. Recommended permission: `Manage Messages` (allows deletion).

## Commands (Slash Commands)

All management commands require the **Manage Messages** permission.

- `/filter_add <word>` — Add a word to the server's filter.
- `/filter_remove <word>` — Remove a word from the server's filter.
- `/filter_list` — List filtered words for the server.

Commands are synced automatically on startup. For instant syncing during development, set `TESTING_GUILD_ID` in `config.py`.

## Running

```bash
python index.py
```

Logs appear in console and the file specified by `BOT_LOG_FILE`.

## Troubleshooting

- If slash commands don't appear, confirm `TESTING_GUILD_ID` (dev) or wait up to 1 hour for global sync.
- Set `DEBUG_MODE = True` to log embed fields and help troubleshoot filtering.
- Ensure the bot has `applications.commands` and the required permissions.
