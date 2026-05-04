"""
Configuration for learn.share.com.et - Share eLearning Platform
Moodle-based learning management system
"""

from src.bot_controller import WebAutomationBot
from src.logger_config import get_logger

logger = get_logger()

def setup_learn_share_com_et(username=None, password=None):
    """Setup configuration for learn.share.com.et"""
    
    bot = WebAutomationBot()
    
    # Website configuration for Moodle LMS
    website_id = bot.add_website_config(
        name="learn.share.com.et",
        url="https://learn.share.com.et",
        login_url="https://learn.share.com.et/login/index.php",
        # Moodle-specific selectors
        username_selector="input[name='username']",
        password_selector="input[name='password']",
        login_button_selector="button[type='submit'], input[type='submit']"
    )
    
    if website_id:
        logger.info("✅ learn.share.com.et website configuration created")
        
        # Add credentials if provided
        if username and password:
            cred_id = bot.add_credentials("learn.share.com.et", username, password)
            if cred_id:
                logger.info("✅ Credentials added for learn.share.com.et")
            else:
                logger.error("❌ Failed to add credentials")
                return False
        
        # Add common Moodle form field configurations
        moodle_form_fields = [
            # Quiz/Assignment fields
            ("quiz_answer", "input[name*='answer']", "Default Answer"),
            ("assignment_text", "textarea[name*='text']", "Assignment text here"),
            ("forum_post", "textarea[name*='message']", "Forum post content"),
            
            # Profile fields
            ("first_name", "input[name='firstname']", "John"),
            ("last_name", "input[name='lastname']", "Doe"),
            ("email", "input[name='email']", "user@example.com"),
            ("city", "input[name='city']", "Addis Ababa"),
            ("country", "select[name='country']", "ET", "select"),
            
            # Common form fields
            ("description", "textarea[name*='description']", "Description here"),
            ("title", "input[name*='title']", "Title here"),
            ("content", "textarea[name*='content']", "Content here"),
        ]
        
        for field_name, selector, value, *field_type in moodle_form_fields:
            answer_type = field_type[0] if field_type else "text"
            bot.add_form_answer("learn.share.com.et", field_name, selector, value, answer_type)
        
        # Video skipping configuration for Moodle
        bot.add_video_config(
            "learn.share.com.et",
            # Moodle video selectors
            video_selector="video, iframe[src*='youtube'], iframe[src*='vimeo'], .video-js, .mediaplugin",
            # Common skip buttons
            skip_button_selector=".skip-button, .ytp-skip-ad-button, .close-button, .hide, .dismiss",
            auto_skip_delay=3
        )
        
        logger.info("✅ Moodle form fields and video skipping configured")
        return True
    
    else:
        logger.error("❌ Failed to create website configuration")
        return False

def interactive_setup():
    """Interactive setup for learn.share.com.et"""
    print("🎓 Setup for Share eLearning (learn.share.com.et)")
    print("=" * 50)
    print()
    
    print("This appears to be a Moodle-based learning management system.")
    print("The bot will be configured to handle:")
    print("• Login with username/password")
    print("• Quiz and assignment forms")
    print("• Forum posts and discussions")
    print("• Video content skipping")
    print()
    
    # Get credentials
    username = input("Enter your username: ").strip()
    if not username:
        print("❌ Username is required!")
        return False
    
    password = input("Enter your password: ").strip()
    if not password:
        print("❌ Password is required!")
        return False
    
    # Setup the configuration
    success = setup_learn_share_com_et(username, password)
    
    if success:
        print()
        print("🎉 Configuration completed successfully!")
        print()
        print("You can now run the bot with:")
        print("python main.py --website \"learn.share.com.et\"")
        print()
        print("Or use the quick start menu:")
        print("python quick_start.py")
    else:
        print("❌ Configuration failed!")
    
    return success

if __name__ == "__main__":
    interactive_setup()
