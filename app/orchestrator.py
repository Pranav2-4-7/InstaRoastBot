"""Main Orchestrator for Project Roaster - coordinates polling loop and component integration."""

import os
import time
import random
import logging
from typing import Optional
from dotenv import load_dotenv

from .database import DatabaseManager
from .instagram_client import InstagramClient
from .ai_brain import AIBrain

logger = logging.getLogger(__name__)


class Orchestrator:
    """Coordinates the entire bot operation loop, managing timing, error handling, and component orchestration."""
    
    def __init__(self, config_path: str = ".env"):
        """Initialize orchestrator with environment configuration.
        
        Args:
            config_path: Path to .env configuration file
        """
        # Load environment configuration
        load_dotenv(config_path)
        
        # Validate required configuration
        self.username = os.getenv('INSTAGRAM_USERNAME')
        self.password = os.getenv('INSTAGRAM_PASSWORD')
        self.gemini_api_key = os.getenv('GEMINI_API_KEY')
        self.db_path = os.getenv('DB_PATH', 'roaster.db')
        self.llm_provider = os.getenv('LLM_PROVIDER', 'gemini').lower()
        self.ollama_model = os.getenv('OLLAMA_MODEL', 'llama3.2')
        self.ollama_host = os.getenv('OLLAMA_HOST', 'http://localhost:11434')
        
        # Validate based on provider
        missing = []
        if not self.username:
            missing.append('INSTAGRAM_USERNAME')
        if not self.password:
            missing.append('INSTAGRAM_PASSWORD')
        if self.llm_provider == 'gemini' and not self.gemini_api_key:
            missing.append('GEMINI_API_KEY')
            
        if missing:
            logger.error(f"Missing required configuration variables: {', '.join(missing)}")
            raise ValueError(f"Missing required config: {', '.join(missing)}")
        
        # Initialize components
        try:
            self.instagram_client = InstagramClient(self.username, self.password)
            self.ai_brain = AIBrain(
                api_key=self.gemini_api_key,
                provider=self.llm_provider,
                model_name=self.ollama_model,
                host=self.ollama_host
            )
            self.database = DatabaseManager(self.db_path)
            logger.info("Orchestrator initialized successfully")
        except Exception as e:
            logger.critical(f"Failed to initialize components: {e}")
            raise
        
        self.running = False
        self.last_poll_time = 0.0
        self.consecutive_errors = 0
        self.max_consecutive_errors = 5
        self.current_backoff = 1.0  # Start at 1 second
        self.max_backoff = 300.0  # 5 minutes max
    
    def run(self):
        """Start main event loop with polling cycle."""
        try:
            logger.info("Starting Project Roaster bot...")
            
            # Authenticate with Instagram
            if not self.instagram_client.login():
                logger.critical("Failed to authenticate with Instagram")
                return
            
            self.running = True
            self.last_poll_time = time.time()
            logger.info("Bot started successfully, entering polling loop")
            
            # Main polling loop
            while self.running:
                try:
                    self._poll_cycle()
                    self.consecutive_errors = 0  # Reset error counter on success
                    self.current_backoff = 1.0  # Reset backoff
                except KeyboardInterrupt:
                    logger.info("Bot interrupted by user")
                    break
                except Exception as e:
                    self.consecutive_errors += 1
                    logger.error(f"Error in polling cycle (attempt {self.consecutive_errors}): {e}")
                    
                    if self.consecutive_errors >= self.max_consecutive_errors:
                        logger.critical(f"Max consecutive errors ({self.max_consecutive_errors}) reached, halting")
                        break
                    
                    # Apply exponential backoff
                    self.current_backoff = min(self.current_backoff * 2, self.max_backoff)
                    logger.warning(f"Applying backoff: {self.current_backoff}s")
                    time.sleep(self.current_backoff)
        
        except Exception as e:
            logger.critical(f"Unexpected error in main loop: {e}")
        
        finally:
            self.running = False
            self.database.close()
            if self.instagram_client.driver:
                self.instagram_client.close()
            logger.info("Bot shutdown complete")
    
    def _poll_cycle(self):
        """Execute single poll and response cycle."""
        # Wait for poll delay
        poll_delay = self._get_poll_delay()
        logger.debug(f"Waiting {poll_delay:.1f}s for next poll")
        time.sleep(poll_delay)
        
        # Fetch new DMs
        current_time = time.time()
        new_dms = self.instagram_client.get_new_dms(self.last_poll_time)
        self.last_poll_time = current_time
        logger.info(f"Poll cycle: fetched {len(new_dms)} new DMs")
        
        # Process each DM
        for dm in new_dms:
            try:
                self._process_dm(dm)
            except Exception as e:
                logger.error(f"Error processing DM from {dm.sender_username}: {e}")
                # Continue to next message
    
    def _process_dm(self, dm):
        """Process a single DM through the full pipeline.
        
        Args:
            dm: DMMessage object to process
        """
        # Check if already processed (idempotency)
        if self.database.is_processed(dm.thread_id, dm.message_id):
            logger.debug(f"DM already processed: thread={dm.thread_id}, message_id={dm.message_id}")
            return
        
        # Store incoming message
        if not self.database.store_message(dm.thread_id, dm.sender_username, dm.message_text, "user", dm.timestamp):
            logger.error(f"Failed to store message from {dm.sender_username}")
            return
        
        # Retrieve chat history for context
        chat_history = self.database.get_chat_history(dm.thread_id, limit=10)
        if not chat_history:
            logger.warning(f"No chat history found for thread {dm.thread_id}")
            chat_history = []
        
        # Generate AI roast
        roast = self.ai_brain.generate_roast(dm.message_text, chat_history)
        
        # Simulate typing delay
        self._simulate_typing_delay()
        
        # Send DM reply
        if not self.instagram_client.send_dm(dm.thread_id, roast):
            logger.error(f"Failed to send roast to thread {dm.thread_id}")
            return
        
        # Store AI response
        if not self.database.store_response(dm.thread_id, roast, time.time()):
            logger.error(f"Failed to store response for thread {dm.thread_id}")
            return
        
        # Mark as processed
        if not self.database.mark_processed(dm.thread_id, dm.message_id):
            logger.error(f"Failed to mark message as processed: thread={dm.thread_id}")
            return
        
        logger.info(f"Processed DM from {dm.sender_username}")
    
    def _get_poll_delay(self) -> float:
        """Generate random delay between 60-120 seconds.
        
        Returns:
            Random delay in seconds
        """
        return random.uniform(60, 120)
    
    def _simulate_typing_delay(self, min_seconds: float = 2, max_seconds: float = 5):
        """Pause execution to simulate human typing time.
        
        Args:
            min_seconds: Minimum delay in seconds
            max_seconds: Maximum delay in seconds
        """
        delay = random.uniform(min_seconds, max_seconds)
        logger.debug(f"Simulating typing delay: {delay:.2f}s")
        time.sleep(delay)
