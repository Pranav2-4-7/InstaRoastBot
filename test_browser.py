"""Quick test script to debug browser automation issues."""

import logging
from selenium import webdriver
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
import time

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

try:
    logger.info("Starting browser test...")
    
    options = webdriver.ChromeOptions()
    options.add_argument("--window-size=1920,1080")
    options.add_argument("user-agent=Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36")
    
    logger.info("Creating WebDriver...")
    driver = webdriver.Chrome(options=options)
    
    logger.info("Navigating to Instagram login...")
    driver.get("https://www.instagram.com/accounts/login/")
    
    logger.info("Waiting 10 seconds for page to load...")
    time.sleep(10)
    
    logger.info(f"Page title: {driver.title}")
    logger.info(f"Page URL: {driver.current_url}")
    
    # Try to find inputs
    inputs = driver.find_elements(By.TAG_NAME, "input")
    logger.info(f"Found {len(inputs)} input fields")
    
    for i, inp in enumerate(inputs):
        placeholder = inp.get_attribute("placeholder")
        name = inp.get_attribute("name")
        input_type = inp.get_attribute("type")
        logger.info(f"  Input {i}: type={input_type}, name={name}, placeholder={placeholder}")
    
    logger.info("Test completed successfully!")
    driver.quit()
    
except Exception as e:
    logger.error(f"Error during test: {e}")
    import traceback
    traceback.print_exc()
