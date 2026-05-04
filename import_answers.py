#!/usr/bin/env python3
"""
Simple script to import Q&A from Google Sheets
"""

import sys
import os

# Add src directory to path
sys.path.insert(0, os.path.join(os.path.dirname(__file__), 'src'))

from src.data_importer import DataImporter
from src.bot_controller import WebAutomationBot

def import_from_google_sheets():
    """Import Q&A from Google Sheets"""
    print("=== Google Sheets Q&A Import ===")
    print()
    print("To import your Google Sheet data:")
    print("1. Open your Google Sheet")
    print("2. Go to File > Download > Comma-separated values (.csv)")
    print("3. Save the CSV file")
    print()
    
    # Get file path
    csv_file = input("Enter the path to your downloaded CSV file: ").strip()
    
    if not os.path.exists(csv_file):
        print(f"Error: File '{csv_file}' not found!")
        return False
    
    # Get website name
    website_name = input("Enter the website name for these answers: ").strip()
    
    if not website_name:
        print("Error: Website name is required!")
        return False
    
    # Create bot and check if website exists
    bot = WebAutomationBot()
    website_config = bot.db.get_website(website_name)
    
    if not website_config:
        print(f"Website '{website_name}' not found in database.")
        create_new = input("Would you like to create this website configuration? (y/n): ").lower() == 'y'
        
        if create_new:
            url = input("Enter website URL: ").strip()
            login_url = input("Enter login URL (optional, press Enter to skip): ").strip() or None
            username_selector = input("Enter username selector (optional): ").strip() or None
            password_selector = input("Enter password selector (optional): ").strip() or None
            login_button_selector = input("Enter login button selector (optional): ").strip() or None
            
            website_id = bot.add_website_config(
                website_name, url, login_url, username_selector, 
                password_selector, login_button_selector
            )
            
            if website_id:
                print(f"Created website configuration for '{website_name}'")
                
                # Ask for credentials
                add_creds = input("Add login credentials? (y/n): ").lower() == 'y'
                if add_creds:
                    username = input("Enter username: ").strip()
                    password = input("Enter password: ").strip()
                    bot.add_credentials(website_name, username, password)
                    print("Credentials added!")
            else:
                print("Failed to create website configuration!")
                return False
        else:
            print("Import cancelled!")
            return False
    
    # Import the data
    print(f"\nImporting Q&A from '{csv_file}' for website '{website_name}'...")
    
    importer = DataImporter()
    success = importer.import_from_google_sheets_csv_export(csv_file, website_name)
    
    if success:
        print("\n✅ Import completed successfully!")
        print("\nImported Q&A pairs:")
        importer.list_imported_data(website_name)
        
        # Ask if user wants to run the bot now
        run_bot = input("\nWould you like to run the bot now? (y/n): ").lower() == 'y'
        if run_bot:
            print("\nStarting bot...")
            bot.setup()
            bot.run_automation(website_name)
            bot.cleanup()
    else:
        print("❌ Import failed!")
        return False
    
    return True

def create_sample_csv():
    """Create a sample CSV file"""
    importer = DataImporter()
    importer.create_sample_csv("sample_questions.csv")
    print("Sample CSV file 'sample_questions.csv' created!")
    print("You can use this as a template for your Google Sheets export.")

def main():
    """Main function"""
    print("Web Automation Bot - Q&A Import Tool")
    print("=" * 40)
    
    while True:
        print("\nOptions:")
        print("1. Import Q&A from Google Sheets CSV")
        print("2. Create sample CSV template")
        print("3. Exit")
        
        choice = input("\nEnter your choice (1-3): ").strip()
        
        if choice == '1':
            import_from_google_sheets()
            break
        elif choice == '2':
            create_sample_csv()
        elif choice == '3':
            print("Goodbye!")
            break
        else:
            print("Invalid choice. Please try again.")

if __name__ == "__main__":
    main()
