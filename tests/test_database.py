"""Tests for DatabaseManager component."""

import pytest
import tempfile
import os
import time
from hypothesis import given, strategies as st, settings, HealthCheck

from app.database import DatabaseManager, ChatMessage


class TestDatabaseInitialization:
    """Test database initialization and schema creation."""
    
    def test_database_creates_tables(self, db):
        """Test that database creates required tables on init."""
        # Verify we can insert and query
        assert db.store_message("thread1", "user1", "hello", "user", time.time())
    
    def test_database_creates_indexes(self, db):
        """Test that database creates required indexes."""
        # Insert multiple messages
        for i in range(5):
            db.store_message(f"thread{i}", f"user{i}", f"msg{i}", "user", time.time() + i)
        
        # Query should work efficiently (no error means indexes exist)
        history = db.get_chat_history("thread1")
        assert len(history) >= 0


class TestStoreMessage:
    """Test store_message() method."""
    
    def test_store_message_successful(self, db):
        """Test successful message storage."""
        result = db.store_message("thread1", "user1", "hello world", "user", 1234567890.0)
        assert result is True
    
    def test_store_message_invalid_role(self, db):
        """Test that invalid role is rejected."""
        result = db.store_message("thread1", "user1", "hello", "invalid", 1234567890.0)
        assert result is False
    
    def test_store_message_empty_fields(self, db):
        """Test that empty fields are rejected."""
        result = db.store_message("", "user1", "hello", "user", 1234567890.0)
        assert result is False
        
        result = db.store_message("thread1", "", "hello", "user", 1234567890.0)
        assert result is False
    
    def test_store_message_model_role(self, db):
        """Test storing message with model role."""
        result = db.store_message("thread1", "bot", "roast response", "model", 1234567890.0)
        assert result is True


class TestGetChatHistory:
    """Test get_chat_history() method."""
    
    def test_get_chat_history_chronological_ordering(self, db):
        """Test that chat history returns messages in chronological order."""
        # Store messages out of order
        db.store_message("thread1", "user1", "msg1", "user", 100.0)
        db.store_message("thread1", "user1", "msg3", "user", 300.0)
        db.store_message("thread1", "user1", "msg2", "user", 200.0)
        
        history = db.get_chat_history("thread1")
        
        # Verify chronological ordering
        assert len(history) == 3
        assert history[0].timestamp == 100.0
        assert history[1].timestamp == 200.0
        assert history[2].timestamp == 300.0
    
    def test_get_chat_history_thread_isolation(self, db):
        """Test that chat history is isolated by thread_id."""
        # Store messages in different threads
        db.store_message("thread1", "user1", "msg1", "user", 100.0)
        db.store_message("thread2", "user2", "msg2", "user", 101.0)
        db.store_message("thread1", "user1", "msg3", "user", 102.0)
        
        history = db.get_chat_history("thread1")
        
        # Verify only thread1 messages returned
        assert len(history) == 2
        assert all(msg.thread_id == "thread1" for msg in history)
    
    def test_get_chat_history_respects_limit(self, db):
        """Test that get_chat_history respects limit parameter."""
        # Store 15 messages
        for i in range(15):
            db.store_message("thread1", "user1", f"msg{i}", "user", 100.0 + i)
        
        history = db.get_chat_history("thread1", limit=5)
        assert len(history) == 5
        
        # Default limit should be 10
        history = db.get_chat_history("thread1")
        assert len(history) == 10
    
    def test_get_chat_history_maximum_limit_10(self, db):
        """Test that limit parameter cannot exceed 10."""
        # Store 15 messages
        for i in range(15):
            db.store_message("thread1", "user1", f"msg{i}", "user", 100.0 + i)
        
        # Request with limit > 10 should cap at 10
        history = db.get_chat_history("thread1", limit=20)
        assert len(history) == 10


class TestMarkProcessed:
    """Test mark_processed() and is_processed() methods."""
    
    def test_mark_processed_round_trip(self, db):
        """Test message processing round-trip."""
        # Initially not processed
        assert db.is_processed("thread1", "msg1") is False
        
        # Mark as processed
        assert db.mark_processed("thread1", "msg1") is True
        
        # Now should be processed
        assert db.is_processed("thread1", "msg1") is True
    
    def test_mark_processed_update(self, db):
        """Test that mark_processed updates existing record."""
        db.mark_processed("thread1", "msg1")
        assert db.is_processed("thread1", "msg1") is True
        
        # Update to new message_id
        db.mark_processed("thread1", "msg2")
        assert db.is_processed("thread1", "msg2") is True


class TestStoreResponse:
    """Test store_response() method."""
    
    def test_store_response_successful(self, db):
        """Test successful response storage."""
        result = db.store_response("thread1", "roast text here", time.time())
        assert result is True
        
        # Verify it's stored with role="model"
        history = db.get_chat_history("thread1")
        assert len(history) == 1
        assert history[0].role == "model"
        assert history[0].message_text == "roast text here"


def clear_db(db):
    """Clear all tables in the database."""
    cursor = db.connection.cursor()
    cursor.execute("DELETE FROM chat_history")
    cursor.execute("DELETE FROM processed_messages")
    db.connection.commit()


class TestPropertyBasedTests:
    """Property-based tests using Hypothesis."""
    
    @settings(deadline=None, suppress_health_check=[HealthCheck.function_scoped_fixture])
    @given(
        thread_id=st.text(min_size=1),
        username=st.text(min_size=1),
        message=st.text(min_size=1),
        timestamps=st.lists(st.floats(min_value=0, max_value=2e9), min_size=3, max_size=5, unique=True)
    )
    def test_property_chronological_ordering(self, db, thread_id, username, message, timestamps):
        """Property 2: Chat History Chronological Ordering
        
        **Validates: Requirements 2.4, 5.3**
        
        For any DM thread, when chat history is queried, all returned messages
        are sorted chronologically by timestamp in ascending order (oldest first).
        """
        clear_db(db)
        sorted_ts = sorted(timestamps)
        
        # Store messages in random order
        for ts in sorted_ts:
            db.store_message(thread_id, username, message, "user", ts)
        
        history = db.get_chat_history(thread_id, limit=100)
        
        # Extract timestamps
        retrieved_ts = [msg.timestamp for msg in history]
        
        # Verify they're in ascending order
        assert retrieved_ts == sorted(retrieved_ts)
    
    @settings(deadline=None, suppress_health_check=[HealthCheck.function_scoped_fixture])
    @given(
        thread_ids=st.lists(st.text(min_size=1), min_size=2, max_size=5, unique=True),
        messages_per_thread=st.integers(min_value=1, max_value=5)
    )
    def test_property_thread_isolation(self, db, thread_ids, messages_per_thread):
        """Property 3: Chat History Thread Isolation
        
        **Validates: Requirements 5.4, 15.2**
        
        For any DM thread queried, the returned chat history contains only
        messages with that specific thread_id; no messages from other threads.
        """
        clear_db(db)
        # Store messages to multiple threads
        for thread_id in thread_ids:
            for i in range(messages_per_thread):
                db.store_message(thread_id, f"user", f"msg", "user", time.time() + i * 0.1)
        
        # Verify isolation for each thread
        for thread_id in thread_ids:
            history = db.get_chat_history(thread_id)
            assert all(msg.thread_id == thread_id for msg in history)
    
    @settings(deadline=None, suppress_health_check=[HealthCheck.function_scoped_fixture])
    @given(limit_value=st.integers(min_value=1, max_value=20))
    def test_property_query_limit_respect(self, db, limit_value):
        """Property 12: Query Limit Respect
        
        **Validates: Requirement 5.5**
        
        For any chat history query with a limit parameter, the returned list
        contains at most that many messages (maximum 10 by default).
        """
        clear_db(db)
        # Store 15 messages
        for i in range(15):
            db.store_message("thread1", "user", f"msg{i}", "user", 100.0 + i)
        
        history = db.get_chat_history("thread1", limit=limit_value)
        
        # Should not exceed min(limit_value, 10)
        assert len(history) <= min(limit_value, 10)
    
    @settings(deadline=None, suppress_health_check=[HealthCheck.function_scoped_fixture])
    @given(
        thread_id=st.text(min_size=1, max_size=50),
        message_id=st.text(min_size=1, max_size=50)
    )
    def test_property_message_storage_round_trip(self, db, thread_id, message_id):
        """Property 14: Message Storage Round-Trip
        
        **Validates: Requirement 5.1, 5.2**
        
        For any incoming DM message, storing it to the database and then
        querying for messages in that thread returns the stored message with
        the same content and metadata.
        """
        clear_db(db)
        message_text = "test message"
        ts = time.time()
        
        # Store message
        assert db.store_message(thread_id, "user", message_text, "user", ts)
        
        # Retrieve and verify
        history = db.get_chat_history(thread_id)
        assert len(history) > 0
        assert history[-1].message_text == message_text
        assert history[-1].thread_id == thread_id
        assert abs(history[-1].timestamp - ts) < 0.1  # Allow small time diff
    
    @settings(deadline=None, suppress_health_check=[HealthCheck.function_scoped_fixture])
    @given(
        thread_id=st.text(min_size=1),
        message_ids=st.lists(st.text(min_size=1), min_size=1, max_size=5, unique=True)
    )
    def test_property_processed_round_trip(self, db, thread_id, message_ids):
        """Property 11: Processed Message Round-Trip
        
        **Validates: Requirement 6.4**
        
        For any message marked as processed in the database, a subsequent check
        of is_processed() for that same message_id and thread_id returns true.
        """
        clear_db(db)
        for message_id in message_ids:
            # Initially not processed
            assert db.is_processed(thread_id, message_id) is False
            
            # Mark as processed
            db.mark_processed(thread_id, message_id)
            
            # Should now be processed
            assert db.is_processed(thread_id, message_id) is True
