#!/usr/bin/env python3
"""
Script to generate a proper Fernet encryption key and fix the .env file
"""

from cryptography.fernet import Fernet
import os

def generate_fernet_key():
    """Generate a proper Fernet encryption key"""
    key = Fernet.generate_key()
    return key.decode('utf-8')

def fix_env_file():
    """Fix the .env file with proper encryption key"""
    env_file = '.env'
    
    # Generate new key
    new_key = generate_fernet_key()
    print(f"Generated new encryption key: {new_key}")
    
    # Read current .env file
    if os.path.exists(env_file):
        with open(env_file, 'r') as f:
            lines = f.readlines()
    else:
        lines = []
    
    # Update or add encryption key
    key_found = False
    for i, line in enumerate(lines):
        if line.startswith('ENCRYPTION_KEY='):
            lines[i] = f'ENCRYPTION_KEY={new_key}\n'
            key_found = True
            break
    
    if not key_found:
        lines.append(f'ENCRYPTION_KEY={new_key}\n')
    
    # Write back to .env file
    with open(env_file, 'w') as f:
        f.writelines(lines)
    
    print(f"✅ Updated {env_file} with proper encryption key")
    return new_key

def test_encryption():
    """Test that the encryption key works"""
    try:
        from dotenv import load_dotenv
        load_dotenv()
        
        from src.database import DatabaseManager
        
        # Test database initialization
        db = DatabaseManager()
        
        # Test encryption/decryption
        test_password = "test_password_123"
        encrypted = db.encrypt_password(test_password)
        decrypted = db.decrypt_password(encrypted)
        
        if test_password == decrypted:
            print("✅ Encryption test passed!")
            return True
        else:
            print("❌ Encryption test failed!")
            return False
            
    except Exception as e:
        print(f"❌ Encryption test failed: {e}")
        return False

if __name__ == "__main__":
    print("🔧 Fixing encryption key issue...")
    
    # Fix the .env file
    new_key = fix_env_file()
    
    # Test the encryption
    if test_encryption():
        print("✅ Encryption key fixed successfully!")
        print("You can now run: python automate_courses.py")
    else:
        print("❌ Encryption key fix failed!")
