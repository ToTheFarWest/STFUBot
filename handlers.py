import discord
import logging
import re
import config
from database import get_filter_words

# Use root logger to access handlers configured in index.py
logger = logging.getLogger("STFUBot")

# DEBUG MODE - Set to True to enable debug logging
DEBUG = config.DEBUG_MODE if hasattr(config, 'DEBUG_MODE') else False


def contains_filtered_word(text: str, guild_id: int) -> bool:
    """
    Check if the text contains any filtered words for a specific server using regex.
    
    Args:
        text: The text to check
        guild_id: Discord server ID to get filtered words for
        
    Returns:
        True if a filtered word is found, False otherwise
    """
    filtered_words = get_filter_words(guild_id)
    for word in filtered_words:
        # Use word boundaries to match whole words only (case-insensitive)
        pattern = r'\b' + re.escape(word) + r'\b'
        if re.search(pattern, text, re.IGNORECASE):
            return True
    return False


def check_message_for_filtered_words(message: discord.Message) -> bool:
    """
    Check if a message contains filtered words in its content or embeds.
    Uses the filter list specific to the server the message was sent in.
    
    Args:
        message: The discord.Message object to check
        
    Returns:
        True if filtered words are found, False otherwise
    """
    # Only filter messages in servers, not DMs
    if not message.guild:
        return False
    
    # Check message content
    if contains_filtered_word(message.content, message.guild.id):
        return True
    
    # Check embeds (links, rich embeds, etc.)
    for idx, embed in enumerate(message.embeds):
        if DEBUG:
            logger.debug(f"[DEBUG] Checking embed {idx}")
            logger.debug(f"[DEBUG] Embed type: {embed.type}")
            logger.debug(f"[DEBUG] Embed title: {embed.title}")
            logger.debug(f"[DEBUG] Embed description: {embed.description}")
            logger.debug(f"[DEBUG] Embed url: {embed.url}")
            logger.debug(f"[DEBUG] Embed author: {embed.author}")
            logger.debug(f"[DEBUG] Embed fields count: {len(embed.fields) if embed.fields else 0}")
            if embed.fields:
                for field_idx, field in enumerate(embed.fields):
                    logger.debug(f"[DEBUG]   Field {field_idx}: name='{field.name}', value='{field.value}'")
        
        # Check embed title
        if embed.title and contains_filtered_word(embed.title, message.guild.id):
            return True
        # Check embed description
        if embed.description and contains_filtered_word(embed.description, message.guild.id):
            return True
        # Check embed URL
        if embed.url and contains_filtered_word(embed.url, message.guild.id):
            return True
        # Check embed fields
        if embed.fields:
            for field in embed.fields:
                if contains_filtered_word(field.name, message.guild.id) or contains_filtered_word(field.value, message.guild.id):
                    return True
    
    return False


async def handle_message(message: discord.Message) -> None:
    """
    Main message handler. Checks for filtered words and deletes/logs if found.
    Checks both message content and embeds (links, rich embeds, etc.).
    
    Args:
        message: The discord.Message object to process
    """
    
    # Check if message contains filtered words in content or embeds
    if check_message_for_filtered_words(message):
        try:
            # Extract message details before deletion
            server_name = message.guild.name if message.guild else "Direct Message"
            channel_name = message.channel.name if hasattr(message.channel, 'name') else str(message.channel)
            author_name = f"{message.author.name}#{message.author.discriminator}"
            
            # Log the filtered message
            logger.info(
                f"[FILTERED] [{server_name} | #{channel_name}] {author_name}: {message.content}"
            )
            
            # Delete the message
            await message.delete()
            logger.info(f"[ACTION] Deleted message from {author_name}")
            
        except discord.Forbidden:
            logger.error(
                f"[ERROR] Insufficient permissions to delete message from {message.author}"
            )
        
        except discord.NotFound:
            logger.warning(
                f"[WARNING] Message already deleted: {message.id}"
            )

        except discord.HTTPException as e:
            logger.error(f"[ERROR] Failed to delete message: {e}")
