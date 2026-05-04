"""
Web Automation Bot
A comprehensive bot for automated login, form submission, and video skipping.
"""

from .bot_controller import WebAutomationBot
from .database import DatabaseManager
from .login_manager import LoginManager
from .form_submitter import FormSubmitter
from .video_skipper import VideoSkipper

__version__ = "1.0.0"
__author__ = "Web Automation Bot"

__all__ = [
    'WebAutomationBot',
    'DatabaseManager', 
    'LoginManager',
    'FormSubmitter',
    'VideoSkipper'
]
