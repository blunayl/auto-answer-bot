"""
Browser profile management for Web Automation Bot
Provides persistent browser sessions and advanced configuration
"""

import os
import json
import tempfile
from typing import Dict, Optional, List
from selenium import webdriver
from selenium.webdriver.chrome.service import Service
from selenium.webdriver.chrome.options import Options
from webdriver_manager.chrome import ChromeDriverManager
from .logger_config import get_logger, LogPerformance

logger = get_logger()

class BrowserProfileManager:
    """Manage browser profiles and persistent sessions"""
    
    def __init__(self, profile_dir: str = None):
        self.profile_dir = profile_dir or os.path.join(os.path.dirname(os.path.dirname(__file__)), 'profiles')
        self.profiles = {}
        self.current_profile = None
        self.ensure_profile_directory()
    
    def ensure_profile_directory(self):
        """Ensure profile directory exists"""
        os.makedirs(self.profile_dir, exist_ok=True)
    
    def create_profile(self, profile_name: str, config: Dict = None) -> str:
        """Create a new browser profile"""
        profile_path = os.path.join(self.profile_dir, profile_name)
        os.makedirs(profile_path, exist_ok=True)
        
        # Save profile configuration
        profile_config = {
            'name': profile_name,
            'path': profile_path,
            'created_at': str(os.path.getctime(profile_path)),
            'config': config or {}
        }
        
        config_file = os.path.join(profile_path, 'profile_config.json')
        with open(config_file, 'w') as f:
            json.dump(profile_config, f, indent=2)
        
        self.profiles[profile_name] = profile_config
        logger.info(f"Created browser profile: {profile_name}")
        
        return profile_path
    
    def load_profile(self, profile_name: str) -> Optional[Dict]:
        """Load existing profile configuration"""
        profile_path = os.path.join(self.profile_dir, profile_name)
        config_file = os.path.join(profile_path, 'profile_config.json')
        
        if not os.path.exists(config_file):
            logger.warning(f"Profile config not found: {profile_name}")
            return None
        
        try:
            with open(config_file, 'r') as f:
                config = json.load(f)
            
            self.profiles[profile_name] = config
            return config
        except Exception as e:
            logger.error(f"Error loading profile {profile_name}: {e}")
            return None
    
    def list_profiles(self) -> List[str]:
        """List all available profiles"""
        profiles = []
        
        if os.path.exists(self.profile_dir):
            for item in os.listdir(self.profile_dir):
                profile_path = os.path.join(self.profile_dir, item)
                if os.path.isdir(profile_path):
                    config_file = os.path.join(profile_path, 'profile_config.json')
                    if os.path.exists(config_file):
                        profiles.append(item)
        
        return profiles
    
    def delete_profile(self, profile_name: str) -> bool:
        """Delete a browser profile"""
        profile_path = os.path.join(self.profile_dir, profile_name)
        
        if not os.path.exists(profile_path):
            logger.warning(f"Profile not found: {profile_name}")
            return False
        
        try:
            import shutil
            shutil.rmtree(profile_path)
            
            if profile_name in self.profiles:
                del self.profiles[profile_name]
            
            logger.info(f"Deleted profile: {profile_name}")
            return True
        except Exception as e:
            logger.error(f"Error deleting profile {profile_name}: {e}")
            return False

class AdvancedBrowserManager:
    """Advanced browser management with profiles and configurations"""
    
    def __init__(self, profile_manager: BrowserProfileManager = None):
        self.profile_manager = profile_manager or BrowserProfileManager()
        self.driver = None
        self.current_profile = None
        self.browser_configs = {}
    
    def create_driver_with_profile(self, profile_name: str, headless: bool = False, 
                                   custom_config: Dict = None) -> webdriver.Chrome:
        """Create Chrome driver with specific profile"""
        with LogPerformance(f"Creating driver with profile {profile_name}"):
            # Load or create profile
            profile_config = self.profile_manager.load_profile(profile_name)
            if not profile_config:
                profile_path = self.profile_manager.create_profile(profile_name, custom_config)
            else:
                profile_path = profile_config['path']
            
            # Setup Chrome options
            options = self._get_chrome_options(headless, profile_path, custom_config)
            
            # Create driver
            service = Service(ChromeDriverManager().install())
            driver = webdriver.Chrome(service=service, options=options)
            
            # Configure timeouts
            driver.set_page_load_timeout(30)
            driver.implicitly_wait(10)
            
            # Execute stealth scripts
            self._execute_stealth_scripts(driver)
            
            self.driver = driver
            self.current_profile = profile_name
            
            logger.info(f"Created Chrome driver with profile: {profile_name}")
            return driver
    
    def _get_chrome_options(self, headless: bool, profile_path: str, custom_config: Dict = None) -> Options:
        """Get Chrome options with profile configuration"""
        options = Options()
        
        # Profile settings
        options.add_argument(f'--user-data-dir={profile_path}')
        options.add_argument('--profile-directory=Default')
        
        # Headless mode
        if headless:
            options.add_argument('--headless=new')
        
        # Performance and compatibility
        options.add_argument('--no-sandbox')
        options.add_argument('--disable-dev-shm-usage')
        options.add_argument('--disable-gpu')
        options.add_argument('--disable-extensions')
        options.add_argument('--disable-plugins')
        options.add_argument('--disable-images')  # Faster loading
        
        # Anti-detection
        options.add_argument('--disable-blink-features=AutomationControlled')
        options.add_experimental_option("excludeSwitches", ["enable-automation"])
        options.add_experimental_option('useAutomationExtension', False)
        
        # User agent
        options.add_argument('--user-agent=Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36')
        
        # Window size
        options.add_argument('--window-size=1920,1080')
        
        # Custom configurations
        if custom_config:
            if 'proxy' in custom_config:
                proxy = custom_config['proxy']
                options.add_argument(f'--proxy-server={proxy}')
                logger.info(f"Using proxy: {proxy}")
            
            if 'disable_javascript' in custom_config and custom_config['disable_javascript']:
                options.add_argument('--disable-javascript')
                logger.info("JavaScript disabled")
            
            if 'custom_args' in custom_config:
                for arg in custom_config['custom_args']:
                    options.add_argument(arg)
        
        return options
    
    def _execute_stealth_scripts(self, driver: webdriver.Chrome):
        """Execute scripts to make browser less detectable"""
        stealth_scripts = [
            # Remove webdriver property
            "Object.defineProperty(navigator, 'webdriver', {get: () => undefined})",
            
            # Modify navigator plugins
            "Object.defineProperty(navigator, 'plugins', {get: () => [1, 2, 3, 4, 5]})",
            
            # Modify navigator languages
            "Object.defineProperty(navigator, 'languages', {get: () => ['en-US', 'en']})",
            
            # Modify chrome runtime
            "window.chrome = {runtime: {}}",
            
            # Modify permissions
            "const originalQuery = window.navigator.permissions.query; window.navigator.permissions.query = (parameters) => (parameters.name === 'notifications' ? Promise.resolve({state: Notification.permission}) : originalQuery(parameters))"
        ]
        
        for script in stealth_scripts:
            try:
                driver.execute_script(script)
            except Exception as e:
                logger.debug(f"Could not execute stealth script: {e}")
    
    def save_profile_state(self, profile_name: str = None):
        """Save current browser state to profile"""
        profile_name = profile_name or self.current_profile
        
        if not profile_name:
            logger.warning("No profile specified for saving state")
            return
        
        if not self.driver:
            logger.warning("No active driver to save state from")
            return
        
        try:
            # Save cookies
            profile_path = self.profile_manager.profiles[profile_name]['path']
            cookies_file = os.path.join(profile_path, 'cookies.json')
            
            cookies = self.driver.get_cookies()
            with open(cookies_file, 'w') as f:
                json.dump(cookies, f, indent=2)
            
            # Save localStorage
            local_storage = self.driver.execute_script("return localStorage;")
            if local_storage:
                ls_file = os.path.join(profile_path, 'local_storage.json')
                with open(ls_file, 'w') as f:
                    json.dump(local_storage, f, indent=2)
            
            # Save sessionStorage
            session_storage = self.driver.execute_script("return sessionStorage;")
            if session_storage:
                ss_file = os.path.join(profile_path, 'session_storage.json')
                with open(ss_file, 'w') as f:
                    json.dump(session_storage, f, indent=2)
            
            logger.info(f"Saved browser state to profile: {profile_name}")
            
        except Exception as e:
            logger.error(f"Error saving profile state: {e}")
    
    def load_profile_state(self, profile_name: str):
        """Load saved browser state from profile"""
        profile_config = self.profile_manager.load_profile(profile_name)
        if not profile_config:
            logger.error(f"Profile not found: {profile_name}")
            return
        
        profile_path = profile_config['path']
        
        if not self.driver:
            logger.warning("No active driver to load state into")
            return
        
        try:
            # Load cookies
            cookies_file = os.path.join(profile_path, 'cookies.json')
            if os.path.exists(cookies_file):
                with open(cookies_file, 'r') as f:
                    cookies = json.load(f)
                
                for cookie in cookies:
                    try:
                        self.driver.add_cookie(cookie)
                    except Exception as e:
                        logger.debug(f"Could not add cookie: {e}")
            
            # Load localStorage
            ls_file = os.path.join(profile_path, 'local_storage.json')
            if os.path.exists(ls_file):
                with open(ls_file, 'r') as f:
                    local_storage = json.load(f)
                
                for key, value in local_storage.items():
                    try:
                        self.driver.execute_script(f"localStorage.setItem('{key}', '{value}')")
                    except Exception as e:
                        logger.debug(f"Could not set localStorage item: {e}")
            
            logger.info(f"Loaded browser state from profile: {profile_name}")
            
        except Exception as e:
            logger.error(f"Error loading profile state: {e}")
    
    def create_temp_profile(self, config: Dict = None) -> str:
        """Create a temporary profile for one-time use"""
        temp_name = f"temp_{os.getpid()}_{int(time.time())}"
        profile_path = self.profile_manager.create_profile(temp_name, config)
        return temp_name
    
    def cleanup_temp_profiles(self):
        """Clean up temporary profiles"""
        profiles = self.profile_manager.list_profiles()
        
        for profile_name in profiles:
            if profile_name.startswith('temp_'):
                try:
                    self.profile_manager.delete_profile(profile_name)
                    logger.debug(f"Cleaned up temp profile: {profile_name}")
                except Exception as e:
                    logger.debug(f"Could not clean up temp profile {profile_name}: {e}")
    
    def close_driver(self):
        """Close the current driver and save state"""
        if self.driver:
            if self.current_profile:
                self.save_profile_state()
            
            self.driver.quit()
            self.driver = None
            self.current_profile = None
            logger.info("Browser driver closed")
    
    def get_browser_info(self) -> Dict:
        """Get information about current browser session"""
        if not self.driver:
            return {"status": "No active driver"}
        
        try:
            info = {
                "status": "Active",
                "current_url": self.driver.current_url,
                "title": self.driver.title,
                "window_size": self.driver.get_window_size(),
                "profile": self.current_profile,
                "cookies_count": len(self.driver.get_cookies())
            }
            
            # Get user agent
            info["user_agent"] = self.driver.execute_script("return navigator.userAgent")
            
            return info
        except Exception as e:
            return {"status": f"Error: {e}"}

# Global browser manager instance
browser_manager = AdvancedBrowserManager()

def get_browser_manager() -> AdvancedBrowserManager:
    """Get the global browser manager instance"""
    return browser_manager
