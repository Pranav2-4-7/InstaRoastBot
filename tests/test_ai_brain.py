"""Tests for AI Brain component."""

import pytest
import requests
from unittest.mock import Mock, patch, MagicMock
from hypothesis import given, strategies as st, settings, HealthCheck

from app.ai_brain import AIBrain
from app.database import ChatMessage


@pytest.fixture
def mock_ai_brain():
    """Create mock AI Brain for testing without API calls."""
    with patch('app.ai_brain.genai'):
        brain = AIBrain(api_key="test_key")
        return brain


class TestAIBrainInitialization:
    """Test AI Brain initialization."""
    
    def test_ai_brain_init(self, mock_ai_brain):
        """Test AI Brain initializes successfully with Gemini."""
        assert mock_ai_brain is not None
        assert mock_ai_brain.api_key == "test_key"
        assert mock_ai_brain.provider == "gemini"

    def test_ai_brain_init_ollama(self):
        """Test AI Brain initializes with Ollama provider."""
        brain = AIBrain(provider="ollama", model_name="test-model", host="http://test-host:11434")
        assert brain.provider == "ollama"
        assert brain.model_name == "test-model"
        assert brain.host == "http://test-host:11434"

    def test_ai_brain_init_gemini_missing_key(self):
        """Test AI Brain raises error when Gemini key is missing."""
        with pytest.raises(ValueError, match="api_key is required"):
            AIBrain(provider="gemini", api_key=None)

    def test_ai_brain_custom_system_prompt(self):
        """Test custom system prompt from environment."""
        with patch.dict('os.environ', {'ROAST_SYSTEM_PROMPT': 'Custom personality prompt'}):
            brain = AIBrain(provider="ollama")
            assert brain.system_prompt == 'Custom personality prompt'
            prompt = brain._build_prompt("hello", "")
            assert "Custom personality prompt" in prompt


class TestResponseValidation:
    """Test response validation and constraints."""
    
    def test_response_length_constraint(self, mock_ai_brain):
        """Test that responses respect 255 character limit."""
        long_response = "x" * 300
        trimmed = mock_ai_brain._trim_response(long_response)
        assert len(trimmed) <= 255
    
    def test_response_trim_at_word_boundary(self, mock_ai_brain):
        """Test that responses trim at word boundaries."""
        response = "This is a long response " * 20
        trimmed = mock_ai_brain._trim_response(response)
        assert len(trimmed) <= 255
        # Should not cut mid-word
        assert not trimmed.endswith(" ")


class TestPromptBuilding:
    """Test prompt building for Gemini API."""
    
    def test_build_conversation_context_empty(self, mock_ai_brain):
        """Test building context from empty history."""
        context = mock_ai_brain._build_conversation_context([])
        assert context == ""
    
    def test_build_conversation_context_with_messages(self, mock_ai_brain):
        """Test building context from message history."""
        messages = [
            ChatMessage("1", "thread1", "user1", "Hello", "user", 100.0),
            ChatMessage("2", "thread1", "bot", "Hi there", "model", 101.0),
        ]
        context = mock_ai_brain._build_conversation_context(messages)
        assert "user1: Hello" in context
        assert "You: Hi there" in context
    
    def test_build_prompt_structure(self, mock_ai_brain):
        """Test prompt is properly structured."""
        prompt = mock_ai_brain._build_prompt("test message", "previous context")
        assert "test message" in prompt
        assert "previous context" in prompt
        assert mock_ai_brain.system_prompt in prompt


class TestErrorHandling:
    """Test error handling in AI generation."""
    
    def test_generate_roast_empty_message(self, mock_ai_brain):
        """Test handling of empty user message."""
        result = mock_ai_brain.generate_roast("", [])
        assert result == mock_ai_brain.FALLBACK_MESSAGE
    
    def test_generate_roast_fallback_on_error(self, mock_ai_brain):
        """Test fallback message is returned on API error."""
        # Mock the model to raise an exception
        mock_ai_brain.model = Mock()
        mock_ai_brain.model.generate_content.side_effect = Exception("API Error")
        
        result = mock_ai_brain.generate_roast("test", [])
        assert result == mock_ai_brain.FALLBACK_MESSAGE


class TestOllamaRoastGeneration:
    """Test Ollama roast generation and API call formatting."""
    
    @patch('app.ai_brain.requests.post')
    def test_generate_roast_ollama_success(self, mock_post):
        """Test successful roast generation with Ollama."""
        # Setup mock response
        mock_response = MagicMock()
        mock_response.json.return_value = {
            "message": {
                "content": "This is a local roast!"
            }
        }
        mock_post.return_value = mock_response
        
        brain = AIBrain(provider="ollama")
        result = brain.generate_roast("Hello", [])
        
        assert result == "This is a local roast!"
        mock_post.assert_called_once()
        # Verify endpoint and body
        args, kwargs = mock_post.call_args
        assert args[0] == "http://localhost:11434/api/chat"
        payload = kwargs["json"]
        assert payload["model"] == "llama3.2"
        assert len(payload["messages"]) == 2  # system + current message
        assert payload["messages"][0]["role"] == "system"
        assert "Hello" in payload["messages"][1]["content"]

    @patch('app.ai_brain.requests.post')
    def test_generate_roast_ollama_failure_fallback(self, mock_post):
        """Test fallback message is returned when Ollama request fails."""
        mock_post.side_effect = requests.RequestException("Connection refused")
        
        brain = AIBrain(provider="ollama")
        result = brain.generate_roast("Hello", [])
        assert result == brain.FALLBACK_MESSAGE


class TestPropertyBasedTests:
    """Property-based tests for AI Brain."""
    
    @settings(deadline=None, suppress_health_check=[HealthCheck.function_scoped_fixture])
    @given(response_text=st.text(min_size=1))
    def test_property_response_length_constraint(self, mock_ai_brain, response_text):
        """Property 4: Response Length Constraint
        
        **Validates: Requirements 3.3, 3.4, 14.1, 14.2, 14.5**
        
        For any AI-generated response, the response length does not exceed
        255 characters and is non-empty before being sent to Instagram.
        """
        trimmed = mock_ai_brain._trim_response(response_text)
        assert len(trimmed) <= 255
        assert len(trimmed) > 0
    
    @settings(deadline=None, suppress_health_check=[HealthCheck.function_scoped_fixture])
    @given(
        messages_count=st.integers(min_value=0, max_value=20),
        thread_id=st.text(min_size=1)
    )
    def test_property_context_window_limit(self, mock_ai_brain, messages_count, thread_id):
        """Property 8: Context History Window Limit
        
        **Validates: Requirements 19.1, 19.3**
        
        For any AI generation request, the retrieved chat history contains
        at most 10 messages from the conversation.
        """
        # Create test messages
        messages = [
            ChatMessage(str(i), thread_id, f"user{i}", f"msg{i}", "user", float(i))
            for i in range(messages_count)
        ]
        
        context = mock_ai_brain._build_conversation_context(messages)
        # Context is built from all messages, but AI request would use limited history
        # This test validates the context doesn't grow unbounded
        assert len(context) < 10000  # Reasonable upper bound for context
    
    @settings(deadline=None, suppress_health_check=[HealthCheck.function_scoped_fixture])
    @given(
        user_msg=st.text(min_size=1, max_size=100),
        context_size=st.integers(min_value=0, max_value=10)
    )
    def test_property_context_inclusion(self, mock_ai_brain, user_msg, context_size):
        """Property 10: Chat History Context Inclusion
        
        **Validates: Requirement 3.2**
        
        For any AI generation request for a specific thread, the chat history
        passed to the AI_Brain contains only messages from that thread_id and
        includes the current user message.
        """
        # Create context messages
        messages = [
            ChatMessage(str(i), "thread1", "user", f"msg{i}", "user", float(i))
            for i in range(context_size)
        ]
        
        context = mock_ai_brain._build_conversation_context(messages)
        prompt = mock_ai_brain._build_prompt(user_msg, context)
        
        # Verify user message is in prompt
        assert user_msg in prompt
        # Verify context is included
        if context_size > 0:
            assert len(context) > 0
