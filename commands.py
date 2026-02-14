import logging
import discord
import config
from discord.ext import commands
from discord import app_commands
from database import add_filter_word, remove_filter_word, get_filter_words

logger = logging.getLogger("STFUBot")


class FilterCommands(commands.Cog):
    """Commands for managing server word filters"""

    filter = app_commands.Group(name="filter", description="Manage server filter words")

    def __init__(self, bot: commands.Bot) -> None:
        self.bot = bot

    @filter.command(name="add", description="Add a word to the filter")
    @app_commands.checks.has_permissions(manage_messages=True)
    async def add(self, interaction: discord.Interaction, word: str) -> None:
        """Add a word to the server's filter list"""
        if not interaction.guild:
            await interaction.response.send_message("This command can only be used in a server.", ephemeral=True)
            return

        word = word.strip()
        if add_filter_word(interaction.guild.id, word):
            await interaction.response.send_message(f"✓ Added **{word}** to the filter list.")
            logger.info(f"[COMMAND] {interaction.user} added '{word}' to server {interaction.guild.name} ({interaction.guild.id})")
        else:
            await interaction.response.send_message(f"✗ **{word}** is already in the filter list.", ephemeral=True)

    @filter.command(name="remove", description="Remove a word from the filter")
    @app_commands.checks.has_permissions(manage_messages=True)
    async def remove(self, interaction: discord.Interaction, word: str) -> None:
        """Remove a word from the server's filter list"""
        if not interaction.guild:
            await interaction.response.send_message("This command can only be used in a server.", ephemeral=True)
            return

        word = word.strip()
        if remove_filter_word(interaction.guild.id, word):
            await interaction.response.send_message(f"✓ Removed **{word}** from the filter list.")
            logger.info(f"[COMMAND] {interaction.user} removed '{word}' from server {interaction.guild.name} ({interaction.guild.id})")
        else:
            await interaction.response.send_message(f"✗ **{word}** is not in the filter list.", ephemeral=True)

    @filter.command(name="list", description="List all filtered words for this server")
    @app_commands.checks.has_permissions(manage_messages=True)
    async def list(self, interaction: discord.Interaction) -> None:
        """List all filtered words for the server"""
        if not interaction.guild:
            await interaction.response.send_message("This command can only be used in a server.", ephemeral=True)
            return

        words = get_filter_words(interaction.guild.id)
        if not words:
            await interaction.response.send_message("No words are currently filtered in this server.", ephemeral=True)
        else:
            words_str = '\n'.join(f"• {w}" for w in words)
            embed = discord.Embed(
                title="Filtered Words",
                description=f"Words filtered in {interaction.guild.name}:",
                color=discord.Color.blurple()
            )
            embed.add_field(name=f"Total: {len(words)}", value=words_str, inline=False)
            await interaction.response.send_message(embed=embed)
            logger.info(f"[COMMAND] {interaction.user} listed filter words for server {interaction.guild.name} ({interaction.guild.id})")

    @filter.command(name="help", description="Show help for the filter commands")
    @app_commands.checks.has_permissions(manage_messages=True)
    async def help(self, interaction: discord.Interaction) -> None:
        """Show descriptions for the filter commands"""
        embed = discord.Embed(
            title="Filter Commands",
            description="Manage your server's filtered words (requires Manage Messages)",
            color=discord.Color.blurple()
        )
        embed.add_field(name="/filter add <word>", value="Add a word to the filter", inline=False)
        embed.add_field(name="/filter remove <word>", value="Remove a word from the filter", inline=False)
        embed.add_field(name="/filter list", value="List filtered words for this server", inline=False)
        await interaction.response.send_message(embed=embed, ephemeral=True)


async def setup(bot: commands.Bot) -> None:
    """Load the FilterCommands cog"""
    await bot.add_cog(FilterCommands(bot))
    # Ensure the cog instance's group is actually added to the bot.tree. Adding it
    # with a guild when TESTING_GUILD_ID is set ensures an instant guild-scoped
    # registration which is what `bot.tree.sync(guild=...)` will pick up.
    cog = bot.get_cog("FilterCommands")
    if cog is not None:
        testing_guild_id = getattr(config, 'TESTING_GUILD_ID', None)
        # Helper to check whether a command with the same name already exists
        def _is_registered(name: str, guild: discord.Object | None = None) -> bool:
            try:
                existing = bot.tree.get_commands(guild=guild) if guild is not None else bot.tree.get_commands()
            except TypeError:
                existing = bot.tree.get_commands()
            return any(c.name == name for c in existing)

        try:
            if testing_guild_id:
                guild = discord.Object(id=testing_guild_id)
                if not _is_registered('filter', guild=guild):
                    bot.tree.add_command(cog.filter, guild=guild)
                else:
                    logger.debug("'/filter' already registered for testing guild; skipping add_command")
            else:
                if not _is_registered('filter'):
                    bot.tree.add_command(cog.filter)
                else:
                    logger.debug("'/filter' already registered globally; skipping add_command")
        except app_commands.CommandAlreadyRegistered:
            logger.debug("Attempted to add '/filter' but it was already registered (race or reload); ignoring")

    logger.info(f"Registered slash commands: {[cmd.name for cmd in bot.tree.get_commands()]}")
    logger.info("Loaded FilterCommands cog and registered slash commands")
