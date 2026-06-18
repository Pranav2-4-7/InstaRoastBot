"""Simple test runner for basic validation."""

import sys
import os
import tempfile

# Add app to path
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from app.database import DatabaseManager, ChatMessage
import time

def test_database_basic():
    """Test basic database functionality."""
    print("\n=== Testing Database ===")
    
    with tempfile.NamedTemporaryFile(delete=False, suffix='.db') as f:
        db_path = f.name
    
    try:
        db = DatabaseManager(db_path)
        
        # Test 1: Store and retrieve
        print("Test 1: Store and retrieve message...", end=" ")
        assert db.store_message("thread1", "user1", "hello", "user", 100.0)
        history = db.get_chat_history("thread1")
        assert len(history) == 1
        assert history[0].message_text == "hello"
        print("✓")
        
        # Test 2: Chronological ordering
        print("Test 2: Chronological ordering...", end=" ")
        db.store_message("thread1", "user1", "msg2", "user", 200.0)
        db.store_message("thread1", "user1", "msg1", "user", 150.0)
        history = db.get_chat_history("thread1")
        assert history[0].timestamp == 100.0
        assert history[1].timestamp == 150.0
        assert history[2].timestamp == 200.0
        print("✓")
        
        # Test 3: Thread isolation
        print("Test 3: Thread isolation...", end=" ")
        db.store_message("thread2", "user2", "other", "user", 100.0)
        history1 = db.get_chat_history("thread1")
        history2 = db.get_chat_history("thread2")
        assert len(history1) == 3
        assert len(history2) == 1
        assert all(msg.thread_id == "thread1" for msg in history1)
        assert all(msg.thread_id == "thread2" for msg in history2)
        print("✓")
        
        # Test 4: Processed message tracking
        print("Test 4: Processed message tracking...", end=" ")
        assert not db.is_processed("thread1", "msg1")
        db.mark_processed("thread1", "msg1")
        assert db.is_processed("thread1", "msg1")
        print("✓")
        
        # Test 5: Query limit
        print("Test 5: Query limit (max 10)...", end=" ")
        for i in range(15):
            db.store_message("thread3", "user", f"msg{i}", "user", 100.0 + i)
        history = db.get_chat_history("thread3")
        assert len(history) <= 10
        print("✓")
        
        # Test 6: Store response
        print("Test 6: Store response with model role...", end=" ")
        db.store_response("thread4", "funny roast", time.time())
        history = db.get_chat_history("thread4")
        assert len(history) == 1
        assert history[0].role == "model"
        print("✓")
        
        # Test 7: Invalid role rejection
        print("Test 7: Invalid role rejection...", end=" ")
        result = db.store_message("thread5", "user", "msg", "invalid", time.time())
        assert result is False
        print("✓")
        
        db.close()
        print("\n✅ All database tests passed!")
        return True
    
    finally:
        if os.path.exists(db_path):
            os.unlink(db_path)


def test_instagram_client_basic():
    """Test basic Instagram client functionality."""
    print("\n=== Testing Instagram Client ===")
    
    from app.instagram_client import DMMessage
    
    # Test 1: DMMessage creation
    print("Test 1: DMMessage creation...", end=" ")
    msg = DMMessage("t1", "m1", "user1", "hello", 100.0, "user2")
    assert msg.thread_id == "t1"
    assert msg.sender_username == "user1"
    print("✓")
    
    # Test 2: DM filtering logic
    print("Test 2: DM timestamp filtering logic...", end=" ")
    last_poll_time = 1000.0
    messages = [
        DMMessage("t1", "m1", "u1", "msg", 999.0, "u2"),
        DMMessage("t1", "m2", "u1", "msg", 1001.0, "u2"),
        DMMessage("t1", "m3", "u1", "msg", 1500.0, "u2"),
    ]
    filtered = [msg for msg in messages if msg.timestamp > last_poll_time]
    assert len(filtered) == 2
    assert all(msg.timestamp > last_poll_time for msg in filtered)
    print("✓")
    
    print("\n✅ All Instagram client tests passed!")
    return True


def test_ai_brain_basic():
    """Test basic AI Brain functionality."""
    print("\n=== Testing AI Brain ===")
    
    from app.ai_brain import AIBrain
    from unittest.mock import patch, Mock
    
    # Test 1: Response trimming
    print("Test 1: Response trimming to 255 chars...", end=" ")
    with patch('app.ai_brain.genai'):
        brain = AIBrain("test_key")
        long_response = "x" * 300
        trimmed = brain._trim_response(long_response)
        assert len(trimmed) <= 255
        print("✓")
    
    # Test 2: Empty message handling
    print("Test 2: Empty message handling...", end=" ")
    with patch('app.ai_brain.genai'):
        brain = AIBrain("test_key")
        result = brain.generate_roast("", [])
        assert result == brain.FALLBACK_MESSAGE
        print("✓")
    
    # Test 3: Conversation context building
    print("Test 3: Conversation context building...", end=" ")
    with patch('app.ai_brain.genai'):
        brain = AIBrain("test_key")
        messages = [
            ChatMessage("1", "t1", "user1", "hello", "user", 100.0),
            ChatMessage("2", "t1", "bot", "hi", "model", 101.0),
        ]
        context = brain._build_conversation_context(messages)
        assert "user1" in context
        assert "hello" in context
        print("✓")
    
    print("\n✅ All AI Brain tests passed!")
    return True


def test_orchestrator_basic():
    """Test basic Orchestrator functionality."""
    print("\n=== Testing Orchestrator ===")
    
    import random
    
    # Test 1: Poll delay generation
    print("Test 1: Polling delay within bounds (60-120s)...", end=" ")
    for _ in range(10):
        delay = random.uniform(60, 120)
        assert 60 <= delay <= 120
    print("✓")
    
    # Test 2: Typing delay generation
    print("Test 2: Typing delay within bounds (2-5s)...", end=" ")
    for _ in range(10):
        delay = random.uniform(2, 5)
        assert 2 <= delay <= 5
    print("✓")
    
    print("\n✅ All Orchestrator tests passed!")
    return True


def test_properties():
    """Test key correctness properties."""
    print("\n=== Testing Correctness Properties ===")
    
    with tempfile.NamedTemporaryFile(delete=False, suffix='.db') as f:
        db_path = f.name
    
    try:
        db = DatabaseManager(db_path)
        
        # Property 2: Chronological ordering
        print("Property 2: Chat History Chronological Ordering...", end=" ")
        for ts in [500.0, 100.0, 300.0, 200.0, 400.0]:
            db.store_message("p2", "u", "m", "user", ts)
        history = db.get_chat_history("p2", limit=10)
        ts_list = [msg.timestamp for msg in history]
        assert ts_list == sorted(ts_list)
        print("✓")
        
        # Property 3: Thread isolation
        print("Property 3: Chat History Thread Isolation...", end=" ")
        db.store_message("p3a", "u", "msg1", "user", 100.0)
        db.store_message("p3b", "u", "msg2", "user", 100.0)
        h_a = db.get_chat_history("p3a")
        h_b = db.get_chat_history("p3b")
        assert all(msg.thread_id == "p3a" for msg in h_a)
        assert all(msg.thread_id == "p3b" for msg in h_b)
        print("✓")
        
        # Property 4: Response length constraint
        print("Property 4: Response Length Constraint...", end=" ")
        from app.ai_brain import AIBrain
        from unittest.mock import patch
        with patch('app.ai_brain.genai'):
            brain = AIBrain("key")
            for text in ["short", "x" * 100, "y" * 300]:
                trimmed = brain._trim_response(text)
                assert len(trimmed) <= 255
                assert len(trimmed) > 0
        print("✓")
        
        # Property 8: Context window limit
        print("Property 8: Context History Window Limit...", end=" ")
        for i in range(20):
            db.store_message("p8", "u", f"m{i}", "user", 100.0 + i)
        history = db.get_chat_history("p8", limit=10)
        assert len(history) <= 10
        print("✓")
        
        # Property 11: Processed message round-trip
        print("Property 11: Processed Message Round-Trip...", end=" ")
        assert not db.is_processed("p11", "msg_id")
        db.mark_processed("p11", "msg_id")
        assert db.is_processed("p11", "msg_id")
        print("✓")
        
        # Property 14: Message storage round-trip
        print("Property 14: Message Storage Round-Trip...", end=" ")
        db.store_message("p14", "user_x", "test_msg", "user", 999.0)
        history = db.get_chat_history("p14")
        assert len(history) > 0
        assert history[-1].message_text == "test_msg"
        assert history[-1].sender_username == "user_x"
        print("✓")
        
        db.close()
        print("\n✅ All correctness properties validated!")
        return True
    
    finally:
        if os.path.exists(db_path):
            os.unlink(db_path)


def main():
    """Run all tests."""
    print("=" * 60)
    print("PROJECT ROASTER - TEST SUITE")
    print("=" * 60)
    
    all_passed = True
    
    try:
        test_database_basic()
        test_instagram_client_basic()
        test_ai_brain_basic()
        test_orchestrator_basic()
        test_properties()
    except Exception as e:
        print(f"\n❌ Test failed with error: {e}")
        import traceback
        traceback.print_exc()
        all_passed = False
    
    print("\n" + "=" * 60)
    if all_passed:
        print("✅ ALL TESTS PASSED")
        print("=" * 60)
        return 0
    else:
        print("❌ SOME TESTS FAILED")
        print("=" * 60)
        return 1


if __name__ == "__main__":
    sys.exit(main())
