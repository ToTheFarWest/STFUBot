import sqlite3
import logging
from typing import List

logger = logging.getLogger("STFUBot")

DATABASE_FILE = "filter_words.db"


def init_database() -> None:
    """Initialize the database and create tables if they don't exist"""
    conn = sqlite3.connect(DATABASE_FILE)
    cursor = conn.cursor()
    
    # Create table for server-specific filter words
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS server_filters (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            guild_id INTEGER NOT NULL,
            word TEXT NOT NULL,
            added_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            UNIQUE(guild_id, word)
        )
    """)
    
    conn.commit()
    conn.close()
    logger.info("[DATABASE] Initialized filter words database")


def add_filter_word(guild_id: int, word: str) -> bool:
    """
    Add a word to a server's filter list.
    
    Args:
        guild_id: Discord server ID
        word: Word to filter
        
    Returns:
        True if added successfully, False if already exists
    """
    try:
        conn = sqlite3.connect(DATABASE_FILE)
        cursor = conn.cursor()
        cursor.execute(
            "INSERT INTO server_filters (guild_id, word) VALUES (?, ?)",
            (guild_id, word)
        )
        conn.commit()
        conn.close()
        logger.info(f"[DATABASE] Added filter word '{word}' to server {guild_id}")
        return True
    except sqlite3.IntegrityError:
        logger.warning(f"[DATABASE] Word '{word}' already exists in server {guild_id}")
        return False


def remove_filter_word(guild_id: int, word: str) -> bool:
    """
    Remove a word from a server's filter list.
    
    Args:
        guild_id: Discord server ID
        word: Word to remove
        
    Returns:
        True if removed successfully, False if word didn't exist
    """
    conn = sqlite3.connect(DATABASE_FILE)
    cursor = conn.cursor()
    cursor.execute(
        "DELETE FROM server_filters WHERE guild_id = ? AND word = ?",
        (guild_id, word)
    )
    deleted = cursor.rowcount > 0
    conn.commit()
    conn.close()
    
    if deleted:
        logger.info(f"[DATABASE] Removed filter word '{word}' from server {guild_id}")
    else:
        logger.warning(f"[DATABASE] Word '{word}' not found in server {guild_id}")
    
    return deleted


def get_filter_words(guild_id: int) -> List[str]:
    """
    Get all filter words for a specific server.
    
    Args:
        guild_id: Discord server ID
        
    Returns:
        List of filtered words for the server
    """
    conn = sqlite3.connect(DATABASE_FILE)
    cursor = conn.cursor()
    cursor.execute(
        "SELECT word FROM server_filters WHERE guild_id = ? ORDER BY word",
        (guild_id,)
    )
    words = [row[0] for row in cursor.fetchall()]
    conn.close()
    return words


def word_exists_in_server(guild_id: int, word: str) -> bool:
    """
    Check if a word exists in a server's filter list.
    
    Args:
        guild_id: Discord server ID
        word: Word to check
        
    Returns:
        True if word exists in server's filter list
    """
    conn = sqlite3.connect(DATABASE_FILE)
    cursor = conn.cursor()
    cursor.execute(
        "SELECT 1 FROM server_filters WHERE guild_id = ? AND word = ?",
        (guild_id, word)
    )
    exists = cursor.fetchone() is not None
    conn.close()
    return exists
