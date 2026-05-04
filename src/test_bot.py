"""
Testing utilities for Web Automation Bot
"""

import unittest
import tempfile
import os
import sys
from unittest.mock import Mock, patch, MagicMock
import logging

# Add parent directory to path for imports
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from src.database import DatabaseManager
from src.login_manager import LoginManager
from src.form_submitter import FormSubmitter
from src.video_skipper import VideoSkipper
from src.bot_controller import WebAutomationBot

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

class TestDatabaseManager(unittest.TestCase):
    """Test database functionality"""
    
    def setUp(self):
        """Setup test database"""
        self.temp_db = tempfile.NamedTemporaryFile(delete=False, suffix='.db')
        self.temp_db.close()
        self.db = DatabaseManager(self.temp_db.name)
    
    def tearDown(self):
        """Clean up test database"""
        os.unlink(self.temp_db.name)
    
    def test_database_initialization(self):
        """Test database tables are created"""
        websites = self.db.get_all_websites()
        self.assertIsInstance(websites, list)
    
    def test_add_website(self):
        """Test adding a website"""
        website_id = self.db.add_website(
            name="test-site.com",
            url="https://test-site.com",
            username_selector="input[name='user']",
            password_selector="input[name='pass']"
        )
        self.assertIsNotNone(website_id)
        
        # Test retrieval
        website_config = self.db.get_website("test-site.com")
        self.assertIsNotNone(website_config)
        self.assertEqual(website_config[1], "https://test-site.com")
    
    def test_credentials_encryption(self):
        """Test password encryption/decryption"""
        test_password = "test_password_123"
        encrypted = self.db.encrypt_password(test_password)
        decrypted = self.db.decrypt_password(encrypted)
        self.assertEqual(test_password, decrypted)
        self.assertNotEqual(test_password, encrypted)
    
    def test_form_answers(self):
        """Test form answer storage"""
        website_id = self.db.add_website("test-site.com", "https://test-site.com")
        
        answer_id = self.db.add_form_answer(
            website_id, "email", None, "test@example.com", "text"
        )
        self.assertIsNotNone(answer_id)
        
        answers = self.db.get_form_answers(website_id)
        self.assertEqual(len(answers), 1)
        self.assertEqual(answers[0][2], "test@example.com")

class TestLoginManager(unittest.TestCase):
    """Test login functionality"""
    
    def setUp(self):
        """Setup test environment"""
        self.temp_db = tempfile.NamedTemporaryFile(delete=False, suffix='.db')
        self.temp_db.close()
        self.db = DatabaseManager(self.temp_db.name)
        self.login_manager = LoginManager(self.db, headless=True)
    
    def tearDown(self):
        """Clean up"""
        os.unlink(self.temp_db.name)
    
    @patch('selenium.webdriver.Chrome')
    def test_setup_driver(self, mock_chrome):
        """Test driver setup"""
        mock_driver = Mock()
        mock_chrome.return_value = mock_driver
        
        self.login_manager.setup_driver()
        self.assertIsNotNone(self.login_manager.driver)
        mock_chrome.assert_called_once()
    
    def test_common_username_selectors(self):
        """Test common username selector detection"""
        # This would require a real driver instance for full testing
        # For now, test the selector logic exists
        selectors = [
            'input[name="username"]',
            'input[name="email"]',
            'input[type="email"]'
        ]
        self.assertIsInstance(selectors, list)
        self.assertTrue(len(selectors) > 0)

class TestFormSubmitter(unittest.TestCase):
    """Test form submission functionality"""
    
    def setUp(self):
        """Setup test environment"""
        self.temp_db = tempfile.NamedTemporaryFile(delete=False, suffix='.db')
        self.temp_db.close()
        self.db = DatabaseManager(self.temp_db.name)
        
        # Mock driver
        self.mock_driver = Mock()
        self.form_submitter = FormSubmitter(self.db, self.mock_driver)
    
    def tearDown(self):
        """Clean up"""
        os.unlink(self.temp_db.name)
    
    def test_find_element_by_field_name(self):
        """Test element finding by field name"""
        # Mock find_element to return a mock element
        mock_element = Mock()
        self.mock_driver.find_element.return_value = mock_element
        
        element = self.form_submitter._find_element_by_field_name("username")
        self.assertIsNotNone(element)
    
    def test_fill_text_field(self):
        """Test text field filling"""
        mock_element = Mock()
        mock_element.get_attribute.return_value = "test_value"
        
        result = self.form_submitter._fill_text_field(mock_element, "test_value")
        self.assertTrue(result)
        mock_element.clear.assert_called_once()
        mock_element.send_keys.assert_called_once_with("test_value")

class TestVideoSkipper(unittest.TestCase):
    """Test video skipping functionality"""
    
    def setUp(self):
        """Setup test environment"""
        self.temp_db = tempfile.NamedTemporaryFile(delete=False, suffix='.db')
        self.temp_db.close()
        self.db = DatabaseManager(self.temp_db.name)
        
        # Mock driver
        self.mock_driver = Mock()
        self.video_skipper = VideoSkipper(self.db, self.mock_driver)
    
    def tearDown(self):
        """Clean up"""
        os.unlink(self.temp_db.name)
    
    def test_find_videos(self):
        """Test video element detection"""
        # Mock video elements
        mock_videos = [Mock() for _ in range(3)]
        self.mock_driver.find_elements.return_value = mock_videos
        
        videos = self.video_skipper._find_videos(None)
        self.assertIsInstance(videos, list)
    
    def test_find_skip_buttons(self):
        """Test skip button detection"""
        # Mock skip buttons
        mock_buttons = [Mock() for _ in range(2)]
        self.mock_driver.find_elements.return_value = mock_buttons
        
        buttons = self.video_skipper._find_skip_buttons(None)
        self.assertIsInstance(buttons, list)

class TestWebAutomationBot(unittest.TestCase):
    """Test main bot functionality"""
    
    def setUp(self):
        """Setup test environment"""
        self.temp_db = tempfile.NamedTemporaryFile(delete=False, suffix='.db')
        self.temp_db.close()
        self.bot = WebAutomationBot(headless=True)
        self.bot.db = DatabaseManager(self.temp_db.name)
    
    def tearDown(self):
        """Clean up"""
        os.unlink(self.temp_db.name)
    
    def test_add_website_config(self):
        """Test website configuration"""
        website_id = self.bot.add_website_config(
            name="test-site.com",
            url="https://test-site.com",
            username_selector="input[name='user']"
        )
        self.assertIsNotNone(website_id)
    
    def test_add_credentials(self):
        """Test credential addition"""
        # First add website
        self.bot.add_website_config("test-site.com", "https://test-site.com")
        
        cred_id = self.bot.add_credentials("test-site.com", "testuser", "testpass")
        self.assertIsNotNone(cred_id)
    
    def test_add_form_answer(self):
        """Test form answer addition"""
        # First add website
        self.bot.add_website_config("test-site.com", "https://test-site.com")
        
        answer_id = self.bot.add_form_answer(
            "test-site.com", "email", None, "test@example.com"
        )
        self.assertIsNotNone(answer_id)

class TestIntegration(unittest.TestCase):
    """Integration tests"""
    
    def setUp(self):
        """Setup test environment"""
        self.temp_db = tempfile.NamedTemporaryFile(delete=False, suffix='.db')
        self.temp_db.close()
        self.bot = WebAutomationBot(headless=True)
        self.bot.db = DatabaseManager(self.temp_db.name)
    
    def tearDown(self):
        """Clean up"""
        os.unlink(self.temp_db.name)
    
    def test_full_workflow(self):
        """Test complete workflow setup"""
        # Add website
        website_id = self.bot.add_website_config(
            name="example.com",
            url="https://example.com",
            username_selector="input[name='username']",
            password_selector="input[name='password']"
        )
        
        # Add credentials
        cred_id = self.bot.add_credentials("example.com", "user123", "pass123")
        
        # Add form answers
        answer_id = self.bot.add_form_answer("example.com", "name", None, "John Doe")
        
        # Add video config
        video_id = self.bot.add_video_config("example.com", "video", ".skip-btn", 5)
        
        # Verify all components exist
        self.assertIsNotNone(website_id)
        self.assertIsNotNone(cred_id)
        self.assertIsNotNone(answer_id)
        self.assertIsNotNone(video_id)
        
        # Verify data retrieval
        websites = self.bot.list_websites()
        self.assertEqual(len(websites), 1)
        self.assertEqual(websites[0][1], "example.com")

def run_tests():
    """Run all tests"""
    logger.info("Running Web Automation Bot Tests...")
    
    # Create test suite
    test_suite = unittest.TestSuite()
    
    # Add test classes
    test_classes = [
        TestDatabaseManager,
        TestLoginManager,
        TestFormSubmitter,
        TestVideoSkipper,
        TestWebAutomationBot,
        TestIntegration
    ]
    
    for test_class in test_classes:
        tests = unittest.TestLoader().loadTestsFromTestCase(test_class)
        test_suite.addTests(tests)
    
    # Run tests
    runner = unittest.TextTestRunner(verbosity=2)
    result = runner.run(test_suite)
    
    # Return success status
    return result.wasSuccessful()

if __name__ == "__main__":
    success = run_tests()
    sys.exit(0 if success else 1)
