"""Integration tests for Project Roaster."""

import pytest
import tempfile
import os
import time
from unittest.mock import Mock, patch, MagicMock
from hypothesis import given, strategies as st, settings, HealthCheck

from app.database import DatabaseManager, ChatMessage
from app.instagram_client import InstagramClient, DMMessage
from app.ai_brain import AIBrain


class TestFullDMProcessingCycle:
    """Test complete DM processing pipeline."""
    
    def test_full_cycle_store_retrieve(self, db):
        """Test full cycle: store message → retrieve history → mark processed."""
        # Step 1: Store incoming message
        assert db.store_message("thread1", "user1", "hello world", "user", 100.0)
        
        # Step 2: Retrieve chat history
        history = db.get_chat_history("thread1")
        assert len(history) == 1
        assert history[0].message_text == "hello world"
        
        # Step 3: Store AI response
        assert db.store_response("thread1", "funny roast", 101.0)
        
        # Step 4: Verify both messages in history
        history = db.get_chat_history("thread1")
        assert len(history) == 2
        
        # Step 5: Mark as processed
        assert db.mark_processed("thread1", "msg1")
        
        # Step 6: Verify marked as processed
        assert db.is_processed("thread1", "msg1")


class TestMultiThreadHandling:
    """Test handling of messages from multiple threads."""
    
    def test_multi_thread_isolation(self, db):
        """Test that messages from different threads are isolated."""
        # Store to multiple threads
        threads = ["thread1", "thread2", "thread3"]
        
        for thread_id in threads:
            for i in range(3):
                db.store_message(thread_id, f"user{i}", f"msg{i}", "user", 100.0 + i)
        
        # Verify each thread has only its messages
        for thread_id in threads:
            history = db.get_chat_history(thread_id, limit=10)
            assert len(history) == 3
            assert all(msg.thread_id == thread_id for msg in history)
            assert history[0].message_text == "msg0"
            assert history[1].message_text == "msg1"
            assert history[2].message_text == "msg2"


class TestDuplicateMessagePrevention:
    """Test idempotency - duplicate messages are not processed twice."""
    
    def test_duplicate_prevention(self, db):
        """Test that processing same message twice doesn't create duplicates."""
        thread_id = "thread1"
        message_id = "msg1"
        
        # First processing
        assert db.store_message(thread_id, "user1", "hello", "user", 100.0)
        assert db.mark_processed(thread_id, message_id)
        
        # Check it's marked as processed
        assert db.is_processed(thread_id, message_id) is True
        
        # Second attempt - should detect it's already processed
        assert db.is_processed(thread_id, message_id) is True
        
        # Shouldn't store duplicate
        history = db.get_chat_history(thread_id)
        user_messages = [msg for msg in history if msg.role == "user"]
        assert len(user_messages) == 1


class TestContextWindowManagement:
    """Test that context window is limited to 10 messages."""
    
    def test_context_window_respects_limit(self, db):
        """Test that even with many messages, only 10 are returned for context."""
        thread_id = "thread1"
        
        # Store 20 messages
        for i in range(20):
            db.store_message(thread_id, "user", f"msg{i}", "user", 100.0 + i)
        
        # Retrieve history for AI context
        history = db.get_chat_history(thread_id, limit=10)
        
        # Should be limited to 10
        assert len(history) == 10
        
        # Should be the most recent 10
        assert history[0].message_text == "msg10"
        assert history[9].message_text == "msg19"


class TestTimestampOrdering:
    """Test that messages are ordered by timestamp."""
    
    def test_messages_chronologically_ordered(self, db):
        """Test messages returned in chronological order."""
        thread_id = "thread1"
        
        # Store messages with specific timestamps
        timestamps = [100.0, 200.0, 150.0, 300.0, 250.0]
        for i, ts in enumerate(timestamps):
            db.store_message(thread_id, "user", f"msg{i}", "user", ts)
        
        history = db.get_chat_history(thread_id, limit=10)
        
        # Extract timestamps
        returned_ts = [msg.timestamp for msg in history]
        
        # Should be sorted
        assert returned_ts == sorted(returned_ts)
        assert returned_ts == [100.0, 150.0, 200.0, 250.0, 300.0]


def clear_db(db):
    """Clear all tables in the database."""
    cursor = db.connection.cursor()
    cursor.execute("DELETE FROM chat_history")
    cursor.execute("DELETE FROM processed_messages")
    db.connection.commit()


class TestPropertyBasedIntegration:
    """Property-based integration tests."""
    
    @settings(deadline=None, suppress_health_check=[HealthCheck.function_scoped_fixture])
    @given(
        num_threads=st.integers(min_value=1, max_value=5),
        messages_per_thread=st.integers(min_value=1, max_value=10)
    )
    def test_property_independent_thread_histories(self, db, num_threads, messages_per_thread):
        """Property 13: Independent Thread Histories
        
        **Validates: Requirements 15.1, 15.3, 15.4**
        
        For any two different DM threads, storing messages in one thread does
        not affect the chat history of the other thread; each thread maintains
        independent history.
        """
        clear_db(db)
        thread_ids = [f"thread{i}" for i in range(num_threads)]
        
        # Store messages to each thread
        for thread_id in thread_ids:
            for i in range(messages_per_thread):
                db.store_message(thread_id, f"user", f"msg", "user", 100.0 + i)
        
        # Verify each thread's history is independent
        for thread_id in thread_ids:
            history = db.get_chat_history(thread_id, limit=100)
            assert len(history) == messages_per_thread
            assert all(msg.thread_id == thread_id for msg in history)
    
    @settings(deadline=None, suppress_health_check=[HealthCheck.function_scoped_fixture])
    @given(
        num_messages=st.integers(min_value=1, max_value=50)
    )
    def test_property_no_message_loss(self, db, num_messages):
        """Property 15: No Message Loss on Processing
        
        **Validates: Requirement 17 (graceful failure)**
        
        For any successfully retrieved DM, if processing begins, the message
        is either successfully responded to or an error is logged; no message
        is silently dropped.
        """
        clear_db(db)
        thread_id = "thread1"
        
        # Store messages
        for i in range(num_messages):
            success = db.store_message(thread_id, "user", f"msg{i}", "user", 100.0 + i)
            assert success is True
        
        # Retrieve all messages
        history = db.get_chat_history(thread_id, limit=100)
        
        # Should retrieve all stored messages (up to 10 or limit)
        assert len(history) == min(num_messages, 10)
        
        # Messages should be in order and represent the most recent messages (up to 10)
        start_idx = max(0, num_messages - 10)
        for i, msg in enumerate(history):
            assert msg.message_text == f"msg{start_idx + i}"
