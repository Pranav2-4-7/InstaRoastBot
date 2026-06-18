"""Database Manager for Project Roaster - SQLite chat history and processing state management."""

import sqlite3
import time
from typing import List, Optional
import logging

logger = logging.getLogger(__name__)


class ChatMessage:
    """Data model for chat messages stored in database."""
    
    def __init__(self, message_id: str, thread_id: str, sender_username: str, 
                 message_text: str, role: str, timestamp: float):
        """Initialize ChatMessage."""
        self.message_id = message_id
        self.thread_id = thread_id
        self.sender_username = sender_username
        self.message_text = message_text
        self.role = role
        self.timestamp = timestamp
    
    def __repr__(self):
        return f"ChatMessage(id={self.message_id}, thread={self.thread_id}, role={self.role}, ts={self.timestamp})"


class DatabaseManager:
    """Manages SQLite persistence for chat history and message processing state."""
    
    def __init__(self, db_path: str = "roaster.db"):
        """Initialize SQLite database connection and create tables if needed.
        
        Args:
            db_path: Path to SQLite database file
        """
        self.db_path = db_path
        self.connection = None
        self._init_connection()
        self.init_database()
    
    def _init_connection(self):
        """Initialize database connection."""
        try:
            self.connection = sqlite3.connect(self.db_path, check_same_thread=False)
            self.connection.row_factory = sqlite3.Row
            logger.info(f"Database connection established: {self.db_path}")
        except sqlite3.Error as e:
            logger.error(f"Database connection failed: {e}")
            raise
    
    def init_database(self):
        """Create required tables if they don't exist."""
        try:
            cursor = self.connection.cursor()
            
            # Create chat_history table
            cursor.execute('''
                CREATE TABLE IF NOT EXISTS chat_history (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    thread_id TEXT NOT NULL,
                    sender_username TEXT NOT NULL,
                    message_text TEXT NOT NULL,
                    role TEXT NOT NULL CHECK(role IN ('user', 'model')),
                    timestamp REAL NOT NULL
                )
            ''')
            
            # Create indexes for efficient queries
            cursor.execute('''
                CREATE INDEX IF NOT EXISTS idx_thread_id ON chat_history(thread_id)
            ''')
            
            cursor.execute('''
                CREATE INDEX IF NOT EXISTS idx_timestamp ON chat_history(timestamp)
            ''')
            
            # Create processed_messages table
            cursor.execute('''
                CREATE TABLE IF NOT EXISTS processed_messages (
                    thread_id TEXT PRIMARY KEY,
                    last_message_id TEXT NOT NULL,
                    last_processed_timestamp REAL NOT NULL,
                    updated_at REAL NOT NULL
                )
            ''')
            
            self.connection.commit()
            logger.info("Database schema initialized successfully")
        except sqlite3.Error as e:
            logger.error(f"Database initialization failed: {e}")
            raise
    
    def store_message(self, thread_id: str, sender_username: str, message_text: str, 
                      role: str, timestamp: float) -> bool:
        """Store new message in chat_history table.
        
        Args:
            thread_id: Unique conversation thread ID
            sender_username: Username of message sender
            message_text: Full message content
            role: Either 'user' or 'model'
            timestamp: Unix timestamp of message
            
        Returns:
            True if successful, False otherwise
        """
        try:
            # Validate role
            if role not in ('user', 'model'):
                logger.error(f"Invalid role: {role}. Must be 'user' or 'model'")
                return False
            
            # Validate non-null fields
            if not all([thread_id, sender_username, message_text, role]):
                logger.error("All fields (thread_id, sender_username, message_text, role) must be non-null")
                return False
            
            cursor = self.connection.cursor()
            cursor.execute('''
                INSERT INTO chat_history (thread_id, sender_username, message_text, role, timestamp)
                VALUES (?, ?, ?, ?, ?)
            ''', (thread_id, sender_username, message_text, role, timestamp))
            
            self.connection.commit()
            logger.debug(f"Message stored: thread={thread_id}, role={role}, sender={sender_username}")
            return True
        except sqlite3.Error as e:
            logger.error(f"Failed to store message: {e}")
            return False
    
    def get_chat_history(self, thread_id: str, limit: int = 10) -> List[ChatMessage]:
        """Retrieve conversation history for specific thread.
        
        Args:
            thread_id: Unique conversation thread ID
            limit: Maximum number of messages to return (default 10)
            
        Returns:
            List of ChatMessage objects ordered chronologically (oldest first)
        """
        try:
            # Enforce maximum limit of 10
            limit = min(limit, 10)
            
            cursor = self.connection.cursor()
            # Get most recent messages first (DESC), then reverse to chronological for context
            cursor.execute('''
                SELECT id, thread_id, sender_username, message_text, role, timestamp
                FROM (
                    SELECT id, thread_id, sender_username, message_text, role, timestamp
                    FROM chat_history
                    WHERE thread_id = ?
                    ORDER BY timestamp DESC
                    LIMIT ?
                )
                ORDER BY timestamp ASC
            ''', (thread_id, limit))
            
            rows = cursor.fetchall()
            messages = [
                ChatMessage(
                    message_id=str(row['id']),
                    thread_id=row['thread_id'],
                    sender_username=row['sender_username'],
                    message_text=row['message_text'],
                    role=row['role'],
                    timestamp=row['timestamp']
                )
                for row in rows
            ]
            
            logger.debug(f"Retrieved {len(messages)} messages for thread {thread_id}")
            return messages
        except sqlite3.Error as e:
            logger.error(f"Failed to get chat history for thread {thread_id}: {e}")
            return []
    
    def store_response(self, thread_id: str, message_text: str, timestamp: float) -> bool:
        """Store AI-generated response in chat_history.
        
        Args:
            thread_id: Unique conversation thread ID
            message_text: AI response content
            timestamp: Unix timestamp of response
            
        Returns:
            True if successful, False otherwise
        """
        try:
            return self.store_message(thread_id, "bot", message_text, "model", timestamp)
        except Exception as e:
            logger.error(f"Failed to store response: {e}")
            return False
    
    def mark_processed(self, thread_id: str, last_message_id: str) -> bool:
        """Update processed_messages table to track handled messages.
        
        Args:
            thread_id: Unique conversation thread ID
            last_message_id: ID of last processed message
            
        Returns:
            True if successful, False otherwise
        """
        try:
            cursor = self.connection.cursor()
            now = time.time()
            
            cursor.execute('''
                INSERT INTO processed_messages (thread_id, last_message_id, last_processed_timestamp, updated_at)
                VALUES (?, ?, ?, ?)
                ON CONFLICT(thread_id) DO UPDATE SET
                    last_message_id = ?,
                    last_processed_timestamp = ?,
                    updated_at = ?
            ''', (thread_id, last_message_id, now, now, last_message_id, now, now))
            
            self.connection.commit()
            logger.debug(f"Message marked as processed: thread={thread_id}, message_id={last_message_id}")
            return True
        except sqlite3.Error as e:
            logger.error(f"Failed to mark message as processed: {e}")
            return False
    
    def is_processed(self, thread_id: str, message_id: str) -> bool:
        """Check if message has already been processed.
        
        Args:
            thread_id: Unique conversation thread ID
            message_id: ID of message to check
            
        Returns:
            True if already processed, False otherwise
        """
        try:
            cursor = self.connection.cursor()
            cursor.execute('''
                SELECT last_message_id FROM processed_messages WHERE thread_id = ?
            ''', (thread_id,))
            
            row = cursor.fetchone()
            if row:
                return str(row['last_message_id']) == str(message_id)
            return False
        except sqlite3.Error as e:
            logger.error(f"Failed to check if message processed: {e}")
            return False
    
    def get_last_processed_timestamp(self, thread_id: str) -> float:
        """Get the last processed timestamp for a thread.
        
        Args:
            thread_id: Unique conversation thread ID
            
        Returns:
            Unix timestamp of last processed message, or 0 if none
        """
        try:
            cursor = self.connection.cursor()
            cursor.execute('''
                SELECT last_processed_timestamp FROM processed_messages WHERE thread_id = ?
            ''', (thread_id,))
            
            row = cursor.fetchone()
            if row:
                return float(row['last_processed_timestamp'])
            return 0.0
        except sqlite3.Error as e:
            logger.error(f"Failed to get last processed timestamp: {e}")
            return 0.0
    
    def close(self):
        """Close database connection."""
        if self.connection:
            self.connection.close()
            logger.info("Database connection closed")
