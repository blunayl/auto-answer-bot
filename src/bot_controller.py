import time
import logging
import argparse
from dotenv import load_dotenv
from .database import DatabaseManager
from .login_manager import LoginManager
from .form_submitter import FormSubmitter
from .video_skipper import VideoSkipper

load_dotenv()

logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(name)s - %(levelname)s - %(message)s')
logger = logging.getLogger(__name__)

class WebAutomationBot:
    def __init__(self, headless=False):
        self.db = DatabaseManager()
        self.login_manager = LoginManager(self.db, headless=headless)
        self.driver = None
        self.form_submitter = None
        self.video_skipper = None
        
    def setup(self):
        """Setup the bot and initialize components"""
        try:
            logger.info("Setting up Web Automation Bot...")
            self.login_manager.setup_driver()
            self.driver = self.login_manager.driver
            self.form_submitter = FormSubmitter(self.db, self.driver)
            self.video_skipper = VideoSkipper(self.db, self.driver)
            logger.info("Bot setup completed successfully")
            return True
        except Exception as e:
            logger.error(f"Error setting up bot: {e}")
            return False
    
    def run_automation(self, website_name, skip_login=False, skip_forms=False, skip_videos=False):
        """Run complete automation for a website"""
        try:
            logger.info(f"Starting automation for website: {website_name}")
            
            if not self.driver:
                if not self.setup():
                    return False
            
            # Step 1: Login (if not skipped)
            if not skip_login:
                logger.info("Step 1: Attempting login...")
                login_success = self.login_manager.login_to_website(website_name)
                if not login_success:
                    logger.error("Login failed. Stopping automation.")
                    return False
                logger.info("Login successful!")
            else:
                logger.info("Step 1: Skipping login as requested")
            
            # Step 2: Fill forms (if not skipped)
            if not skip_forms:
                logger.info("Step 2: Auto-filling forms...")
                form_success = self.form_submitter.auto_fill_forms(website_name)
                if not form_success:
                    logger.warning("Form filling had issues, but continuing...")
                else:
                    logger.info("Form filling completed!")
                    
                # Wait for form submission to complete
                self.form_submitter.wait_for_form_completion()
            else:
                logger.info("Step 2: Skipping form filling as requested")
            
            # Step 3: Skip videos (if not skipped)
            if not skip_videos:
                logger.info("Step 3: Starting video skipper...")
                video_success = self.video_skipper.skip_videos(website_name)
                if not video_success:
                    logger.warning("Video skipping had issues, but continuing...")
                else:
                    logger.info("Video skipping completed!")
            else:
                logger.info("Step 3: Skipping video skipping as requested")
            
            logger.info(f"Automation completed for {website_name}")
            return True
            
        except Exception as e:
            logger.error(f"Error during automation: {e}")
            return False
    
    def cleanup(self):
        """Clean up resources"""
        try:
            if self.login_manager:
                self.login_manager.close_driver()
            logger.info("Bot cleanup completed")
        except Exception as e:
            logger.error(f"Error during cleanup: {e}")
    
    def add_website_config(self, name, url, login_url=None, username_selector=None, 
                          password_selector=None, login_button_selector=None):
        """Add website configuration"""
        try:
            website_id = self.db.add_website(
                name, url, login_url, username_selector, 
                password_selector, login_button_selector
            )
            logger.info(f"Added website configuration for '{name}' with ID: {website_id}")
            return website_id
        except Exception as e:
            logger.error(f"Error adding website configuration: {e}")
            return None
    
    def add_credentials(self, website_name, username, password):
        """Add credentials for a website"""
        try:
            website_config = self.db.get_website(website_name)
            if not website_config:
                logger.error(f"Website '{website_name}' not found")
                return None
            
            website_id = website_config[0]
            cred_id = self.db.add_credentials(website_id, username, password)
            logger.info(f"Added credentials for '{website_name}' with ID: {cred_id}")
            return cred_id
        except Exception as e:
            logger.error(f"Error adding credentials: {e}")
            return None
    
    def add_form_answer(self, website_name, field_name, field_selector, answer_value, answer_type='text'):
        """Add form answer for a website"""
        try:
            website_config = self.db.get_website(website_name)
            if not website_config:
                logger.error(f"Website '{website_name}' not found")
                return None
            
            website_id = website_config[0]
            answer_id = self.db.add_form_answer(website_id, field_name, field_selector, answer_value, answer_type)
            logger.info(f"Added form answer for '{website_name}' with ID: {answer_id}")
            return answer_id
        except Exception as e:
            logger.error(f"Error adding form answer: {e}")
            return None
    
    def add_video_config(self, website_name, video_selector=None, skip_button_selector=None, auto_skip_delay=5):
        """Add video configuration for a website"""
        try:
            website_config = self.db.get_website(website_name)
            if not website_config:
                logger.error(f"Website '{website_name}' not found")
                return None
            
            website_id = website_config[0]
            config_id = self.db.add_video_config(website_id, video_selector, skip_button_selector, auto_skip_delay)
            logger.info(f"Added video configuration for '{website_name}' with ID: {config_id}")
            return config_id
        except Exception as e:
            logger.error(f"Error adding video configuration: {e}")
            return None
    
    def list_websites(self):
        """List all configured websites"""
        try:
            websites = self.db.get_all_websites()
            if not websites:
                logger.info("No websites configured")
                return []
            
            logger.info("Configured websites:")
            for website in websites:
                logger.info(f"  - {website[1]} ({website[2]})")
            return websites
        except Exception as e:
            logger.error(f"Error listing websites: {e}")
            return []

def main():
    """Main function for command line interface"""
    parser = argparse.ArgumentParser(description='Web Automation Bot')
    parser.add_argument('--website', '-w', required=True, help='Website name to automate')
    parser.add_argument('--skip-login', action='store_true', help='Skip login step')
    parser.add_argument('--skip-forms', action='store_true', help='Skip form filling step')
    parser.add_argument('--skip-videos', action='store_true', help='Skip video skipping step')
    parser.add_argument('--headless', action='store_true', help='Run in headless mode')
    parser.add_argument('--setup-only', action='store_true', help='Only setup configuration (interactive)')
    
    args = parser.parse_args()
    
    bot = WebAutomationBot(headless=args.headless)
    
    try:
        if args.setup_only:
            # Interactive setup mode
            print("=== Web Automation Bot Setup ===")
            
            # Get website details
            name = input("Enter website name: ")
            url = input("Enter website URL: ")
            login_url = input("Enter login URL (optional, press Enter to skip): ") or None
            username_selector = input("Enter username selector (optional): ") or None
            password_selector = input("Enter password selector (optional): ") or None
            login_button_selector = input("Enter login button selector (optional): ") or None
            
            # Add website
            website_id = bot.add_website_config(
                name, url, login_url, username_selector, 
                password_selector, login_button_selector
            )
            
            if website_id:
                # Get credentials
                username = input("Enter username: ")
                password = input("Enter password: ")
                bot.add_credentials(name, username, password)
                
                # Ask for form answers
                add_forms = input("Add form answers? (y/n): ").lower() == 'y'
                if add_forms:
                    while True:
                        field_name = input("Enter field name (or 'done' to finish): ")
                        if field_name.lower() == 'done':
                            break
                        field_selector = input("Enter field selector (optional): ") or None
                        answer_value = input("Enter answer value: ")
                        answer_type = input("Enter answer type (text/select/checkbox/radio/file, default: text): ") or 'text'
                        bot.add_form_answer(name, field_name, field_selector, answer_value, answer_type)
                
                # Ask for video config
                add_video = input("Add video skipping configuration? (y/n): ").lower() == 'y'
                if add_video:
                    video_selector = input("Enter video selector (optional): ") or None
                    skip_button_selector = input("Enter skip button selector (optional): ") or None
                    auto_skip_delay = input("Enter auto-skip delay in seconds (default: 5): ") or 5
                    try:
                        auto_skip_delay = int(auto_skip_delay)
                    except:
                        auto_skip_delay = 5
                    bot.add_video_config(name, video_selector, skip_button_selector, auto_skip_delay)
                
                print(f"Setup completed for {name}!")
            else:
                print("Setup failed!")
        else:
            # Run automation
            success = bot.run_automation(
                args.website, 
                skip_login=args.skip_login,
                skip_forms=args.skip_forms,
                skip_videos=args.skip_videos
            )
            
            if success:
                print(f"Automation completed successfully for {args.website}")
            else:
                print(f"Automation failed for {args.website}")
    
    except KeyboardInterrupt:
        logger.info("Automation interrupted by user")
    except Exception as e:
        logger.error(f"Unexpected error: {e}")
    finally:
        bot.cleanup()

if __name__ == "__main__":
    main()
