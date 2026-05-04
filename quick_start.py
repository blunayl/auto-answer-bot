#!/usr/bin/env python3
"""
Quick Start Script for Web Automation Bot
The easiest way to get started with your automation needs
"""

import sys
import os

# Add src directory to path
sys.path.insert(0, os.path.join(os.path.dirname(__file__), 'src'))

def main():
    """Quick start menu"""
    print("🤖 Web Automation Bot - Quick Start")
    print("=" * 50)
    print()
    print("What would you like to do?")
    print()
    print("1. 🆕 Setup new website with Google Sheets import")
    print("2. 📊 Import questions and answers from Google Sheets")
    print("3. 🔧 Configure website manually")
    print("4. 🚀 Run automation for existing website")
    print("5. 📋 List configured websites")
    print("6. 🧪 Run tests")
    print("7. 📚 View documentation")
    print("8. ❌ Exit")
    print()
    
    while True:
        try:
            choice = input("Enter your choice (1-8): ").strip()
            
            if choice == '1':
                setup_new_website()
                break
            elif choice == '2':
                import_from_google_sheets()
                break
            elif choice == '3':
                configure_manually()
                break
            elif choice == '4':
                run_automation()
                break
            elif choice == '5':
                list_websites()
                break
            elif choice == '6':
                run_tests()
                break
            elif choice == '7':
                show_documentation()
                break
            elif choice == '8':
                print("Goodbye! 👋")
                break
            else:
                print("Invalid choice. Please enter a number between 1-8.")
                
        except KeyboardInterrupt:
            print("\n\nGoodbye! 👋")
            break
        except Exception as e:
            print(f"Error: {e}")

def setup_new_website():
    """Setup new website with Google Sheets import"""
    print("\n🆕 Setup New Website")
    print("-" * 30)
    
    # Import the interactive setup
    from import_answers import import_from_google_sheets
    import_from_google_sheets()

def import_from_google_sheets():
    """Import from Google Sheets"""
    print("\n📊 Import from Google Sheets")
    print("-" * 35)
    
    from import_answers import import_from_google_sheets
    import_from_google_sheets()

def configure_manually():
    """Configure website manually"""
    print("\n🔧 Manual Configuration")
    print("-" * 30)
    
    from src.bot_controller import WebAutomationBot
    
    bot = WebAutomationBot()
    
    # Get website details
    name = input("Enter website name: ").strip()
    if not name:
        print("Website name is required!")
        return
    
    url = input("Enter website URL: ").strip()
    if not url:
        print("Website URL is required!")
        return
    
    login_url = input("Enter login URL (optional, press Enter to skip): ").strip() or None
    username_selector = input("Enter username selector (optional): ").strip() or None
    password_selector = input("Enter password selector (optional): ").strip() or None
    login_button_selector = input("Enter login button selector (optional): ").strip() or None
    
    # Add website
    website_id = bot.add_website_config(
        name, url, login_url, username_selector, 
        password_selector, login_button_selector
    )
    
    if website_id:
        print(f"✅ Website '{name}' configured successfully!")
        
        # Ask for credentials
        add_creds = input("Add login credentials? (y/n): ").lower() == 'y'
        if add_creds:
            username = input("Enter username: ").strip()
            password = input("Enter password: ").strip()
            bot.add_credentials(name, username, password)
            print("✅ Credentials added!")
        
        # Ask for form answers
        add_forms = input("Add form answers now? (y/n): ").lower() == 'y'
        if add_forms:
            while True:
                field_name = input("Enter field name (or 'done' to finish): ").strip()
                if field_name.lower() == 'done':
                    break
                answer_value = input("Enter answer value: ").strip()
                bot.add_form_answer(name, field_name, None, answer_value)
                print(f"✅ Added {field_name}: {answer_value}")
        
        # Ask for video config
        add_video = input("Configure video skipping? (y/n): ").lower() == 'y'
        if add_video:
            auto_skip_delay = input("Enter auto-skip delay in seconds (default: 5): ").strip() or "5"
            try:
                auto_skip_delay = int(auto_skip_delay)
            except:
                auto_skip_delay = 5
            bot.add_video_config(name, None, None, auto_skip_delay)
            print("✅ Video skipping configured!")
        
        print(f"\n🎉 Setup completed for {name}!")
        print(f"You can now run: python main.py --website \"{name}\"")
    else:
        print("❌ Failed to configure website!")

def run_automation():
    """Run automation for existing website"""
    print("\n🚀 Run Automation")
    print("-" * 25)
    
    from src.bot_controller import WebAutomationBot
    
    bot = WebAutomationBot()
    websites = bot.list_websites()
    
    if not websites:
        print("No websites configured. Please setup a website first.")
        return
    
    print("Configured websites:")
    for i, (website_id, name, url) in enumerate(websites, 1):
        print(f"{i}. {name} ({url})")
    
    try:
        choice = int(input(f"Select website (1-{len(websites)}): ")) - 1
        if 0 <= choice < len(websites):
            website_name = websites[choice][1]
            
            print(f"\nStarting automation for {website_name}...")
            bot.setup()
            success = bot.run_automation(website_name)
            bot.cleanup()
            
            if success:
                print(f"✅ Automation completed for {website_name}")
            else:
                print(f"❌ Automation failed for {website_name}")
        else:
            print("Invalid selection!")
    except ValueError:
        print("Please enter a valid number!")

def list_websites():
    """List configured websites"""
    print("\n📋 Configured Websites")
    print("-" * 30)
    
    from src.bot_controller import WebAutomationBot
    
    bot = WebAutomationBot()
    websites = bot.list_websites()
    
    if not websites:
        print("No websites configured.")
        return
    
    for website_id, name, url in websites:
        print(f"🌐 {name}")
        print(f"   URL: {url}")
        print(f"   ID: {website_id}")
        print()

def run_tests():
    """Run test suite"""
    print("\n🧪 Running Tests")
    print("-" * 25)
    
    try:
        from src.test_bot import run_tests
        success = run_tests()
        
        if success:
            print("✅ All tests passed!")
        else:
            print("❌ Some tests failed!")
    except Exception as e:
        print(f"❌ Error running tests: {e}")

def show_documentation():
    """Show documentation"""
    print("\n📚 Documentation")
    print("-" * 25)
    print()
    print("📖 User Guide: docs/user_guide.md")
    print("💡 Examples: docs/examples.md")
    print("🔧 Configuration: config/example_config.py")
    print()
    print("Quick Links:")
    print("• Installation: pip install -r requirements.txt")
    print("• Basic usage: python main.py --website your-site")
    print("• Import data: python import_answers.py")
    print("• Run tests: python src/test_bot.py")
    print()
    print("For detailed help, see the documentation files.")

if __name__ == "__main__":
    main()
