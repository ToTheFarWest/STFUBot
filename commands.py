import logging
import discord
from discord.ext import commands
from discord import app_commands
from database import add_filter_word, remove_filter_word, get_filter_words

logger = logging.getLogger("STFUBot")


class FilterCommands(commands.Cog):
    """Commands for managing server word filters"""
    
    def __init__(self, bot: commands.Bot) -> None:
        self.bot = bot
    
    @app_commands.command(name="filter_add", description="Add a word to the filter")
    @app_commands.checks.has_permissions(manage_messages=True)
    async def filter_add(self, interaction: discord.Interaction, word: str) -> None:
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
    
    @app_commands.command(name="filter_remove", description="Remove a word from the filter")
    @app_commands.checks.has_permissions(manage_messages=True)
    async def filter_remove(self, interaction: discord.Interaction, word: str) -> None:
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
    
    @app_commands.command(name="filter_list", description="List all filtered words for this server")
    @app_commands.checks.has_permissions(manage_messages=True)
    async def filter_list(self, interaction: discord.Interaction) -> None:
        """List all filtered words for the server"""
        if not interaction.guild:
            await interaction.response.send_message("This command can only be used in a server.", ephemeral=True)
            return
        
        words = get_filter_words(interaction.guild.id)
        if not words:
            await interaction.response.send_message("No words are currently filtered in this server.", ephemeral=True)
        else:
            words_str = '\n'.join(f"• {word}" for word in words)
            embed = discord.Embed(
                title="Filtered Words",
                description=f"Words censored in {interaction.guild.name}:",
                color=discord.Color.blurple()
            )
            embed.add_field(name=f"Total: {len(words)}", value=words_str, inline=False)
            await interaction.response.send_message(embed=embed)
            logger.info(f"[COMMAND] {interaction.user} listed filter words for server {interaction.guild.name} ({interaction.guild.id})")


async def setup(bot: commands.Bot) -> None:
    """Load the FilterCommands cog"""
    await bot.add_cog(FilterCommands(bot))
