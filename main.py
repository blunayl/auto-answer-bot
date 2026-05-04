#!/usr/bin/env python3
"""
Web Automation Bot - Main Entry Point
A comprehensive bot for automated login, form submission, and video skipping.
"""

import sys
import os

# Add src directory to path
sys.path.insert(0, os.path.join(os.path.dirname(__file__), 'src'))

from src.bot_controller import main

if __name__ == "__main__":
    main()
