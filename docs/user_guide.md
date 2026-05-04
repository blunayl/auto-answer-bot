# Web Automation Bot - User Guide

## Table of Contents
1. [Installation](#installation)
2. [Quick Start](#quick-start)
3. [Configuration](#configuration)
4. [Data Import](#data-import)
5. [Advanced Features](#advanced-features)
6. [Troubleshooting](#troubleshooting)
7. [Best Practices](#best-practices)

## Installation

### Prerequisites
- Python 3.7 or higher
- Google Chrome browser
- Internet connection

### Setup Steps

1. **Clone or download the project**
```bash
git clone <repository-url>
cd web-automation-bot
```

2. **Install dependencies**
```bash
pip install -r requirements.txt
```

3. **Configure environment variables**
Edit `.env` file:
```env
DB_PATH=./data/bot_database.db
HEADLESS_MODE=False
BROWSER_TIMEOUT=30
PAGE_LOAD_TIMEOUT=30
ENCRYPTION_KEY=your_encryption_key_here
```

4. **Verify installation**
```bash
python -c "from src.bot_controller import WebAutomationBot; print('Installation successful!')"
```

## Quick Start

### Method 1: Interactive Setup (Recommended for beginners)

1. **Run the import script**
```bash
python import_answers.py
```

2. **Follow the prompts** to:
   - Export your Google Sheet as CSV
   - Enter website details
   - Import questions and answers
   - Add login credentials

3. **Run the bot**
```bash
python main.py --website "your-website-name"
```

### Method 2: Manual Configuration

1. **Create website configuration**
```python
from src.bot_controller import WebAutomationBot

bot = WebAutomationBot()

# Add website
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
```

2. **Import questions and answers**
```bash
python src/data_importer.py --file your_data.csv --website example.com --type google-csv
```

3. **Run automation**
```bash
python main.py --website example.com
```

## Configuration

### Website Configuration

#### Required Fields
- `name`: Unique identifier for the website
- `url`: Main website URL

#### Optional Fields
- `login_url`: Specific login page URL
- `username_selector`: CSS selector for username field
- `password_selector`: CSS selector for password field
- `login_button_selector`: CSS selector for login button

### CSS Selectors Guide

#### Common Username Selectors
```css
input[name="username"]
input[name="email"]
input[type="email"]
input[id*="username"]
input[placeholder*="username"]
```

#### Common Password Selectors
```css
input[name="password"]
input[type="password"]
input[id*="password"]
input[placeholder*="password"]
```

#### Common Login Button Selectors
```css
button[type="submit"]
input[type="submit"]
button:contains("Login")
button:contains("Sign In")
```

### Form Field Types

The bot supports multiple form field types:

#### Text Fields
```python
bot.add_form_answer("website", "name", "input[name='name']", "John Doe")
```

#### Dropdown Selects
```python
bot.add_form_answer("website", "country", "select[name='country']", "USA", "select")
```

#### Checkboxes
```python
bot.add_form_answer("website", "terms", "input[name='terms']", "true", "checkbox")
```

#### Radio Buttons
```python
bot.add_form_answer("website", "gender", "input[name='gender']", "male", "radio")
```

#### File Uploads
```python
bot.add_form_answer("website", "resume", "input[type='file']", "/path/to/file.pdf", "file")
```

## Data Import

### Google Sheets Import

1. **Export from Google Sheets**
   - Open your Google Sheet
   - Go to `File > Download > Comma-separated values (.csv)`
   - Save the file

2. **Import using the script**
```bash
python import_answers.py
```

3. **Or use command line**
```bash
python src/data_importer.py --file your_data.csv --website your-website --type google-csv
```

### CSV Format

Your CSV should have at least two columns:
- **Question column**: Contains the field names/questions
- **Answer column**: Contains the corresponding answers

Example:
```csv
question,answer
What is your name?,John Doe
What is your email?,john@example.com
What is your experience?,Intermediate
```

### JSON Import

You can also import from JSON format:

```json
[
  {
    "question": "What is your name?",
    "answer": "John Doe"
  },
  {
    "question": "What is your email?",
    "answer": "john@example.com"
  }
]
```

## Advanced Features

### Browser Profiles

Create persistent browser sessions:

```python
from src.browser_manager import get_browser_manager

browser_mgr = get_browser_manager()
driver = browser_mgr.create_driver_with_profile("my_profile")

# Bot will save cookies and session data
browser_mgr.save_profile_state()
```

### Video Skipping Configuration

Configure video skipping for different platforms:

```python
# General video skipping
bot.add_video_config("website", "video", ".skip-button", 5)

# YouTube specific
bot.add_video_config("website", "iframe[src*='youtube']", ".ytp-skip-ad-button", 3)

# Custom video player
bot.add_video_config("website", ".video-player", ".custom-skip", 2)
```

### Headless Mode

Run the bot without browser UI:

```bash
python main.py --website example.com --headless
```

Or in code:
```python
bot = WebAutomationBot(headless=True)
```

### Skipping Specific Steps

Skip login, forms, or videos:

```bash
# Skip only login
python main.py --website example.com --skip-login

# Skip only forms
python main.py --website example.com --skip-forms

# Skip only videos
python main.py --website example.com --skip-videos

# Skip multiple steps
python main.py --website example.com --skip-login --skip-videos
```

## Troubleshooting

### Common Issues

#### 1. Login Fails
**Problem**: Bot cannot log in to the website

**Solutions**:
- Check if CSS selectors are correct
- Verify credentials in database
- Try different selectors for username/password fields
- Check if website requires additional authentication (2FA, captcha)

**Debug steps**:
```python
# Test selectors manually
from selenium import webdriver
driver = webdriver.Chrome()
driver.get("https://example.com/login")
elements = driver.find_elements("css selector", "input[name='username']")
print(f"Found {len(elements)} username fields")
```

#### 2. Form Fields Not Found
**Problem**: Bot cannot find form fields to fill

**Solutions**:
- Verify field names match exactly
- Check if fields are in iframes
- Wait for page to load completely
- Try more specific selectors

#### 3. Videos Not Skipped
**Problem**: Bot doesn't skip videos

**Solutions**:
- Update video selectors
- Check if videos are in iframes
- Adjust skip delay timing
- Verify skip button selectors

#### 4. Browser Detection
**Problem**: Website detects automation

**Solutions**:
- Use browser profiles for persistence
- Enable stealth mode (default)
- Add random delays between actions
- Use realistic user agents

### Error Messages

#### "Website not found in database"
- Run the setup process first
- Check website name spelling
- Verify database file exists

#### "No credentials found"
- Add credentials for the website
- Check if credentials are marked as active
- Verify website ID matches

#### "Element not found"
- Check CSS selectors
- Verify page structure hasn't changed
- Try alternative selectors

### Logging

Check logs for detailed error information:
```bash
# View today's logs
tail -f logs/bot_$(date +%Y%m%d).log

# View error logs
tail -f logs/bot_errors_$(date +%Y%m%d).log
```

## Best Practices

### 1. Security
- Use strong encryption keys
- Don't commit credentials to version control
- Use environment variables for sensitive data
- Regularly update dependencies

### 2. Reliability
- Test configurations on staging environments
- Use specific CSS selectors
- Add appropriate wait times
- Monitor logs regularly

### 3. Performance
- Use headless mode when possible
- Disable unnecessary browser features
- Reuse browser profiles
- Clean up temporary files

### 4. Maintenance
- Keep Chrome browser updated
- Update ChromeDriver regularly
- Review and update selectors periodically
- Backup database regularly

### 5. Compliance
- Respect website terms of service
- Don't overload servers with requests
- Use appropriate delays between actions
- Consider rate limiting

## Command Line Reference

### Main Bot Commands
```bash
# Run full automation
python main.py --website <name>

# Skip specific steps
python main.py --website <name> --skip-login --skip-forms --skip-videos

# Run in headless mode
python main.py --website <name> --headless

# Interactive setup
python main.py --setup-only --website <name>
```

### Data Import Commands
```bash
# Import from CSV
python src/data_importer.py --file data.csv --website site.com

# Import from Google Sheets CSV
python src/data_importer.py --file data.csv --website site.com --type google-csv

# Import from JSON
python src/data_importer.py --file data.json --website site.com --type json

# Create sample template
python src/data_importer.py --create-sample
```

### Testing Commands
```bash
# Run all tests
python src/test_bot.py

# Run specific test
python -m unittest src.test_bot.TestDatabaseManager
```

## API Reference

### WebAutomationBot Class

#### Methods
- `add_website_config(name, url, ...)`: Add website configuration
- `add_credentials(website, username, password)`: Add login credentials
- `add_form_answer(website, field, selector, value, type)`: Add form answer
- `add_video_config(website, video_selector, skip_selector, delay)`: Add video config
- `run_automation(website, skip_login, skip_forms, skip_videos)`: Run automation
- `list_websites()`: List all configured websites

### DatabaseManager Class

#### Methods
- `add_website(...)`: Add website to database
- `add_credentials(website_id, username, password)`: Add credentials
- `add_form_answer(...)`: Add form answer
- `get_form_answers(website_id)`: Get form answers
- `get_credentials(website_id)`: Get credentials

### BrowserManager Class

#### Methods
- `create_driver_with_profile(profile_name, headless, config)`: Create driver
- `save_profile_state(profile_name)`: Save browser state
- `load_profile_state(profile_name)`: Load browser state
- `close_driver()`: Close browser driver

## Support

For additional help:
1. Check the logs in the `logs/` directory
2. Run the test suite: `python src/test_bot.py`
3. Review the configuration validation: `python src/config_validator.py`
4. Check the examples in the `config/` directory
