# Web Automation Bot

A comprehensive Python bot that automates website interactions including login, form submission, and video skipping using stored database answers.

## Features

- **Automated Login**: Securely stores credentials and logs into websites automatically
- **Form Auto-Submission**: Fills and submits forms using pre-configured answers from database
- **Video Skipper**: Automatically detects and skips videos on websites
- **Database Storage**: Secure encrypted storage for credentials and form answers
- **Configurable**: Supports custom selectors for different website structures
- **Headless Mode**: Can run in background without browser UI

## Installation

1. Clone or download the project
2. Install dependencies:
```bash
pip install -r requirements.txt
```

3. Set up environment variables in `.env` file:
```env
DB_PATH=./data/bot_database.db
HEADLESS_MODE=False
BROWSER_TIMEOUT=30
PAGE_LOAD_TIMEOUT=30
ENCRYPTION_KEY=your_encryption_key_here
```

## Usage

### Interactive Setup

Run the bot in setup mode to configure a new website:
```bash
python main.py --setup-only --website "example.com"
```

This will prompt you for:
- Website URL and login details
- CSS selectors for form fields
- Form answers to auto-fill
- Video skipping configuration

### Run Automation

Run complete automation for a configured website:
```bash
python main.py --website "example.com"
```

Skip specific steps:
```bash
python main.py --website "example.com" --skip-login --skip-videos
```

Run in headless mode (no browser UI):
```bash
python main.py --website "example.com" --headless
```

## Configuration

### Website Configuration

The bot stores website configurations including:
- Main URL and login URL
- CSS selectors for username/password fields
- Login button selector
- Form field selectors and answers
- Video element and skip button selectors

### Database Schema

- **websites**: Website configurations and selectors
- **credentials**: Encrypted username/password pairs
- **form_answers**: Field names, selectors, and answer values
- **video_configs**: Video selectors and skip button configurations

## Examples

### Adding a Website Programmatically

```python
from src.bot_controller import WebAutomationBot

bot = WebAutomationBot()

# Add website configuration
website_id = bot.add_website_config(
    name="example.com",
    url="https://example.com",
    login_url="https://example.com/login",
    username_selector="input[name='username']",
    password_selector="input[name='password']",
    login_button_selector="button[type='submit']"
)

# Add credentials
bot.add_credentials("example.com", "your_username", "your_password")

# Add form answers
bot.add_form_answer("example.com", "email", "input[name='email']", "user@example.com")
bot.add_form_answer("example.com", "name", "input[name='name']", "John Doe")

# Add video configuration
bot.add_video_config("example.com", "video", ".skip-button", 5)

# Run automation
bot.setup()
bot.run_automation("example.com")
bot.cleanup()
```

## Security Features

- Passwords are encrypted using Fernet symmetric encryption
- Database can be stored securely
- Supports environment variables for sensitive configuration
- Browser automation uses stealth mode to avoid detection

## Supported Form Types

- Text inputs
- Dropdown selects
- Checkboxes
- Radio buttons
- File uploads
- Textareas

## Supported Video Platforms

- HTML5 video elements
- YouTube embeds
- Vimeo embeds
- Custom video players
- Advertisement videos

## Troubleshooting

### Common Issues

1. **Login Fails**: Check CSS selectors and ensure credentials are correct
2. **Form Not Found**: Verify field names and selectors match the website
3. **Video Not Skipped**: Update video and skip button selectors
4. **Browser Errors**: Ensure Chrome browser and ChromeDriver are installed

### Debug Mode

Enable detailed logging:
```python
import logging
logging.basicConfig(level=logging.DEBUG)
```

## Requirements

- Python 3.7+
- Chrome browser
- Internet connection
- Administrative privileges (for ChromeDriver installation)

## License

This project is for educational and legitimate automation purposes only. Users are responsible for ensuring compliance with website terms of service and applicable laws.
