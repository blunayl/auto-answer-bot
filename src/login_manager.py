from selenium import webdriver
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from selenium.webdriver.chrome.service import Service
from selenium.webdriver.chrome.options import Options
from webdriver_manager.chrome import ChromeDriverManager
import time
import logging
from .database import DatabaseManager

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

class LoginManager:
    def __init__(self, db_manager, headless=False):
        self.db = db_manager
        self.headless = headless
        self.driver = None
        self.wait = None
        
    def setup_driver(self):
        """Setup Chrome WebDriver with appropriate options"""
        options = Options()
        if self.headless:
            options.add_argument('--headless')
        options.add_argument('--no-sandbox')
        options.add_argument('--disable-dev-shm-usage')
        options.add_argument('--disable-blink-features=AutomationControlled')
        options.add_experimental_option("excludeSwitches", ["enable-automation"])
        options.add_experimental_option('useAutomationExtension', False)
        
        # Set user agent to appear more like a real browser
        options.add_argument('--user-agent=Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/91.0.4472.124 Safari/537.36')
        
        service = Service(ChromeDriverManager().install())
        self.driver = webdriver.Chrome(service=service, options=options)
        
        # Set timeouts
        self.driver.set_page_load_timeout(30)
        self.wait = WebDriverWait(self.driver, 10)
        
        # Execute script to remove webdriver property
        self.driver.execute_script("Object.defineProperty(navigator, 'webdriver', {get: () => undefined})")
        
        logger.info("WebDriver setup completed")
    
    def login_to_website(self, website_name):
        """Login to a website using stored credentials"""
        try:
            # Get website configuration
            website_config = self.db.get_website(website_name)
            if not website_config:
                logger.error(f"Website '{website_name}' not found in database")
                return False
            
            website_id, url, login_url, username_selector, password_selector, login_button_selector = website_config
            
            # Get credentials
            username, password = self.db.get_credentials(website_id)
            if not username or not password:
                logger.error(f"No credentials found for website '{website_name}'")
                return False
            
            if not self.driver:
                self.setup_driver()
            
            # Navigate to login page
            target_url = login_url if login_url else url
            logger.info(f"Navigating to {target_url}")
            self.driver.get(target_url)
            
            # Wait for page to load
            time.sleep(2)
            
            # Fill in username
            if username_selector:
                try:
                    username_field = self.wait.until(
                        EC.presence_of_element_located((By.CSS_SELECTOR, username_selector))
                    )
                    username_field.clear()
                    username_field.send_keys(username)
                    logger.info("Username entered successfully")
                except Exception as e:
                    logger.warning(f"Could not find username field with selector '{username_selector}': {e}")
                    # Try common selectors
                    self._try_common_username_selectors(username)
            else:
                self._try_common_username_selectors(username)
            
            # Fill in password
            if password_selector:
                try:
                    password_field = self.wait.until(
                        EC.presence_of_element_located((By.CSS_SELECTOR, password_selector))
                    )
                    password_field.clear()
                    password_field.send_keys(password)
                    logger.info("Password entered successfully")
                except Exception as e:
                    logger.warning(f"Could not find password field with selector '{password_selector}': {e}")
                    # Try common selectors
                    self._try_common_password_selectors(password)
            else:
                self._try_common_password_selectors(password)
            
            # Click login button
            if login_button_selector:
                try:
                    login_button = self.wait.until(
                        EC.element_to_be_clickable((By.CSS_SELECTOR, login_button_selector))
                    )
                    login_button.click()
                    logger.info("Login button clicked successfully")
                except Exception as e:
                    logger.warning(f"Could not click login button with selector '{login_button_selector}': {e}")
                    # Try common login button selectors
                    self._try_common_login_selectors()
            else:
                self._try_common_login_selectors()
            
            # Wait for login to complete
            time.sleep(3)
            
            # Check if login was successful
            if self._check_login_success():
                logger.info(f"Successfully logged into {website_name}")
                return True
            else:
                logger.error(f"Login to {website_name} may have failed")
                return False
                
        except Exception as e:
            logger.error(f"Error during login to {website_name}: {e}")
            return False
    
    def _try_common_username_selectors(self, username):
        """Try common username field selectors"""
        common_selectors = [
            'input[name="username"]',
            'input[name="email"]',
            'input[type="email"]',
            'input[type="text"][placeholder*="username" i]',
            'input[type="text"][placeholder*="email" i]',
            'input[id*="username" i]',
            'input[id*="email" i]',
            'input[class*="username" i]',
            'input[class*="email" i]'
        ]
        
        for selector in common_selectors:
            try:
                username_field = self.driver.find_element(By.CSS_SELECTOR, selector)
                username_field.clear()
                username_field.send_keys(username)
                logger.info(f"Username entered using selector: {selector}")
                return True
            except:
                continue
        
        logger.warning("Could not find username field with common selectors")
        return False
    
    def _try_common_password_selectors(self, password):
        """Try common password field selectors"""
        common_selectors = [
            'input[name="password"]',
            'input[type="password"]',
            'input[id*="password" i]',
            'input[class*="password" i]'
        ]
        
        for selector in common_selectors:
            try:
                password_field = self.driver.find_element(By.CSS_SELECTOR, selector)
                password_field.clear()
                password_field.send_keys(password)
                logger.info(f"Password entered using selector: {selector}")
                return True
            except:
                continue
        
        logger.warning("Could not find password field with common selectors")
        return False
    
    def _try_common_login_selectors(self):
        """Try common login button selectors"""
        common_selectors = [
            'button[type="submit"]',
            'input[type="submit"]',
            'button:contains("Login")',
            'button:contains("Sign In")',
            'button:contains("Log In")',
            'button[class*="login" i]',
            'button[class*="submit" i]',
            'a:contains("Login")',
            'a:contains("Sign In")'
        ]
        
        for selector in common_selectors:
            try:
                if ':contains(' in selector:
                    # Handle text-based selectors
                    text = selector.split(':contains("')[1].split('")')[0]
                    elements = self.driver.find_elements(By.TAG_NAME, 'button')
                    for element in elements:
                        if text.lower() in element.text.lower():
                            element.click()
                            logger.info(f"Login button clicked using text: {text}")
                            return True
                    
                    elements = self.driver.find_elements(By.TAG_NAME, 'input')
                    for element in elements:
                        if element.get_attribute('type') == 'submit' and text.lower() in element.get_attribute('value', '').lower():
                            element.click()
                            logger.info(f"Login button clicked using input value: {text}")
                            return True
                else:
                    login_button = self.driver.find_element(By.CSS_SELECTOR, selector)
                    login_button.click()
                    logger.info(f"Login button clicked using selector: {selector}")
                    return True
            except:
                continue
        
        logger.warning("Could not find login button with common selectors")
        return False
    
    def _check_login_success(self):
        """Check if login was successful by looking for common indicators"""
        try:
            # Check for common login failure indicators
            error_indicators = [
                'error', 'invalid', 'incorrect', 'failed', 'wrong'
            ]
            
            page_source = self.driver.page_source.lower()
            for indicator in error_indicators:
                if indicator in page_source:
                    logger.warning(f"Login may have failed - found '{indicator}' on page")
                    return False
            
            # Check for common success indicators
            success_indicators = [
                'dashboard', 'welcome', 'logout', 'profile', 'settings'
            ]
            
            for indicator in success_indicators:
                if indicator in page_source:
                    logger.info(f"Login appears successful - found '{indicator}' on page")
                    return True
            
            # If no clear indicators, assume success if URL changed
            current_url = self.driver.current_url
            if 'login' not in current_url.lower():
                logger.info("Login appears successful - URL changed away from login page")
                return True
            
            return True  # Default to success if no clear failure indicators
            
        except Exception as e:
            logger.warning(f"Could not verify login success: {e}")
            return True  # Assume success if we can't verify
    
    def close_driver(self):
        """Close the WebDriver"""
        if self.driver:
            self.driver.quit()
            self.driver = None
            logger.info("WebDriver closed")
