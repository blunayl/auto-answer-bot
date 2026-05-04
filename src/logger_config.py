"""
Advanced logging configuration for Web Automation Bot
"""

import logging
import os
from datetime import datetime
from logging.handlers import RotatingFileHandler
import sys

class BotLogger:
    """Custom logger for the Web Automation Bot"""
    
    def __init__(self, name="WebAutomationBot", log_level=logging.INFO):
        self.name = name
        self.log_level = log_level
        self.logger = None
        self.setup_logger()
    
    def setup_logger(self):
        """Setup logger with console and file handlers"""
        # Create logger
        self.logger = logging.getLogger(self.name)
        self.logger.setLevel(self.log_level)
        
        # Clear existing handlers
        self.logger.handlers.clear()
        
        # Create formatters
        console_formatter = logging.Formatter(
            '%(asctime)s - %(name)s - %(levelname)s - %(message)s',
            datefmt='%H:%M:%S'
        )
        
        file_formatter = logging.Formatter(
            '%(asctime)s - %(name)s - %(levelname)s - %(funcName)s:%(lineno)d - %(message)s',
            datefmt='%Y-%m-%d %H:%M:%S'
        )
        
        # Console handler
        console_handler = logging.StreamHandler(sys.stdout)
        console_handler.setLevel(self.log_level)
        console_handler.setFormatter(console_formatter)
        self.logger.addHandler(console_handler)
        
        # File handler (with rotation)
        log_dir = os.path.join(os.path.dirname(os.path.dirname(__file__)), 'logs')
        os.makedirs(log_dir, exist_ok=True)
        
        log_file = os.path.join(log_dir, f'bot_{datetime.now().strftime("%Y%m%d")}.log')
        file_handler = RotatingFileHandler(
            log_file, maxBytes=10*1024*1024, backupCount=5, encoding='utf-8'
        )
        file_handler.setLevel(logging.DEBUG)
        file_handler.setFormatter(file_formatter)
        self.logger.addHandler(file_handler)
        
        # Error file handler
        error_log_file = os.path.join(log_dir, f'bot_errors_{datetime.now().strftime("%Y%m%d")}.log')
        error_handler = RotatingFileHandler(
            error_log_file, maxBytes=5*1024*1024, backupCount=3, encoding='utf-8'
        )
        error_handler.setLevel(logging.ERROR)
        error_handler.setFormatter(file_formatter)
        self.logger.addHandler(error_handler)
    
    def get_logger(self):
        """Get the configured logger"""
        return self.logger
    
    def log_exception(self, message, exception=None):
        """Log exception with full traceback"""
        if exception:
            self.logger.error(f"{message}: {str(exception)}", exc_info=True)
        else:
            self.logger.error(message, exc_info=True)
    
    def log_step(self, step_name, details=None):
        """Log automation step"""
        message = f"STEP: {step_name}"
        if details:
            message += f" - {details}"
        self.logger.info(message)
    
    def log_success(self, message):
        """Log success message"""
        self.logger.info(f"✅ {message}")
    
    def log_warning(self, message):
        """Log warning message"""
        self.logger.warning(f"⚠️  {message}")
    
    def log_error(self, message):
        """Log error message"""
        self.logger.error(f"❌ {message}")
    
    def log_debug(self, message):
        """Log debug message"""
        self.logger.debug(f"🔍 {message}")

# Global logger instance
bot_logger = BotLogger()

def get_logger():
    """Get the global bot logger"""
    return bot_logger.get_logger()

def setup_logger_for_module(module_name, log_level=None):
    """Setup logger for a specific module"""
    if log_level is None:
        log_level = bot_logger.log_level
    
    logger = logging.getLogger(f"{bot_logger.name}.{module_name}")
    logger.setLevel(log_level)
    return logger

# Context manager for logging performance
class LogPerformance:
    """Context manager to log execution time"""
    
    def __init__(self, operation_name, logger=None):
        self.operation_name = operation_name
        self.logger = logger or get_logger()
        self.start_time = None
    
    def __enter__(self):
        self.start_time = datetime.now()
        self.logger.debug(f"Starting operation: {self.operation_name}")
        return self
    
    def __exit__(self, exc_type, exc_val, exc_tb):
        duration = datetime.now() - self.start_time
        if exc_type:
            self.logger.error(f"Operation '{self.operation_name}' failed after {duration.total_seconds():.2f}s: {exc_val}")
        else:
            self.logger.debug(f"Operation '{self.operation_name}' completed in {duration.total_seconds():.2f}s")

# Decorator for logging function calls
def log_function_call(logger=None):
    """Decorator to log function calls"""
    def decorator(func):
        def wrapper(*args, **kwargs):
            func_logger = logger or get_logger()
            func_name = f"{func.__module__}.{func.__name__}"
            
            with LogPerformance(func_name, func_logger):
                try:
                    result = func(*args, **kwargs)
                    func_logger.debug(f"Function {func_name} completed successfully")
                    return result
                except Exception as e:
                    func_logger.log_exception(f"Function {func_name} failed", e)
                    raise
        return wrapper
    return decorator

# Error tracking class
class ErrorTracker:
    """Track and analyze errors"""
    
    def __init__(self):
        self.errors = []
        self.warnings = []
    
    def add_error(self, error_type, message, details=None):
        """Add an error to the tracker"""
        error_entry = {
            'timestamp': datetime.now(),
            'type': error_type,
            'message': message,
            'details': details
        }
        self.errors.append(error_entry)
        
        logger = get_logger()
        logger.error(f"[{error_type}] {message}")
        if details:
            logger.debug(f"Error details: {details}")
    
    def add_warning(self, warning_type, message, details=None):
        """Add a warning to the tracker"""
        warning_entry = {
            'timestamp': datetime.now(),
            'type': warning_type,
            'message': message,
            'details': details
        }
        self.warnings.append(warning_entry)
        
        logger = get_logger()
        logger.warning(f"[{warning_type}] {message}")
        if details:
            logger.debug(f"Warning details: {details}")
    
    def get_error_summary(self):
        """Get summary of errors"""
        if not self.errors:
            return "No errors recorded"
        
        error_counts = {}
        for error in self.errors:
            error_type = error['type']
            error_counts[error_type] = error_counts.get(error_type, 0) + 1
        
        summary = f"Total Errors: {len(self.errors)}\n"
        for error_type, count in error_counts.items():
            summary += f"  {error_type}: {count}\n"
        
        return summary
    
    def get_warning_summary(self):
        """Get summary of warnings"""
        if not self.warnings:
            return "No warnings recorded"
        
        warning_counts = {}
        for warning in self.warnings:
            warning_type = warning['type']
            warning_counts[warning_type] = warning_counts.get(warning_type, 0) + 1
        
        summary = f"Total Warnings: {len(self.warnings)}\n"
        for warning_type, count in warning_counts.items():
            summary += f"  {warning_type}: {count}\n"
        
        return summary
    
    def clear(self):
        """Clear all errors and warnings"""
        self.errors.clear()
        self.warnings.clear()

# Global error tracker
error_tracker = ErrorTracker()
