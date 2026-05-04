"""
Configuration validation system for Web Automation Bot
"""

import re
import urllib.parse
from typing import Dict, List, Tuple, Optional
from .logger_config import get_logger, error_tracker

logger = get_logger()

class ConfigValidator:
    """Validate website configurations and selectors"""
    
    def __init__(self):
        self.errors = []
        self.warnings = []
    
    def validate_url(self, url: str) -> Tuple[bool, Optional[str]]:
        """Validate URL format"""
        if not url:
            return False, "URL cannot be empty"
        
        try:
            result = urllib.parse.urlparse(url)
            if not all([result.scheme, result.netloc]):
                return False, "Invalid URL format - must include scheme (http/https) and domain"
            
            if result.scheme not in ['http', 'https']:
                return False, "URL must use http or https scheme"
            
            return True, None
            
        except Exception as e:
            return False, f"URL parsing error: {str(e)}"
    
    def validate_css_selector(self, selector: str, field_type: str = "general") -> Tuple[bool, Optional[str]]:
        """Validate CSS selector syntax"""
        if not selector:
            return True, None  # Empty selector is valid (optional)
        
        try:
            # Basic CSS selector validation
            # Check for balanced brackets and quotes
            if selector.count('[') != selector.count(']'):
                return False, f"Unbalanced brackets in {field_type} selector"
            
            if selector.count('"') % 2 != 0 or selector.count("'") % 2 != 0:
                return False, f"Unbalanced quotes in {field_type} selector"
            
            # Check for invalid characters
            invalid_chars = ['<', '>', '|', '^', '=', '+']
            for char in invalid_chars:
                if char in selector and not self._is_valid_context(selector, char):
                    return False, f"Invalid character '{char}' in {field_type} selector"
            
            # Check for common patterns
            if field_type == "username" and not self._is_valid_input_selector(selector):
                error_tracker.add_warning("SELECTOR_PATTERN", 
                    f"Username selector '{selector}' may not be optimal for input fields")
            
            if field_type == "password" and not self._is_valid_password_selector(selector):
                error_tracker.add_warning("SELECTOR_PATTERN", 
                    f"Password selector '{selector}' may not be optimal for password fields")
            
            return True, None
            
        except Exception as e:
            return False, f"Selector validation error: {str(e)}"
    
    def _is_valid_context(self, selector: str, char: str) -> bool:
        """Check if character is valid in current context"""
        # Allow = in attribute selectors like [name="value"]
        if char == '=' and '[' in selector and ']' in selector:
            return True
        
        # Allow ^ in attribute selectors like [name^="prefix"]
        if char in ['^', '$', '*'] and '[' in selector and '=' in selector:
            return True
        
        # Allow + in adjacent selectors
        if char == '+' and ' + ' in selector:
            return True
        
        return False
    
    def _is_valid_input_selector(self, selector: str) -> bool:
        """Check if selector is suitable for input fields"""
        valid_patterns = [
            r'input\[',
            r'type=["\']?(text|email|username)["\']?',
            r'name=["\']?(user|email|login)["\']?',
            r'id=["\']?(user|email|login)["\']?'
        ]
        
        for pattern in valid_patterns:
            if re.search(pattern, selector, re.IGNORECASE):
                return True
        
        return False
    
    def _is_valid_password_selector(self, selector: str) -> bool:
        """Check if selector is suitable for password fields"""
        valid_patterns = [
            r'input\[type=["\']?password["\']?',
            r'name=["\']?(pass|pwd|password)["\']?',
            r'id=["\']?(pass|pwd|password)["\']?'
        ]
        
        for pattern in valid_patterns:
            if re.search(pattern, selector, re.IGNORECASE):
                return True
        
        return False
    
    def validate_credentials(self, username: str, password: str) -> Tuple[bool, Optional[str]]:
        """Validate username and password"""
        if not username:
            return False, "Username cannot be empty"
        
        if not password:
            return False, "Password cannot be empty"
        
        if len(username) < 2:
            return False, "Username too short (minimum 2 characters)"
        
        if len(password) < 4:
            return False, "Password too short (minimum 4 characters)"
        
        return True, None
    
    def validate_form_answer(self, field_name: str, answer_value: str, answer_type: str) -> Tuple[bool, Optional[str]]:
        """Validate form answer"""
        if not field_name:
            return False, "Field name cannot be empty"
        
        if not answer_value:
            return False, "Answer value cannot be empty"
        
        if answer_type not in ['text', 'select', 'checkbox', 'radio', 'file']:
            return False, f"Invalid answer type: {answer_type}"
        
        # Validate field name format
        if not re.match(r'^[a-zA-Z0-9_\-\s]+$', field_name):
            return False, "Field name contains invalid characters"
        
        # Type-specific validations
        if answer_type == 'checkbox':
            if answer_value.lower() not in ['true', 'false', '1', '0', 'yes', 'no', 'on', 'off', 'checked', 'unchecked']:
                return False, f"Invalid checkbox value: {answer_value}. Use true/false, 1/0, yes/no, or checked/unchecked"
        
        elif answer_type == 'file':
            # Check if file path looks valid
            if not (answer_value.startswith('/') or answer_value.startswith('C:') or answer_value.startswith('./')):
                error_tracker.add_warning("FILE_PATH", 
                    f"File path '{answer_value}' may not be valid")
        
        return True, None
    
    def validate_video_config(self, video_selector: str, skip_button_selector: str, auto_skip_delay: int) -> Tuple[bool, Optional[str]]:
        """Validate video configuration"""
        if video_selector:
            is_valid, error = self.validate_css_selector(video_selector, "video")
            if not is_valid:
                return False, f"Invalid video selector: {error}"
        
        if skip_button_selector:
            is_valid, error = self.validate_css_selector(skip_button_selector, "skip button")
            if not is_valid:
                return False, f"Invalid skip button selector: {error}"
        
        if auto_skip_delay < 0 or auto_skip_delay > 300:
            return False, "Auto skip delay must be between 0 and 300 seconds"
        
        return True, None
    
    def validate_website_config(self, config: Dict) -> Tuple[bool, List[str]]:
        """Validate complete website configuration"""
        errors = []
        warnings = []
        
        # Validate required fields
        if 'name' not in config or not config['name']:
            errors.append("Website name is required")
        
        if 'url' not in config or not config['url']:
            errors.append("Website URL is required")
        else:
            is_valid, error = self.validate_url(config['url'])
            if not is_valid:
                errors.append(f"Invalid URL: {error}")
        
        # Validate optional fields
        if 'login_url' in config and config['login_url']:
            is_valid, error = self.validate_url(config['login_url'])
            if not is_valid:
                errors.append(f"Invalid login URL: {error}")
        
        # Validate selectors
        selector_fields = {
            'username_selector': 'username',
            'password_selector': 'password',
            'login_button_selector': 'login button'
        }
        
        for field, field_type in selector_fields.items():
            if field in config and config[field]:
                is_valid, error = self.validate_css_selector(config[field], field_type)
                if not is_valid:
                    errors.append(f"Invalid {field_type} selector: {error}")
        
        # Check for logical consistency
        if config.get('username_selector') and not config.get('password_selector'):
            warnings.append("Username selector provided but no password selector")
        
        if config.get('password_selector') and not config.get('username_selector'):
            warnings.append("Password selector provided but no username selector")
        
        return len(errors) == 0, errors + warnings
    
    def validate_import_data(self, data: List[Dict]) -> Tuple[bool, List[str]]:
        """Validate data for import"""
        errors = []
        
        if not data:
            errors.append("No data to import")
            return False, errors
        
        for i, item in enumerate(data):
            if not isinstance(item, dict):
                errors.append(f"Item {i+1} is not a dictionary")
                continue
            
            if 'question' not in item or not item['question']:
                errors.append(f"Item {i+1}: Question is required")
            
            if 'answer' not in item or not item['answer']:
                errors.append(f"Item {i+1}: Answer is required")
        
        return len(errors) == 0, errors
    
    def suggest_optimizations(self, config: Dict) -> List[str]:
        """Suggest optimizations for configuration"""
        suggestions = []
        
        # Check for common patterns
        if config.get('username_selector') and 'input' not in config['username_selector']:
            suggestions.append("Consider using 'input' in username selector for better specificity")
        
        if config.get('password_selector') and 'type="password"' not in config['password_selector']:
            suggestions.append("Consider adding type='password' to password selector for better specificity")
        
        if not config.get('login_button_selector'):
            suggestions.append("Consider adding a login button selector for more reliable login")
        
        # URL suggestions
        if config.get('url') and not config.get('login_url'):
            suggestions.append("Consider adding a specific login URL if different from main URL")
        
        return suggestions

def validate_and_fix_config(config: Dict) -> Tuple[bool, Dict, List[str]]:
    """Validate and attempt to fix configuration issues"""
    validator = ConfigValidator()
    
    # Validate original config
    is_valid, errors = validator.validate_website_config(config)
    
    if is_valid:
        return True, config, []
    
    # Attempt to fix common issues
    fixed_config = config.copy()
    fixes_applied = []
    
    # Fix URL format
    if 'url' in fixed_config and fixed_config['url']:
        url = fixed_config['url']
        if not url.startswith(('http://', 'https://')):
            fixed_config['url'] = 'https://' + url
            fixes_applied.append(f"Added https:// to URL: {fixed_config['url']}")
    
    # Fix login URL format
    if 'login_url' in fixed_config and fixed_config['login_url']:
        login_url = fixed_config['login_url']
        if not login_url.startswith(('http://', 'https://')):
            fixed_config['login_url'] = 'https://' + login_url
            fixes_applied.append(f"Added https:// to login URL: {fixed_config['login_url']}")
    
    # Re-validate after fixes
    is_valid, remaining_errors = validator.validate_website_config(fixed_config)
    
    return is_valid, fixed_config, fixes_applied + remaining_errors
