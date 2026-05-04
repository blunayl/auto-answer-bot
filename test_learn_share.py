#!/usr/bin/env python3
"""
Test script for learn.share.com.et login and functionality
"""

import sys
import os
import time

# Add src directory to path
sys.path.insert(0, os.path.join(os.path.dirname(__file__), 'src'))

from src.bot_controller import WebAutomationBot
from src.logger_config import get_logger

logger = get_logger()

def test_login():
    """Test login functionality for learn.share.com.et"""
    print("🧪 Testing learn.share.com.et Login")
    print("=" * 40)
    
    # Get credentials from user
    username = input("Enter your username: ").strip()
    password = input("Enter your password: ").strip()
    
    if not username or not password:
        print("❌ Username and password are required!")
        return False
    
    # Setup bot
    bot = WebAutomationBot(headless=False)  # Show browser for testing
    
    try:
        # Setup website configuration
        from config.learn_share_com_et import setup_learn_share_com_et
        success = setup_learn_share_com_et(username, password)
        
        if not success:
            print("❌ Failed to setup website configuration")
            return False
        
        # Setup bot and test login
        print("\n🚀 Starting login test...")
        bot.setup()
        
        # Test login only
        login_success = bot.login_manager.login_to_website("learn.share.com.et")
        
        if login_success:
            print("✅ Login successful!")
            
            # Show current page info
            print(f"Current URL: {bot.driver.current_url}")
            print(f"Page title: {bot.driver.title}")
            
            # Check if we're logged in (Moodle indicators)
            page_source = bot.driver.page_source.lower()
            moodle_indicators = ['dashboard', 'my courses', 'logout', 'profile', 'calendar']
            
            found_indicators = []
            for indicator in moodle_indicators:
                if indicator in page_source:
                    found_indicators.append(indicator)
            
            if found_indicators:
                print(f"✅ Moodle indicators found: {', '.join(found_indicators)}")
                
                # Wait a bit to see the page
                print("\n👀 Login page loaded. You can inspect the page...")
                input("Press Enter to continue...")
                
                return True
            else:
                print("⚠️  Login may have succeeded but no Moodle indicators found")
                input("Press Enter to continue...")
                return True
        else:
            print("❌ Login failed!")
            return False
            
    except Exception as e:
        print(f"❌ Error during login test: {e}")
        logger.log_exception("Login test error", e)
        return False
    
    finally:
        bot.cleanup()

def test_form_detection():
    """Test form field detection on the platform"""
    print("\n🧪 Testing Form Field Detection")
    print("=" * 40)
    
    username = input("Enter your username: ").strip()
    password = input("Enter your password: ").strip()
    
    if not username or not password:
        print("❌ Username and password are required!")
        return False
    
    bot = WebAutomationBot(headless=False)
    
    try:
        # Setup and login
        from config.learn_share_com_et import setup_learn_share_com_et
        setup_learn_share_com_et(username, password)
        
        bot.setup()
        bot.login_manager.login_to_website("learn.share.com.et")
        
        print("\n🔍 Looking for form fields...")
        
        # Find all input fields
        inputs = bot.driver.find_elements("css selector", "input")
        textareas = bot.driver.find_elements("css selector", "textarea")
        selects = bot.driver.find_elements("css selector", "select")
        
        print(f"Found {len(inputs)} input fields")
        print(f"Found {len(textareas)} textarea fields") 
        print(f"Found {len(selects)} select fields")
        
        # Show details for each field type
        if inputs:
            print("\n📝 Input fields:")
            for i, inp in enumerate(inputs[:10]):  # Show first 10
                field_type = inp.get_attribute('type') or 'text'
                field_name = inp.get_attribute('name') or 'no-name'
                field_id = inp.get_attribute('id') or 'no-id'
                placeholder = inp.get_attribute('placeholder') or 'no-placeholder'
                print(f"  {i+1}. {field_name} (type: {field_type}, id: {field_id}, placeholder: {placeholder})")
        
        if textareas:
            print("\n📝 Textarea fields:")
            for i, textarea in enumerate(textareas[:5]):  # Show first 5
                field_name = textarea.get_attribute('name') or 'no-name'
                field_id = textarea.get_attribute('id') or 'no-id'
                print(f"  {i+1}. {field_name} (id: {field_id})")
        
        if selects:
            print("\n📝 Select fields:")
            for i, select in enumerate(selects[:5]):  # Show first 5
                field_name = select.get_attribute('name') or 'no-name'
                field_id = select.get_attribute('id') or 'no-id'
                print(f"  {i+1}. {field_name} (id: {field_id})")
        
        input("\nPress Enter to continue...")
        return True
        
    except Exception as e:
        print(f"❌ Error during form detection: {e}")
        return False
    
    finally:
        bot.cleanup()

def test_video_detection():
    """Test video element detection"""
    print("\n🧪 Testing Video Detection")
    print("=" * 30)
    
    username = input("Enter your username: ").strip()
    password = input("Enter your password: ").strip()
    
    if not username or not password:
        print("❌ Username and password are required!")
        return False
    
    bot = WebAutomationBot(headless=False)
    
    try:
        # Setup and login
        from config.learn_share_com_et import setup_learn_share_com_et
        setup_learn_share_com_et(username, password)
        
        bot.setup()
        bot.login_manager.login_to_website("learn.share.com.et")
        
        print("\n🎥 Looking for video elements...")
        
        # Find video elements
        videos = bot.driver.find_elements("css selector", "video")
        iframes = bot.driver.find_elements("css selector", "iframe")
        
        print(f"Found {len(videos)} video elements")
        print(f"Found {len(iframes)} iframe elements")
        
        # Check iframe sources for video platforms
        video_iframes = []
        for iframe in iframes:
            src = iframe.get_attribute('src') or ''
            if any(platform in src.lower() for platform in ['youtube', 'vimeo', 'dailymotion', 'twitch']):
                video_iframes.append(iframe)
        
        print(f"Found {len(video_iframes)} video iframes")
        
        if video_iframes:
            print("\n📺 Video iframe sources:")
            for i, iframe in enumerate(video_iframes):
                src = iframe.get_attribute('src') or 'no-src'
                print(f"  {i+1}. {src}")
        
        # Look for common video player classes
        video_players = bot.driver.find_elements("css selector", ".video-js, .mediaplugin, .video-container")
        print(f"Found {len(video_players)} video player containers")
        
        input("\nPress Enter to continue...")
        return True
        
    except Exception as e:
        print(f"❌ Error during video detection: {e}")
        return False
    
    finally:
        bot.cleanup()

def main():
    """Main test menu"""
    print("🧪 learn.share.com.et Testing Suite")
    print("=" * 40)
    print()
    print("What would you like to test?")
    print("1. 🔐 Login functionality")
    print("2. 📝 Form field detection")
    print("3. 🎥 Video detection")
    print("4. 🚀 Full automation test")
    print("5. ❌ Exit")
    print()
    
    while True:
        try:
            choice = input("Enter your choice (1-5): ").strip()
            
            if choice == '1':
                test_login()
                break
            elif choice == '2':
                test_form_detection()
                break
            elif choice == '3':
                test_video_detection()
                break
            elif choice == '4':
                # Full automation test
                username = input("Enter your username: ").strip()
                password = input("Enter your password: ").strip()
                
                if username and password:
                    from config.learn_share_com_et import setup_learn_share_com_et
                    setup_learn_share_com_et(username, password)
                    
                    bot = WebAutomationBot(headless=False)
                    bot.setup()
                    success = bot.run_automation("learn.share.com.et")
                    bot.cleanup()
                    
                    if success:
                        print("✅ Full automation test completed!")
                    else:
                        print("❌ Full automation test failed!")
                break
            elif choice == '5':
                print("Goodbye! 👋")
                break
            else:
                print("Invalid choice. Please enter a number between 1-5.")
                
        except KeyboardInterrupt:
            print("\n\nGoodbye! 👋")
            break
        except Exception as e:
            print(f"Error: {e}")

if __name__ == "__main__":
    main()
