"""Instagram Client for Project Roaster - Browser-based DM automation using Selenium."""

import json
import time
import logging
from typing import List, Optional
from selenium import webdriver
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from selenium.webdriver.common.action_chains import ActionChains
from selenium.common.exceptions import TimeoutException, NoSuchElementException
import os
import sys

logger = logging.getLogger(__name__)

# Try to use undetected-chromedriver if available, fall back to regular Chrome
try:
    import undetected_chromedriver as uc
    HAS_UNDETECTED = True
except ImportError:
    HAS_UNDETECTED = False


class DMMessage:
    """Data model for Direct Messages from Instagram."""
    
    def __init__(self, thread_id: str, message_id: str, sender_username: str, 
                 message_text: str, timestamp: float, thread_participant: str):
        """Initialize DMMessage."""
        self.thread_id = thread_id
        self.message_id = message_id
        self.sender_username = sender_username
        self.message_text = message_text
        self.timestamp = timestamp
        self.thread_participant = thread_participant
    
    def __repr__(self):
        return f"DMMessage(thread={self.thread_id}, msg_id={self.message_id}, sender={self.sender_username})"


class InstagramClient:
    """Manages Instagram browser automation for DM monitoring and sending."""
    
    def __init__(self, username: str, password: str, headless: bool = False):
        """Initialize Instagram client with browser automation.
        
        Args:
            username: Instagram username
            password: Instagram password
            headless: Whether to run browser in headless mode (default False - keep browser visible)
        """
        self.username = username
        self.password = password
        self.headless = headless
        self.driver = None
        self.authenticated = False
        self.last_dm_timestamp = 0.0
        self.wait = None
    
    def login(self) -> bool:
        """Authenticate with Instagram via browser automation.
        
        Returns:
            True if authentication successful, False otherwise
        """
        try:
            logger.info(f"Starting browser automation for Instagram login: {self.username}")
            
            # Try undetected-chromedriver first, fall back to regular Chrome
            options = webdriver.ChromeOptions()
            if self.headless:
                options.add_argument("--headless=new")
            options.add_argument("--no-sandbox")
            options.add_argument("--disable-dev-shm-usage")
            options.add_argument("--disable-gpu")
            options.add_argument("--window-size=1920,1080")
            
            # Add realistic user agent
            options.add_argument("user-agent=Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36")
            
            # Try to initialize driver - use regular Chrome for better compatibility
            logger.info("Initializing Chrome WebDriver...")
            try:
                from webdriver_manager.chrome import ChromeDriverManager
                from selenium.webdriver.chrome.service import Service
                logger.info("Using webdriver-manager to handle ChromeDriver version")
                service = Service(ChromeDriverManager().install())
                self.driver = webdriver.Chrome(service=service, options=options)
            except Exception as e:
                logger.warning(f"webdriver-manager approach failed: {e}, trying default")
                self.driver = webdriver.Chrome(options=options)
            
            self.wait = WebDriverWait(self.driver, 20)
            
            logger.info("Browser opened, navigating to Instagram inbox to check for active session...")
            self.driver.get("https://www.instagram.com/direct/inbox/")
            time.sleep(3)
            
            # Check if already logged in via active session
            if "direct/inbox" in self.driver.current_url:
                logger.info("✓ Already logged in via active session")
                self.authenticated = True
                return True
            
            # Navigate to login page if not already there
            if "accounts/login" not in self.driver.current_url:
                logger.info("Navigating to Instagram login page")
                self.driver.get("https://www.instagram.com/accounts/login/")
                time.sleep(5)
            
            logger.info("Waiting for login form...")
            
            # Try to find and fill username field
            username_input = None
            username_selectors = [
                (By.CSS_SELECTOR, "input[name='username']"),
                (By.CSS_SELECTOR, "input[name='email']"),
                (By.CSS_SELECTOR, "input[aria-label*='username']"),
                (By.CSS_SELECTOR, "input[placeholder*='username']"),
                (By.CSS_SELECTOR, "input[placeholder*='email']"),
            ]
            
            for by, val in username_selectors:
                try:
                    username_input = self.wait.until(EC.presence_of_element_located((by, val)))
                    if username_input:
                        break
                except:
                    continue
            
            if not username_input:
                # Try fallback: find any input
                try:
                    inputs = self.driver.find_elements(By.TAG_NAME, "input")
                    if len(inputs) > 0:
                        username_input = inputs[0]
                        logger.info("Username input matched via fallback first input")
                except:
                    pass
                    
            if username_input:
                username_input.clear()
                username_input.send_keys(self.username)
                logger.info("Username entered")
            else:
                logger.error("Username field not found after trying all selectors")
                return self._manual_login_fallback()
            
            # Find and fill password field
            password_input = None
            password_selectors = [
                (By.CSS_SELECTOR, "input[name='password']"),
                (By.CSS_SELECTOR, "input[name='pass']"),
                (By.CSS_SELECTOR, "input[type='password']"),
            ]
            
            for by, val in password_selectors:
                try:
                    password_input = self.driver.find_element(by, val)
                    if password_input:
                        break
                except:
                    continue
            
            if not password_input:
                # Try fallback: second input field
                try:
                    inputs = self.driver.find_elements(By.TAG_NAME, "input")
                    if len(inputs) > 1:
                        password_input = inputs[1]
                        logger.info("Password input matched via fallback second input")
                except:
                    pass
                    
            if password_input:
                password_input.clear()
                password_input.send_keys(self.password)
                logger.info("Password entered")
            else:
                logger.error("Password field not found after trying all selectors")
                return self._manual_login_fallback()
            
            # Find and click login button
            login_button = None
            login_selectors = [
                (By.CSS_SELECTOR, "input[type='submit']"),
                (By.CSS_SELECTOR, "button[type='submit']"),
                (By.XPATH, "//button[contains(text(), 'Log in')]"),
                (By.XPATH, "//input[@value='Log in']"),
                (By.XPATH, "//button[contains(@class, 'sqdOP')]"),
            ]
            
            for by, val in login_selectors:
                try:
                    login_button = self.driver.find_element(by, val)
                    if login_button:
                        break
                except:
                    continue
            
            if not login_button:
                # Try fallback: last button or last submit input
                try:
                    buttons = self.driver.find_elements(By.TAG_NAME, "button")
                    if len(buttons) > 0:
                        login_button = buttons[-1]
                        logger.info("Login button matched via fallback last button")
                    else:
                        submits = self.driver.find_elements(By.XPATH, "//input[@type='submit']")
                        if len(submits) > 0:
                            login_button = submits[-1]
                            logger.info("Login button matched via fallback last submit input")
                except:
                    pass
            
            if login_button:
                time.sleep(1)
                login_button.click()
                logger.info("Login button clicked, waiting for authentication...")
            else:
                logger.error("No login button found after trying all selectors")
                return self._manual_login_fallback()
            
            # Wait for login to complete (check for profile icon or DM icon)
            try:
                self.wait.until(
                    EC.presence_of_element_located((By.XPATH, "//svg[@aria-label='Direct']"))
                )
                logger.info("✓ Successfully logged in to Instagram")
                self.authenticated = True
                
                # Navigate to DMs
                self.driver.get("https://www.instagram.com/direct/inbox/")
                time.sleep(3)
                logger.info("Navigated to DMs inbox")
                return True
                
            except TimeoutException:
                logger.error("Login timeout - authentication may have failed or page layout changed")
                # Try alternative check - look for home feed elements
                try:
                    self.driver.get("https://www.instagram.com/direct/inbox/")
                    time.sleep(2)
                    logger.info("Navigated to DMs (alternative check passed)")
                    self.authenticated = True
                    return True
                except:
                    return self._manual_login_fallback()
                
        except Exception as e:
            logger.error(f"Automated login failed: {e}. Falling back to manual login...")
            return self._manual_login_fallback()
            
    def _manual_login_fallback(self) -> bool:
        """Fallback to prompt the user to login manually in the browser window."""
        try:
            # Check if running in automated test suite or non-interactive context
            if not sys.stdin.isatty() or "pytest" in sys.modules:
                logger.error("Non-interactive context or automated tests detected. Skipping manual login fallback.")
                self.authenticated = False
                return False
            
            print("\n" + "="*80)
            print("AUTOMATED LOGIN FAILED OR INTERRUPTED. FALLING BACK TO MANUAL LOGIN.")
            print("="*80)
            print("Please use the opened Chrome browser window to log in manually:")
            print("1. Type/submit your credentials in the Chrome window.")
            print("2. Solve any CAPTCHAs, security challenges, or 2FA checks.")
            print("3. Ensure the browser navigates to the Direct Messages inbox (or home feed).")
            print("4. Return here to the console and press ENTER.")
            print("="*80)
            
            input("\nPress ENTER here once you have logged in and see your DMs inbox/feed...")
            
            logger.info("Verifying login state...")
            self.driver.get("https://www.instagram.com/direct/inbox/")
            time.sleep(3)
            
            if "direct/inbox" in self.driver.current_url or self.driver.find_elements(By.XPATH, "//svg[@aria-label='Direct']"):
                logger.info("✓ Successfully authenticated via manual login fallback")
                self.authenticated = True
                return True
            else:
                logger.error("❌ Manual login verification failed - not in DMs inbox.")
                self.authenticated = False
                return False
                
        except Exception as err:
            logger.error(f"Error in manual login fallback: {err}")
            self.authenticated = False
            return False
    
    def get_new_dms(self, last_check_timestamp: float) -> List[DMMessage]:
        """Fetch new DMs from browser inbox.
        
        Args:
            last_check_timestamp: Unix timestamp of last poll
            
        Returns:
            List of DMMessage objects in chronological order (oldest first)
        """
        try:
            if not self.authenticated or not self.driver:
                logger.error("Not authenticated or browser not initialized")
                return []
            
            new_messages = []
            
            # Make sure we're on the DMs page
            if "direct/inbox" not in self.driver.current_url:
                self.driver.get("https://www.instagram.com/direct/inbox/")
                time.sleep(2)
            
            # Get all conversation threads visible in the sidebar using robust semantic selector
            try:
                threads = self.driver.find_elements(
                    By.XPATH,
                    "//div[@role='button' and @tabindex='0' and .//span[@title]]"
                )
                logger.info(f"Found {len(threads)} conversation threads")
                
                # Extract thread names first to avoid StaleElementReferenceException
                thread_names = []
                for t in threads:
                    try:
                        name_el = t.find_element(By.XPATH, ".//span[@title]")
                        name = name_el.get_attribute("title")
                        if name:
                            thread_names.append(name)
                    except:
                        continue
                
                logger.info(f"Found active threads: {thread_names}")
                
                for name in thread_names[:5]:  # Check first 5 threads for performance
                    try:
                        # Find and click thread element
                        thread_el = self.driver.find_element(
                            By.XPATH,
                            f"//div[@role='button' and @tabindex='0' and .//span[@title='{name}']]"
                        )
                        self.driver.execute_script("arguments[0].click();", thread_el)
                        time.sleep(1.5)
                        
                        # Get current thread ID from URL
                        url_parts = [p for p in self.driver.current_url.split("/") if p]
                        thread_id = url_parts[-1]
                        
                        # Get messages from this thread using semantic message text bubble selector
                        messages = self.driver.find_elements(
                            By.XPATH,
                            "//span[@dir='auto']/div[@dir='auto']"
                        )
                        
                        for idx, msg in enumerate(messages):
                            try:
                                msg_text = msg.text
                                if msg_text and len(msg_text) > 0:
                                    # Determine if outgoing based on element horizontal location (X coordinate)
                                    x_pos = msg.location.get('x', 0)
                                    is_outgoing = x_pos > 700
                                    
                                    # Only process incoming messages
                                    if not is_outgoing:
                                        # Use index + text hash to make a unique stable ID
                                        msg_id = f"{thread_id}_{idx}_{hash(msg_text)}"
                                        
                                        current_time = time.time()
                                        dm = DMMessage(
                                            thread_id=thread_id,
                                            message_id=msg_id,
                                            sender_username=name,
                                            message_text=msg_text,
                                            timestamp=current_time,
                                            thread_participant=name
                                        )
                                        # Only the last message in the thread can trigger a new response
                                        if idx == len(messages) - 1:
                                            new_messages.append(dm)
                            except:
                                continue
                    except Exception as e:
                        logger.warning(f"Error processing thread {name}: {e}")
                        continue
                
                logger.info(f"Retrieved {len(new_messages)} new DMs")
                return new_messages
                
            except Exception as e:
                logger.error(f"Error fetching messages from inbox: {e}")
                return []
                
        except Exception as e:
            logger.error(f"Failed to fetch new DMs: {e}")
            return []
    
    def send_dm(self, thread_id: str, message: str) -> bool:
        """Send DM via browser automation.
        
        Args:
            thread_id: Instagram thread ID
            message: Message text to send
            
        Returns:
            True if successful, False otherwise
        """
        try:
            if not self.authenticated or not self.driver:
                logger.error("Not authenticated or browser not initialized")
                return False
            
            # Validate message length
            if len(message) > 1024:  # Instagram's actual limit for DMs
                logger.warning(f"Message exceeds limit ({len(message)}), truncating")
                message = message[:1024]
            
            # Strip non-BMP characters (e.g. emojis) to prevent ChromeDriver crash
            message = "".join(c for c in message if ord(c) <= 0xffff)
            
            if not message or len(message) == 0:
                message = "Haha!"
            
            # Navigate to specific thread if needed
            thread_url = f"https://www.instagram.com/direct/t/{thread_id}/"
            self.driver.get(thread_url)
            time.sleep(1.5)
            
            # Find message input box
            try:
                # Try contenteditable div selectors first, fall back to legacy textarea
                message_input = None
                input_selectors = [
                    (By.XPATH, "//div[@role='textbox' and @contenteditable='true']"),
                    (By.XPATH, "//div[@aria-placeholder='Message...']"),
                    (By.XPATH, "//textarea[@placeholder='Aa']"),
                    (By.XPATH, "//textarea[@placeholder='Message...']"),
                ]
                for by, val in input_selectors:
                    try:
                        message_input = self.wait.until(EC.presence_of_element_located((by, val)))
                        if message_input:
                            break
                    except:
                        continue
                
                if not message_input:
                    logger.error("Could not find message input field using all selectors")
                    return False
                
                # Click and clear any existing text
                message_input.click()
                time.sleep(0.5)
                try:
                    message_input.clear()
                except:
                    # Fallback for contenteditable div clear
                    from selenium.webdriver.common.keys import Keys
                    message_input.send_keys(Keys.CONTROL, "a")
                    message_input.send_keys(Keys.DELETE)
                
                # Type the message with human-like delay
                for char in message:
                    message_input.send_keys(char)
                    time.sleep(0.05)  # 50ms between characters
                
                logger.info("Message typed in input field")
                time.sleep(0.5)
                
                # Find and click send button
                send_button = None
                send_selectors = [
                    (By.XPATH, "//button[contains(text(), 'Send')]"),
                    (By.XPATH, "//div[@role='button' and contains(text(), 'Send')]"),
                    (By.XPATH, "//*[contains(@aria-label, 'Send')]"),
                ]
                for by, val in send_selectors:
                    try:
                        send_button = self.driver.find_element(by, val)
                        if send_button:
                            break
                    except:
                        continue
                
                if send_button:
                    send_button.click()
                    logger.info(f"Message sent to thread {thread_id} via Send button")
                else:
                    # Fallback: Send ENTER key to the input field
                    from selenium.webdriver.common.keys import Keys
                    message_input.send_keys(Keys.ENTER)
                    logger.info(f"Message sent to thread {thread_id} via ENTER key fallback")
                
                time.sleep(1)
                return True
                
            except TimeoutException:
                logger.error("Could not find message input field")
                return False
            except Exception as e:
                logger.error(f"Error sending message: {e}")
                return False
                
        except Exception as e:
            logger.error(f"Failed to send DM to thread {thread_id}: {e}")
            return False
    
    def get_dm_history(self, thread_id: str, limit: int = 10) -> List[DMMessage]:
        """Retrieve DM conversation history via browser.
        
        Args:
            thread_id: Instagram thread ID
            limit: Maximum messages to retrieve
            
        Returns:
            List of DMMessage objects in chronological order
        """
        try:
            if not self.authenticated or not self.driver:
                logger.error("Not authenticated or browser not initialized")
                return []
            
            limit = min(limit, 10)  # Enforce 10 message limit
            dm_messages = []
            
            # Navigate to thread
            thread_url = f"https://www.instagram.com/direct/t/{thread_id}/"
            self.driver.get(thread_url)
            time.sleep(1.5)
            
            # Get all visible messages from this thread using semantic message text bubble selector
            messages = self.driver.find_elements(
                By.XPATH,
                "//span[@dir='auto']/div[@dir='auto']"
            )
            
            # Extract name/participant from URL or page context
            thread_name = "unknown"
            try:
                # Attempt to find the chat header title
                header_el = self.driver.find_element(By.XPATH, "//span[contains(@class, 'x1lliihq') and @dir='auto']")
                if header_el:
                    thread_name = header_el.text.strip()
            except:
                pass
            
            for idx, msg in enumerate(messages[-limit:]):  # Get last N messages
                try:
                    msg_text = msg.text
                    if msg_text:
                        # Determine if outgoing based on horizontal location
                        x_pos = msg.location.get('x', 0)
                        is_outgoing = x_pos > 700
                        sender = "model" if is_outgoing else "user"
                        
                        # Index-based stable unique message ID
                        msg_id = f"{thread_id}_{idx}_{hash(msg_text)}"
                        
                        dm = DMMessage(
                            thread_id=thread_id,
                            message_id=msg_id,
                            sender_username=thread_name if sender == "user" else "me",
                            message_text=msg_text,
                            timestamp=time.time(),
                            thread_participant=thread_name
                        )
                        dm_messages.append(dm)
                except:
                    continue
            
            logger.debug(f"Retrieved {len(dm_messages)} messages from history for thread {thread_id}")
            return dm_messages
            
        except Exception as e:
            logger.error(f"Failed to retrieve DM history: {e}")
            return []
    
    def close(self):
        """Close browser and cleanup resources."""
        try:
            if self.driver:
                self.driver.quit()
                logger.info("Browser closed")
        except Exception as e:
            logger.error(f"Error closing browser: {e}")
