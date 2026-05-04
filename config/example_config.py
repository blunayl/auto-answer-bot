"""
Example configuration file for Web Automation Bot
Copy this file and modify for your specific websites
"""

from src.bot_controller import WebAutomationBot

def setup_example_website():
    """Example setup for a typical website"""
    bot = WebAutomationBot()
    
    # Example: Setup for a learning management system
    website_id = bot.add_website_config(
        name="learning-platform.com",
        url="https://learning-platform.com",
        login_url="https://learning-platform.com/login",
        username_selector="input[name='username']",
        password_selector="input[name='password']",
        login_button_selector="button[type='submit']"
    )
    
    # Add credentials
    bot.add_credentials("learning-platform.com", "student123", "securepassword")
    
    # Add form answers for a quiz
    bot.add_form_answer("learning-platform.com", "q1", "input[name='question1']", "A")
    bot.add_form_answer("learning-platform.com", "q2", "input[name='question2']", "B")
    bot.add_form_answer("learning-platform.com", "q3", "select[name='question3']", "Option C", "select")
    bot.add_form_answer("learning-platform.com", "agree", "input[name='terms']", "true", "checkbox")
    
    # Add video skipping configuration
    bot.add_video_config(
        "learning-platform.com", 
        video_selector="video, iframe[src*='youtube']", 
        skip_button_selector=".skip-button, .ytp-skip-ad-button",
        auto_skip_delay=3
    )
    
    print("Example website configuration completed!")

if __name__ == "__main__":
    setup_example_website()
