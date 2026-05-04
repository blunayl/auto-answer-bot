#!/usr/bin/env python3
"""
Script to fix ChromeDriver compatibility issues
"""

import os
import shutil
import requests
import zipfile
from pathlib import Path

def get_chrome_version():
    """Get installed Chrome version"""
    try:
        import winreg
        key = winreg.OpenKey(winreg.HKEY_LOCAL_MACHINE, r"SOFTWARE\Google\Chrome")
        version, _ = winreg.QueryValueEx(key, "Version")
        winreg.CloseKey(key)
        return version
    except:
        return None

def download_chromedriver():
    """Download compatible ChromeDriver"""
    print("🔧 Downloading compatible ChromeDriver...")
    
    # Clear ChromeDriver cache
    wdm_cache = Path.home() / ".wdm" / "drivers" / "chromedriver"
    if wdm_cache.exists():
        shutil.rmtree(wdm_cache)
        print("🗑️  Cleared ChromeDriver cache")
    
    # Try to download fresh ChromeDriver
    try:
        from webdriver_manager.chrome import ChromeDriverManager
        driver_path = ChromeDriverManager().install()
        print(f"✅ ChromeDriver downloaded: {driver_path}")
        return driver_path
    except Exception as e:
        print(f"❌ ChromeDriver download failed: {e}")
        return None

def test_chromedriver():
    """Test ChromeDriver functionality"""
    try:
        from selenium import webdriver
        from selenium.webdriver.chrome.service import Service
        from selenium.webdriver.chrome.options import Options
        
        # Setup Chrome options
        options = Options()
        options.add_argument('--headless')
        options.add_argument('--no-sandbox')
        options.add_argument('--disable-dev-shm-usage')
        
        # Get ChromeDriver
        driver_path = download_chromedriver()
        if not driver_path:
            return False
        
        # Create service
        service = Service(driver_path)
        
        # Create driver
        driver = webdriver.Chrome(service=service, options=options)
        
        # Test
        driver.get("https://www.google.com")
        title = driver.title
        driver.quit()
        
        if "Google" in title:
            print("✅ ChromeDriver test passed!")
            return True
        else:
            print("❌ ChromeDriver test failed - wrong page")
            return False
            
    except Exception as e:
        print(f"❌ ChromeDriver test failed: {e}")
        return False

def fix_chrome_permissions():
    """Fix Chrome/ChromeDriver permissions"""
    try:
        # Check if Chrome is accessible
        chrome_paths = [
            r"C:\Program Files\Google\Chrome\Application\chrome.exe",
            r"C:\Program Files (x86)\Google\Chrome\Application\chrome.exe"
        ]
        
        chrome_found = False
        for path in chrome_paths:
            if os.path.exists(path):
                chrome_found = True
                print(f"✅ Chrome found at: {path}")
                break
        
        if not chrome_found:
            print("❌ Chrome not found in standard locations")
            return False
        
        return True
        
    except Exception as e:
        print(f"❌ Error checking Chrome: {e}")
        return False

def main():
    """Main fix function"""
    print("🔧 Fixing ChromeDriver issues...")
    
    # Check Chrome installation
    if not fix_chrome_permissions():
        print("❌ Chrome installation issue detected")
        print("Please ensure Google Chrome is properly installed")
        return False
    
    # Get Chrome version
    chrome_version = get_chrome_version()
    if chrome_version:
        print(f"🌐 Chrome version: {chrome_version}")
    else:
        print("⚠️  Could not detect Chrome version")
    
    # Download and test ChromeDriver
    if test_chromedriver():
        print("✅ ChromeDriver fixed successfully!")
        print("You can now run: python automate_courses.py")
        return True
    else:
        print("❌ ChromeDriver fix failed")
        print("Try running as Administrator or reinstall Chrome")
        return False

if __name__ == "__main__":
    main()
