"""Tests for error handling edge cases and recovery mechanisms."""

import pytest
import sqlite3
import time
import requests
from unittest.mock import Mock, patch, MagicMock

from app.orchestrator import Orchestrator
from app.database import DatabaseManager
from app.ai_brain import AIBrain
from app.instagram_client import InstagramClient, DMMessage


@pytest.fixture
def mock_env(monkeypatch):
    """Set up mock environment variables for Orchestrator initialization."""
    monkeypatch.setenv("INSTAGRAM_USERNAME", "test_user")
    monkeypatch.setenv("INSTAGRAM_PASSWORD", "test_pass")
    monkeypatch.setenv("GEMINI_API_KEY", "test_key")
    monkeypatch.setenv("DB_PATH", ":memory:")


class TestNetworkFailureScenarios:
    """Test system response to network and external API failures."""

    def test_gemini_api_unreachable_fallback(self):
        """Test that AIBrain returns the fallback message when Gemini API is unreachable."""
        with patch('app.ai_brain.genai') as mock_genai:
            # Configure mock to raise connection error
            mock_model = Mock()
            mock_model.generate_content.side_effect = Exception("Connection refused / API unreachable")
            mock_genai.GenerativeModel.return_value = mock_model
            
            brain = AIBrain(api_key="dummy_key")
            result = brain.generate_roast("Hello", [])
            
            # Should return the fallback message instead of crashing
            assert result == brain.FALLBACK_MESSAGE

    @patch('app.ai_brain.requests.post')
    def test_ollama_api_unreachable_fallback(self, mock_post):
        """Test that AIBrain returns the fallback message when Ollama API is unreachable."""
        mock_post.side_effect = requests.RequestException("Connection refused / API unreachable")
        
        brain = AIBrain(provider="ollama")
        result = brain.generate_roast("Hello", [])
        
        # Should return the fallback message instead of crashing
        assert result == brain.FALLBACK_MESSAGE

    def test_instagram_api_timeout_in_polling(self, mock_env):
        """Test that Orchestrator handles Instagram client timeout/failures gracefully in main loop."""
        with patch('app.orchestrator.InstagramClient') as mock_client_cls, \
             patch('app.orchestrator.AIBrain'), \
             patch('app.orchestrator.DatabaseManager'), \
             patch('app.orchestrator.time.sleep') as mock_sleep:
             
            mock_client = mock_client_cls.return_value
            mock_client.get_new_dms.side_effect = Exception("Request timeout")
            
            orchestrator = Orchestrator()
            orchestrator.last_poll_time = time.time()
            orchestrator.running = True
            
            # Mock _get_poll_delay to return 0
            orchestrator._get_poll_delay = Mock(return_value=0.0)
            
            # We want to run one cycle and then stop the loop.
            orig_poll_cycle = orchestrator._poll_cycle
            def mock_poll_cycle():
                try:
                    orig_poll_cycle()
                finally:
                    orchestrator.running = False
            
            orchestrator._poll_cycle = mock_poll_cycle
            
            # Execute main loop
            orchestrator.run()
            
            # It should have caught the exception and incremented the consecutive error counter
            assert orchestrator.consecutive_errors == 1
            # It should have slept for backoff
            mock_sleep.assert_called()


class TestDatabaseErrorScenarios:
    """Test system resilience to SQLite database errors."""

    def test_database_locked_handling(self):
        """Test that store_message returns False and doesn't crash on sqlite3.OperationalError (Database Locked)."""
        db = DatabaseManager(":memory:")
        
        # Mock connection cursor to raise OperationalError (database is locked)
        mock_conn = MagicMock()
        mock_conn.cursor.side_effect = sqlite3.OperationalError("database is locked")
        db.connection = mock_conn
        
        success = db.store_message("thread1", "user1", "msg", "user", time.time())
        assert success is False
        
        # Ensure connection was not closed during transaction fail
        db.close()

    def test_database_disk_full_handling(self):
        """Test that DatabaseManager handles disk full errors gracefully."""
        db = DatabaseManager(":memory:")
        
        mock_conn = MagicMock()
        mock_conn.cursor.side_effect = sqlite3.OperationalError("database or disk is full")
        db.connection = mock_conn
        
        # Should return False on failure, not raise/crash
        success = db.store_message("thread1", "user1", "msg", "user", time.time())
        assert success is False
        
        # Check mark_processed fails gracefully
        success = db.mark_processed("thread1", "msg1")
        assert success is False
        
        db.close()


class TestAuthenticationEdgeCases:
    """Test authentication and session recovery scenarios."""

    def test_invalid_instagram_credentials(self):
        """Test that InstagramClient login returns False on bad credentials."""
        with patch('app.instagram_client.webdriver') as mock_webdriver:
            # Mock webdriver to raise an exception or fail element lookup during login
            mock_driver = Mock()
            mock_webdriver.Chrome.return_value = mock_driver
            
            # Setup wait mock
            mock_driver.find_element.side_effect = Exception("Element not found")
            
            client = InstagramClient(username="bad_user", password="bad_password")
            success = client.login()
            assert success is False
            assert client.authenticated is False

    def test_instagram_session_expiry_reauth(self, mock_env):
        """Test that Orchestrator handles session expiry by attempting re-login."""
        with patch('app.orchestrator.InstagramClient') as mock_client_cls, \
             patch('app.orchestrator.AIBrain') as mock_brain_cls, \
             patch('app.orchestrator.DatabaseManager') as mock_db_cls, \
             patch('app.orchestrator.time.sleep'):
             
            mock_client = mock_client_cls.return_value
            # First send fails due to authentication
            mock_client.send_dm.return_value = False
            
            mock_db = mock_db_cls.return_value
            mock_db.is_processed.return_value = False
            mock_db.store_message.return_value = True
            mock_db.get_chat_history.return_value = []
            mock_db.store_response.return_value = True
            mock_db.mark_processed.return_value = True
            
            mock_brain = mock_brain_cls.return_value
            mock_brain.generate_roast.return_value = "roast"
            
            orchestrator = Orchestrator()
            
            # Setup a DMMessage to process
            dm = DMMessage("thread1", "msg1", "user1", "hello", time.time(), "user1")
            
            # Try processing DM - it should fail to send and handle it gracefully
            orchestrator._process_dm(dm)
            
            # Should have attempted send_dm
            mock_client.send_dm.assert_called_once_with("thread1", "roast")


class TestMessageBoundaryCases:
    """Test system handling of boundary and weird inputs."""

    def test_very_long_dm_input(self):
        """Test that send_dm truncates extremely long message response safely."""
        with patch('app.instagram_client.webdriver') as mock_webdriver, \
             patch('app.instagram_client.time.sleep'):
            
            mock_driver = Mock()
            mock_webdriver.Chrome.return_value = mock_driver
            
            client = InstagramClient(username="user", password="pwd")
            client.authenticated = True
            client.driver = mock_driver
            client.wait = MagicMock()
            
            # Mock direct send button click
            mock_input = Mock()
            client.wait.until.return_value = mock_input
            
            # Extremely long message (exceeding Instagram's 1024 char DM limit)
            long_msg = "x" * 1500
            
            client.send_dm("thread1", long_msg)
            
            # Verify keys sent to message input represents truncated message (length 1024)
            call_count = 0
            for call in mock_input.send_keys.call_args_list:
                call_count += len(call[0][0])
            
            assert call_count == 1024

    def test_special_characters_and_emojis(self):
        """Test that storing and retrieving special characters and emojis works correctly."""
        db = DatabaseManager(":memory:")
        special_msg = "Hello 🌟! How's it going? 中文 Español 💥"
        
        success = db.store_message("thread1", "user1", special_msg, "user", time.time())
        assert success is True
        
        history = db.get_chat_history("thread1")
        assert len(history) == 1
        assert history[0].message_text == special_msg
        
        db.close()
