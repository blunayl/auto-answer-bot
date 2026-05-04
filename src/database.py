import sqlite3
import os
from cryptography.fernet import Fernet
import json
from dotenv import load_dotenv

load_dotenv()

class DatabaseManager:
    def __init__(self, db_path=None):
        if db_path is None:
            db_path = os.getenv('DB_PATH', './data/bot_database.db')
        
        self.db_path = db_path
        self.encryption_key = os.getenv('ENCRYPTION_KEY', Fernet.generate_key()).encode()
        self.cipher = Fernet(self.encryption_key)
        
        # Ensure data directory exists
        os.makedirs(os.path.dirname(db_path), exist_ok=True)
        
        self.init_database()
    
    def init_database(self):
        """Initialize database with required tables"""
        with sqlite3.connect(self.db_path) as conn:
            cursor = conn.cursor()
            
            # Websites table
            cursor.execute('''
                CREATE TABLE IF NOT EXISTS websites (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    name TEXT UNIQUE NOT NULL,
                    url TEXT NOT NULL,
                    login_url TEXT,
                    username_selector TEXT,
                    password_selector TEXT,
                    login_button_selector TEXT,
                    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
                )
            ''')
            
            # Credentials table
            cursor.execute('''
                CREATE TABLE IF NOT EXISTS credentials (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    website_id INTEGER,
                    username TEXT NOT NULL,
                    encrypted_password TEXT NOT NULL,
                    is_active BOOLEAN DEFAULT 1,
                    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                    FOREIGN KEY (website_id) REFERENCES websites (id)
                )
            ''')
            
            # Form answers table
            cursor.execute('''
                CREATE TABLE IF NOT EXISTS form_answers (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    website_id INTEGER,
                    field_name TEXT NOT NULL,
                    field_selector TEXT,
                    answer_value TEXT NOT NULL,
                    answer_type TEXT DEFAULT 'text',
                    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                    FOREIGN KEY (website_id) REFERENCES websites (id)
                )
            ''')
            
            # Video skipper configurations
            cursor.execute('''
                CREATE TABLE IF NOT EXISTS video_configs (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    website_id INTEGER,
                    video_selector TEXT,
                    skip_button_selector TEXT,
                    auto_skip_delay INTEGER DEFAULT 5,
                    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                    FOREIGN KEY (website_id) REFERENCES websites (id)
                )
            ''')
            
            conn.commit()
    
    def encrypt_password(self, password):
        """Encrypt password for secure storage"""
        return self.cipher.encrypt(password.encode()).decode()
    
    def decrypt_password(self, encrypted_password):
        """Decrypt password from storage"""
        return self.cipher.decrypt(encrypted_password.encode()).decode()
    
    def add_website(self, name, url, login_url=None, username_selector=None, 
                   password_selector=None, login_button_selector=None):
        """Add a website configuration"""
        with sqlite3.connect(self.db_path) as conn:
            cursor = conn.cursor()
            cursor.execute('''
                INSERT OR REPLACE INTO websites 
                (name, url, login_url, username_selector, password_selector, login_button_selector)
                VALUES (?, ?, ?, ?, ?, ?)
            ''', (name, url, login_url, username_selector, password_selector, login_button_selector))
            conn.commit()
            return cursor.lastrowid
    
    def add_credentials(self, website_id, username, password):
        """Add credentials for a website"""
        encrypted_password = self.encrypt_password(password)
        with sqlite3.connect(self.db_path) as conn:
            cursor = conn.cursor()
            cursor.execute('''
                INSERT INTO credentials (website_id, username, encrypted_password)
                VALUES (?, ?, ?)
            ''', (website_id, username, encrypted_password))
            conn.commit()
            return cursor.lastrowid
    
    def get_credentials(self, website_id):
        """Get credentials for a website"""
        with sqlite3.connect(self.db_path) as conn:
            cursor = conn.cursor()
            cursor.execute('''
                SELECT username, encrypted_password FROM credentials 
                WHERE website_id = ? AND is_active = 1
            ''', (website_id,))
            result = cursor.fetchone()
            if result:
                username, encrypted_password = result
                return username, self.decrypt_password(encrypted_password)
            return None, None
    
    def add_form_answer(self, website_id, field_name, field_selector, answer_value, answer_type='text'):
        """Add form answer for a website"""
        with sqlite3.connect(self.db_path) as conn:
            cursor = conn.cursor()
            cursor.execute('''
                INSERT OR REPLACE INTO form_answers 
                (website_id, field_name, field_selector, answer_value, answer_type)
                VALUES (?, ?, ?, ?, ?)
            ''', (website_id, field_name, field_selector, answer_value, answer_type))
            conn.commit()
            return cursor.lastrowid
    
    def get_form_answers(self, website_id):
        """Get all form answers for a website"""
        with sqlite3.connect(self.db_path) as conn:
            cursor = conn.cursor()
            cursor.execute('''
                SELECT field_name, field_selector, answer_value, answer_type 
                FROM form_answers WHERE website_id = ?
            ''', (website_id,))
            return cursor.fetchall()
    
    def add_video_config(self, website_id, video_selector, skip_button_selector, auto_skip_delay=5):
        """Add video skipper configuration"""
        with sqlite3.connect(self.db_path) as conn:
            cursor = conn.cursor()
            cursor.execute('''
                INSERT OR REPLACE INTO video_configs 
                (website_id, video_selector, skip_button_selector, auto_skip_delay)
                VALUES (?, ?, ?, ?)
            ''', (website_id, video_selector, skip_button_selector, auto_skip_delay))
            conn.commit()
            return cursor.lastrowid
    
    def get_video_config(self, website_id):
        """Get video configuration for a website"""
        with sqlite3.connect(self.db_path) as conn:
            cursor = conn.cursor()
            cursor.execute('''
                SELECT video_selector, skip_button_selector, auto_skip_delay 
                FROM video_configs WHERE website_id = ?
            ''', (website_id,))
            return cursor.fetchone()
    
    def get_website(self, website_name):
        """Get website configuration by name"""
        with sqlite3.connect(self.db_path) as conn:
            cursor = conn.cursor()
            cursor.execute('''
                SELECT id, url, login_url, username_selector, password_selector, login_button_selector
                FROM websites WHERE name = ?
            ''', (website_name,))
            return cursor.fetchone()
    
    def get_all_websites(self):
        """Get all configured websites"""
        with sqlite3.connect(self.db_path) as conn:
            cursor = conn.cursor()
            cursor.execute('SELECT id, name, url FROM websites')
            return cursor.fetchall()
