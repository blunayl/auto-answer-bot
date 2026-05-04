# Web Automation Bot - Examples

This document provides practical examples for using the Web Automation Bot with different types of websites and scenarios.

## Table of Contents
1. [Learning Management System](#learning-management-system)
2. [E-commerce Website](#e-commerce-website)
3. [Social Media Platform](#social-media-platform)
4. [Survey/Quiz Website](#surveyquiz-website)
5. [Job Application Portal](#job-application-portal)
6. [Video Streaming Platform](#video-streaming-platform)

## Learning Management System

### Scenario
Automating login and quiz submission for an online learning platform.

### Configuration
```python
from src.bot_controller import WebAutomationBot

bot = WebAutomationBot()

# Add website configuration
website_id = bot.add_website_config(
    name="learning-platform.com",
    url="https://learning-platform.com",
    login_url="https://learning-platform.com/login",
    username_selector="input[name='username']",
    password_selector="input[name='password']",
    login_button_selector="button[type='submit']"
)

# Add credentials
bot.add_credentials("learning-platform.com", "student123", "securepassword")

# Add quiz answers
quiz_answers = [
    ("q1", "input[name='question1']", "A"),
    ("q2", "input[name='question2']", "B"),
    ("q3", "select[name='question3']", "Option C", "select"),
    ("q4", "input[name='question4'][value='true']", "true", "radio"),
    ("q5", "input[name='terms']", "true", "checkbox")
]

for field_name, selector, value, *field_type in quiz_answers:
    answer_type = field_type[0] if field_type else "text"
    bot.add_form_answer("learning-platform.com", field_name, selector, value, answer_type)

# Add video skipping for course videos
bot.add_video_config(
    "learning-platform.com",
    video_selector="video, iframe[src*='youtube']",
    skip_button_selector=".skip-button, .ytp-skip-ad-button",
    auto_skip_delay=3
)
```

### Execution
```bash
python main.py --website "learning-platform.com"
```

## E-commerce Website

### Scenario
Automating account login and form filling for checkout process.

### Configuration
```python
from src.bot_controller import WebAutomationBot

bot = WebAutomationBot()

# Add e-commerce site
website_id = bot.add_website_config(
    name="shop.example.com",
    url="https://shop.example.com",
    login_url="https://shop.example.com/account/login",
    username_selector="input[name='email']",
    password_selector="input[name='password']",
    login_button_selector="button[type='submit']"
)

# Add credentials
bot.add_credentials("shop.example.com", "customer@example.com", "password123")

# Add checkout form answers
checkout_data = [
    ("first_name", "input[name='firstName']", "John"),
    ("last_name", "input[name='lastName']", "Doe"),
    ("email", "input[name='email']", "john.doe@example.com"),
    ("phone", "input[name='phone']", "+1234567890"),
    ("address", "input[name='address']", "123 Main St"),
    ("city", "input[name='city']", "New York"),
    ("state", "select[name='state']", "NY", "select"),
    ("zip", "input[name='zipCode']", "10001"),
    ("country", "select[name='country']", "United States", "select"),
    ("save_info", "input[name='saveInfo']", "true", "checkbox")
]

for field_name, selector, value, *field_type in checkout_data:
    answer_type = field_type[0] if field_type else "text"
    bot.add_form_answer("shop.example.com", field_name, selector, value, answer_type)

# Skip promotional videos
bot.add_video_config(
    "shop.example.com",
    video_selector="iframe[src*='youtube'], video.promo-video",
    skip_button_selector=".close-video, .skip-promo",
    auto_skip_delay=2
)
```

### Execution
```bash
python main.py --website "shop.example.com" --skip-videos
```

## Social Media Platform

### Scenario
Automating login and profile updates for a social media platform.

### Configuration
```python
from src.bot_controller import WebAutomationBot

bot = WebAutomationBot()

# Add social media platform
website_id = bot.add_website_config(
    name="social.example.com",
    url="https://social.example.com",
    login_url="https://social.example.com/login",
    username_selector="input[name='username']",
    password_selector="input[name='password']",
    login_button_selector="button[type='submit']"
)

# Add credentials
bot.add_credentials("social.example.com", "myusername", "mypassword")

# Add profile update form
profile_data = [
    ("display_name", "input[name='displayName']", "John Doe"),
    ("bio", "textarea[name='bio']", "Software Developer and Tech Enthusiast"),
    ("location", "input[name='location']", "San Francisco, CA"),
    ("website", "input[name='website']", "https://johndoe.dev"),
    ("public_profile", "input[name='publicProfile']", "true", "checkbox"),
    ("email_notifications", "input[name='emailNotifications']", "false", "checkbox")
]

for field_name, selector, value, *field_type in profile_data:
    answer_type = field_type[0] if field_type else "text"
    bot.add_form_answer("social.example.com", field_name, selector, value, answer_type)

# Skip tutorial/intro videos
bot.add_video_config(
    "social.example.com",
    video_selector="video.tutorial, iframe.intro-video",
    skip_button_selector=".skip-tutorial, .continue-button",
    auto_skip_delay=5
)
```

### Execution
```bash
python main.py --website "social.example.com"
```

## Survey/Quiz Website

### Scenario
Automating survey completion with answers from Google Sheets.

### Step 1: Export Google Sheets
1. Open your Google Sheet with questions and answers
2. Go to `File > Download > Comma-separated values (.csv)`
3. Save as `survey_answers.csv`

### Step 2: Import Data
```bash
python import_answers.py
```

### Step 3: Configure Website
```python
from src.bot_controller import WebAutomationBot

bot = WebAutomationBot()

# Add survey website
website_id = bot.add_website_config(
    name="survey.example.com",
    url="https://survey.example.com",
    login_url="https://survey.example.com/login",
    username_selector="input[name='email']",
    password_selector="input[name='password']",
    login_button_selector="button[type='submit']"
)

# Add credentials
bot.add_credentials("survey.example.com", "participant@example.com", "survey123")

# The form answers will be imported from the CSV file
```

### Step 4: Run Automation
```bash
python main.py --website "survey.example.com"
```

## Job Application Portal

### Scenario
Automating job applications with resume upload and form filling.

### Configuration
```python
from src.bot_controller import WebAutomationBot

bot = WebAutomationBot()

# Add job portal
website_id = bot.add_website_config(
    name="jobs.example.com",
    url="https://jobs.example.com",
    login_url="https://jobs.example.com/candidate/login",
    username_selector="input[name='email']",
    password_selector="input[name='password']",
    login_button_selector="button[type='submit']"
)

# Add credentials
bot.add_credentials("jobs.example.com", "applicant@example.com", "jobseeker123")

# Add application form data
application_data = [
    ("first_name", "input[name='firstName']", "John"),
    ("last_name", "input[name='lastName']", "Doe"),
    ("email", "input[name='email']", "john.doe@example.com"),
    ("phone", "input[name='phone']", "+1234567890"),
    ("experience", "select[name='experience']", "5-10 years", "select"),
    ("education", "select[name='education']", "Bachelor's Degree", "select"),
    ("salary_expectation", "input[name='salary']", "80000"),
    ("available_immediately", "input[name='availableImmediately']", "true", "checkbox"),
    ("resume", "input[type='file']", "/path/to/resume.pdf", "file"),
    ("cover_letter", "textarea[name='coverLetter']", "Experienced software developer with 5+ years..."),
    ("agree_terms", "input[name='agreeTerms']", "true", "checkbox")
]

for field_name, selector, value, *field_type in application_data:
    answer_type = field_type[0] if field_type else "text"
    bot.add_form_answer("jobs.example.com", field_name, selector, value, answer_type)

# Skip promotional videos
bot.add_video_config(
    "jobs.example.com",
    video_selector="video.company-tour, iframe.promo-video",
    skip_button_selector=".skip-tour, .continue-to-application",
    auto_skip_delay=3
)
```

### Execution
```bash
python main.py --website "jobs.example.com"
```

## Video Streaming Platform

### Scenario
Automating login and skipping advertisements/intro videos.

### Configuration
```python
from src.bot_controller import WebAutomationBot

bot = WebAutomationBot()

# Add streaming platform
website_id = bot.add_website_config(
    name="stream.example.com",
    url="https://stream.example.com",
    login_url="https://stream.example.com/login",
    username_selector="input[name='username']",
    password_selector="input[name='password']",
    login_button_selector="button[type='submit']"
)

# Add credentials
bot.add_credentials("stream.example.com", "viewer123", "streaming456")

# Add profile settings (optional)
profile_data = [
    ("display_name", "input[name='displayName']", "John D"),
    ("autoplay", "input[name='autoplay']", "false", "checkbox"),
    ("hd_quality", "input[name='hdQuality']", "true", "checkbox")
]

for field_name, selector, value, *field_type in profile_data:
    answer_type = field_type[0] if field_type else "text"
    bot.add_form_answer("stream.example.com", field_name, selector, value, answer_type)

# Comprehensive video skipping configuration
bot.add_video_config(
    "stream.example.com",
    video_selector="video, iframe[src*='youtube'], iframe[src*='vimeo']",
    skip_button_selector=".skip-ad, .skip-intro, .continue-watching, .ytp-skip-ad-button",
    auto_skip_delay=2
)
```

### Execution
```bash
python main.py --website "stream.example.com" --skip-forms
```

## Advanced Examples

### Using Browser Profiles for Persistence

```python
from src.browser_manager import get_browser_manager
from src.bot_controller import WebAutomationBot

# Get browser manager
browser_mgr = get_browser_manager()

# Create driver with persistent profile
driver = browser_mgr.create_driver_with_profile("my_profile", headless=False)

# Initialize bot with existing driver
bot = WebAutomationBot()
bot.driver = driver
bot.form_submitter = FormSubmitter(bot.db, driver)
bot.video_skipper = VideoSkipper(bot.db, driver)

# Run automation
bot.run_automation("example.com")

# Save session state
browser_mgr.save_profile_state()
browser_mgr.close_driver()
```

### Custom Browser Configuration

```python
from src.browser_manager import get_browser_manager

browser_mgr = get_browser_manager()

# Custom configuration with proxy
custom_config = {
    'proxy': 'http://proxy.example.com:8080',
    'disable_javascript': False,
    'custom_args': [
        '--disable-web-security',
        '--allow-running-insecure-content'
    ]
}

driver = browser_mgr.create_driver_with_profile(
    "custom_profile", 
    headless=True, 
    custom_config=custom_config
)
```

### Batch Processing Multiple Websites

```python
from src.bot_controller import WebAutomationBot

bot = WebAutomationBot()

# List of websites to process
websites = ["site1.com", "site2.com", "site3.com"]

for website in websites:
    try:
        print(f"Processing {website}...")
        bot.setup()
        success = bot.run_automation(website)
        
        if success:
            print(f"✅ {website} completed successfully")
        else:
            print(f"❌ {website} failed")
        
        bot.cleanup()
        
        # Wait between sites to avoid rate limiting
        import time
        time.sleep(5)
        
    except Exception as e:
        print(f"Error processing {website}: {e}")
        bot.cleanup()
```

### Error Handling and Retry Logic

```python
from src.bot_controller import WebAutomationBot
import time

def run_with_retry(bot, website_name, max_retries=3):
    for attempt in range(max_retries):
        try:
            bot.setup()
            success = bot.run_automation(website_name)
            
            if success:
                print(f"✅ Success on attempt {attempt + 1}")
                return True
            else:
                print(f"⚠️  Failed on attempt {attempt + 1}")
                
        except Exception as e:
            print(f"❌ Error on attempt {attempt + 1}: {e}")
        
        finally:
            bot.cleanup()
        
        if attempt < max_retries - 1:
            wait_time = (attempt + 1) * 10  # Exponential backoff
            print(f"Waiting {wait_time} seconds before retry...")
            time.sleep(wait_time)
    
    return False

# Usage
bot = WebAutomationBot()
success = run_with_retry(bot, "example.com")
```

## Tips and Tricks

### 1. Finding CSS Selectors
Use browser developer tools to find the best selectors:
1. Right-click on element → Inspect
2. Right-click on highlighted HTML → Copy → Copy selector
3. Test selectors in browser console: `document.querySelector('selector')`

### 2. Handling Dynamic Content
For websites with dynamic content:
```python
# Add wait times in configuration
bot.add_video_config("website", "video", ".skip-btn", auto_skip_delay=10)

# Or use custom selectors that wait for elements
dynamic_selector = ".dynamic-content input[name='field']"
```

### 3. Dealing with iFrames
For forms inside iframes:
```python
# The bot automatically handles common iframe scenarios
# For custom iframe handling, specify iframe selector
iframe_selector = "iframe.form-frame"
field_selector = "input[name='field']"
bot.add_form_answer("website", "field", f"{iframe_selector} {field_selector}", "value")
```

### 4. Multiple Form Pages
For multi-page forms:
```python
# Run the bot multiple times, once for each page
# Or configure all fields and let bot handle navigation
```

### 5. Testing Configurations
Always test configurations manually first:
```python
from selenium import webdriver
driver = webdriver.Chrome()
driver.get("https://example.com")
# Test your selectors here
elements = driver.find_elements("css selector", "input[name='username']")
print(f"Found {len(elements)} elements")
```

These examples should help you get started with the Web Automation Bot for various use cases. Remember to always respect website terms of service and applicable laws.
