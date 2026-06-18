"""AI Brain for Project Roaster - Gemini and Ollama integration for roast generation."""

import logging
import time
import requests
import os
from typing import List, Optional

logger = logging.getLogger(__name__)

try:
    import google.generativeai as genai
except ImportError:
    # Mock for testing without google-genai installed
    class MockGenai:
        def configure(self, **kwargs):
            pass
        
        def GenerativeModel(self, model_name):
            return object()
    
    genai = MockGenai()


class AIBrain:
    """Interfaces with Google Gemini API to generate contextual, witty roasts."""
    
    SYSTEM_PROMPT = """You are a witty Instagram roast bot. Your job is to generate short, funny, 
    and clever roasts in response to messages. Keep responses under 255 characters. Be playful and humorous, 
    not mean-spirited. Respond with a roast that's relevant to what the person said."""
    
    FALLBACK_MESSAGE = "Got nothing good... XD"
    
    def __init__(self, api_key: Optional[str] = None, provider: str = "gemini", model_name: Optional[str] = None, host: Optional[str] = None):
        """Initialize AI Brain with selected provider.
        
        Args:
            api_key: Google Gemini API key (optional if using Ollama)
            provider: LLM provider selection ("gemini" or "ollama")
            model_name: Ollama model name (e.g. "llama3.2")
            host: Ollama host address (e.g. "http://localhost:11434")
        """
        self.provider = provider.lower()
        self.api_key = api_key
        self.system_prompt = os.getenv('ROAST_SYSTEM_PROMPT', self.SYSTEM_PROMPT)
        
        if self.provider == "gemini":
            if not api_key:
                raise ValueError("api_key is required for Gemini provider")
            genai.configure(api_key=api_key)
            self.model = genai.GenerativeModel('gemini-2.5-flash')
            logger.info("AI Brain initialized with Gemini API")
        elif self.provider == "ollama":
            self.model_name = model_name or "llama3.2"
            self.host = host or "http://localhost:11434"
            logger.info(f"AI Brain initialized with Ollama (model={self.model_name}, host={self.host})")
        else:
            raise ValueError(f"Unsupported LLM provider: {provider}")
    
    def generate_roast(self, user_message: str, chat_history: List) -> str:
        """Generate witty roast response using selected provider with full conversation context.
        
        Args:
            user_message: Current user message to respond to
            chat_history: List of ChatMessage objects for context (up to 10 messages)
            
        Returns:
            Generated roast response (max 255 characters) or fallback message
        """
        try:
            if not user_message or len(user_message) == 0:
                logger.error("Cannot generate roast for empty message")
                return self.FALLBACK_MESSAGE
            
            # Build conversation context
            conversation = self._build_conversation_context(chat_history)
            
            # Try generating response up to 3 times
            for attempt in range(3):
                try:
                    if self.provider == "gemini":
                        # Adjust prompt on retry
                        prompt = self._build_prompt(user_message, conversation, attempt)
                        # Call Gemini API
                        response = self.model.generate_content(prompt)
                        
                        if not response or not response.text:
                            logger.warning(f"Empty response from Gemini (attempt {attempt + 1})")
                            continue
                        
                        roast = response.text.strip()
                    elif self.provider == "ollama":
                        # Call Ollama API
                        roast = self._generate_ollama_roast(user_message, chat_history, attempt)
                        if not roast:
                            logger.warning(f"Empty/failed response from Ollama (attempt {attempt + 1})")
                            continue
                    else:
                        logger.error(f"Invalid provider: {self.provider}")
                        return self.FALLBACK_MESSAGE
                    
                    # Validate length
                    if len(roast) > 255:
                        # Try to intelligently trim
                        roast = self._trim_response(roast)
                    
                    if len(roast) == 0:
                        logger.warning(f"Response empty after trimming (attempt {attempt + 1})")
                        continue
                    
                    logger.info(f"Roast generated successfully (attempt {attempt + 1}): {len(roast)} chars")
                    return roast
                
                except Exception as e:
                    logger.warning(f"Attempt {attempt + 1} failed: {e}")
                    if attempt < 2:
                        # Apply exponential backoff
                        backoff_time = min(2 ** attempt, 8)
                        logger.info(f"Backoff for {backoff_time}s before retry")
                        time.sleep(backoff_time)
                    continue
            
            logger.error("All roast generation attempts failed, returning fallback")
            return self.FALLBACK_MESSAGE
        
        except Exception as e:
            logger.error(f"Unexpected error during roast generation: {e}")
            return self.FALLBACK_MESSAGE

    def _generate_ollama_roast(self, user_message: str, chat_history: List, attempt: int = 0) -> str:
        """Call Ollama's chat endpoint to generate response.
        
        Args:
            user_message: Current user message to respond to
            chat_history: Chat history messages
            attempt: Attempt count for adjusting constraints
        """
        url = f"{self.host.rstrip('/')}/api/chat"
        
        # Build messages structure for Ollama
        messages = [
            {"role": "system", "content": self.system_prompt}
        ]
        
        # Add history
        for msg in chat_history:
            role = "assistant" if msg.role == "model" else "user"
            messages.append({"role": role, "content": msg.message_text})
            
        # Add current message with instruction on attempt
        instruction = ""
        if attempt > 0:
            instruction = f" Keep it VERY short (under {200 - (attempt * 20)} characters)."
        
        content = f'{user_message}\n\nGenerate a witty roast response.{instruction}'
        messages.append({"role": "user", "content": content})
        
        payload = {
            "model": self.model_name,
            "messages": messages,
            "stream": False,
            "options": {
                "temperature": 0.7
            }
        }
        
        response = requests.post(url, json=payload, timeout=10)
        response.raise_for_status()
        data = response.json()
        
        # Extract message content
        return data["message"]["content"].strip()
    
    def _build_conversation_context(self, chat_history: List) -> str:
        """Build conversation context string from chat history.
        
        Args:
            chat_history: List of ChatMessage objects
            
        Returns:
            Formatted conversation context string
        """
        if not chat_history:
            return ""
        
        context_lines = []
        for msg in chat_history:
            role = "You" if msg.role == "model" else msg.sender_username
            context_lines.append(f"{role}: {msg.message_text}")
        
        return "\n".join(context_lines)
    
    def _build_prompt(self, user_message: str, conversation: str, attempt: int = 0) -> str:
        """Build the prompt for Gemini API.
        
        Args:
            user_message: Current message to respond to
            conversation: Previous conversation context
            attempt: Retry attempt number
            
        Returns:
            Formatted prompt for Gemini
        """
        length_instruction = ""
        if attempt > 0:
            length_instruction = f" Keep it VERY short (under {200 - (attempt * 20)} characters)."
        
        prompt = f"""{self.system_prompt}

Conversation history:
{conversation}

Current message to roast: "{user_message}"

Generate a witty roast response.{length_instruction}"""
        
        return prompt
    
    def _trim_response(self, response: str, max_length: int = 255) -> str:
        """Intelligently trim response to max length."""
        if len(response) <= max_length:
            return response
        
        # Trim more conservatively to account for ellipsis
        safe_length = max_length - 3  # Reserve 3 chars for "..."
        trimmed = response[:safe_length]
        
        # Find last space to avoid cutting mid-word
        last_space = trimmed.rfind(' ')
        if last_space > safe_length - 50:
            trimmed = trimmed[:last_space]
        
        # Add ellipsis only if not already ending with punctuation
        if not trimmed.endswith(('.', '!', '?', '...')):
            trimmed = trimmed.rstrip() + '...'
        
        # Final safety check
        final = trimmed.strip()
        if len(final) > max_length:
            final = final[:max_length].rstrip()
        
        return final
    
    def get_system_prompt(self) -> str:
        """Return the system prompt defining roaster personality.
        
        Returns:
            System prompt string
        """
        return self.system_prompt
