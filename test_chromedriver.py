#!/usr/bin/env python
"""Test script to verify ChromeDriver and Selenium setup."""

import sys
import logging

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

def test_selenium_installation():
    """Test if Selenium is installed."""
    try:
        import selenium
        logger.info(f"✓ Selenium installed: version {selenium.__version__}")
        return True
    except ImportError:
        logger.error("✗ Selenium not installed. Run: pip install selenium")
        return False

def test_webdriver_manager():
    """Test if webdriver-manager is installed."""
    try:
        from webdriver_manager.chrome import ChromeDriverManager
        logger.info("✓ webdriver-manager installed")
        return True
    except ImportError:
        logger.error("✗ webdriver-manager not installed. Run: pip install webdriver-manager")
        return False

def test_chrome_browser():
    """Test if Chrome browser is installed."""
    import subprocess
    try:
        result = subprocess.run(
            ["reg", "query", "HKEY_LOCAL_MACHINE\\SOFTWARE\\Google\\Chrome\\Binaries"],
            capture_output=True,
            timeout=5
        )
        if result.returncode == 0:
            logger.info("✓ Google Chrome detected in registry")
            return True
        else:
            logger.warning("⚠ Chrome not found in registry (may still be installed)")
            return True
    except Exception as e:
        logger.warning(f"⚠ Could not verify Chrome installation: {e}")
        logger.info("  → Ensure Google Chrome is installed from google.com/chrome")
        return True

def test_undetected_chromedriver():
    """Test if undetected-chromedriver is available."""
    try:
        import undetected_chromedriver
        logger.info("✓ undetected-chromedriver available (optional enhancement)")
        return True
    except ImportError:
        logger.info("ℹ undetected-chromedriver not installed (will use regular driver - OK)")
        return True

def test_chromedriver_auto_download():
    """Test if webdriver-manager can download ChromeDriver."""
    try:
        from webdriver_manager.chrome import ChromeDriverManager
        logger.info("Attempting to auto-download ChromeDriver...")
        driver_path = ChromeDriverManager().install()
        logger.info(f"✓ ChromeDriver downloaded successfully: {driver_path}")
        return True
    except Exception as e:
        logger.error(f"✗ Failed to download ChromeDriver: {e}")
        return False

def test_basic_webdriver():
    """Test if basic WebDriver can initialize."""
    try:
        from selenium import webdriver
        from selenium.webdriver.common.by import By
        
        logger.info("Attempting to initialize Chrome WebDriver...")
        
        options = webdriver.ChromeOptions()
        options.add_argument("--headless=new")
        options.add_argument("--no-sandbox")
        options.add_argument("--disable-dev-shm-usage")
        
        driver = webdriver.Chrome(options=options)
        logger.info("✓ Chrome WebDriver initialized successfully")
        
        # Test basic navigation
        driver.get("https://www.google.com")
        title = driver.title
        logger.info(f"✓ Successfully navigated to: {title}")
        
        driver.quit()
        return True
    except Exception as e:
        logger.error(f"✗ Failed to initialize WebDriver: {e}")
        return False

def main():
    """Run all tests."""
    logger.info("=" * 70)
    logger.info("ChromeDriver & Selenium Setup Verification")
    logger.info("=" * 70)
    
    tests = [
        ("Selenium Installation", test_selenium_installation),
        ("Webdriver-Manager", test_webdriver_manager),
        ("Google Chrome Browser", test_chrome_browser),
        ("Undetected-ChromeDriver (optional)", test_undetected_chromedriver),
        ("ChromeDriver Auto-Download", test_chromedriver_auto_download),
        ("Basic WebDriver Test", test_basic_webdriver),
    ]
    
    results = []
    for test_name, test_func in tests:
        logger.info(f"\nTesting: {test_name}")
        logger.info("-" * 70)
        try:
            result = test_func()
            results.append((test_name, result))
        except Exception as e:
            logger.error(f"✗ Test failed with exception: {e}")
            results.append((test_name, False))
    
    # Summary
    logger.info("\n" + "=" * 70)
    logger.info("SUMMARY")
    logger.info("=" * 70)
    
    passed = sum(1 for _, result in results if result)
    total = len(results)
    
    for test_name, result in results:
        status = "✓ PASS" if result else "✗ FAIL"
        logger.info(f"{status}: {test_name}")
    
    logger.info(f"\nResult: {passed}/{total} tests passed")
    
    if passed == total:
        logger.info("\n✅ All tests passed! Bot is ready to run.")
        logger.info("Next step: python main.py")
        return 0
    else:
        logger.warning("\n⚠ Some tests failed. Fix issues above before running bot.")
        return 1

if __name__ == "__main__":
    sys.exit(main())
