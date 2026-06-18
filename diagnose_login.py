import os
import sys
import time
import logging
from selenium import webdriver
from selenium.webdriver.common.by import By

logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(levelname)s - %(message)s')
logger = logging.getLogger(__name__)

def diagnose():
    logger.info("Initializing browser...")
    options = webdriver.ChromeOptions()
    options.add_argument("--no-sandbox")
    options.add_argument("--disable-dev-shm-usage")
    options.add_argument("--window-size=1280,800")
    
    # Add realistic user agent
    options.add_argument("user-agent=Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36")
    
    driver = None
    try:
        from webdriver_manager.chrome import ChromeDriverManager
        from selenium.webdriver.chrome.service import Service
        service = Service(ChromeDriverManager().install())
        driver = webdriver.Chrome(service=service, options=options)
    except Exception as e:
        logger.warning(f"webdriver-manager failed to initialize: {e}. Trying default Chrome initiation.")
        try:
            driver = webdriver.Chrome(options=options)
        except Exception as err:
            logger.critical(f"Failed to initialize Chrome: {err}")
            return

    try:
        url = "https://www.instagram.com/accounts/login/"
        logger.info(f"Navigating to {url}...")
        driver.get(url)
        
        logger.info("Waiting 10 seconds for page to load fully...")
        time.sleep(10)
        
        # Take a screenshot
        screenshot_path = "login_page_diagnostic.png"
        driver.save_screenshot(screenshot_path)
        logger.info(f"Screenshot saved to {os.path.abspath(screenshot_path)}")
        
        # Save HTML page source
        html_path = "login_page_diagnostic.html"
        with open(html_path, "w", encoding="utf-8") as f:
            f.write(driver.page_source)
        logger.info(f"HTML source saved to {os.path.abspath(html_path)}")
        
        # Print page title
        logger.info(f"Page Title: {driver.title}")
        
        # List all input fields
        inputs = driver.find_elements(By.TAG_NAME, "input")
        logger.info(f"Found {len(inputs)} input fields:")
        for idx, inp in enumerate(inputs):
            name = inp.get_attribute("name") or "None"
            type_attr = inp.get_attribute("type") or "None"
            placeholder = inp.get_attribute("placeholder") or "None"
            aria_label = inp.get_attribute("aria-label") or "None"
            id_attr = inp.get_attribute("id") or "None"
            class_attr = inp.get_attribute("class") or "None"
            logger.info(f"  Input {idx}: id={id_attr}, name={name}, type={type_attr}, placeholder='{placeholder}', aria-label='{aria_label}', class='{class_attr}'")
            
        # List all buttons
        buttons = driver.find_elements(By.TAG_NAME, "button")
        logger.info(f"Found {len(buttons)} buttons:")
        for idx, btn in enumerate(buttons):
            text = btn.text.strip().replace("\n", " ") or "None"
            type_attr = btn.get_attribute("type") or "None"
            class_attr = btn.get_attribute("class") or "None"
            logger.info(f"  Button {idx}: text='{text}', type={type_attr}, class='{class_attr}'")
            
        # Find potential cookie dialogue buttons
        logger.info("Searching for cookie or consent keywords in button texts...")
        for btn in buttons:
            text = btn.text.lower()
            if any(kw in text for kw in ["cookie", "accept", "consent", "agree", "allow", "decline", "manage"]):
                logger.info(f"  → Found potential cookie button: text='{btn.text.strip()}' class='{btn.get_attribute('class')}'")

    except Exception as e:
        logger.error(f"Error during diagnosis: {e}")
    finally:
        if driver:
            logger.info("Closing browser...")
            driver.quit()

if __name__ == "__main__":
    diagnose()
