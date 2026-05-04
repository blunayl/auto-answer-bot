from selenium import webdriver
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from selenium.webdriver.support.ui import Select
import time
import logging
from .database import DatabaseManager

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

class FormSubmitter:
    def __init__(self, db_manager, driver):
        self.db = db_manager
        self.driver = driver
        self.wait = WebDriverWait(driver, 10)
    
    def auto_fill_forms(self, website_name):
        """Automatically fill forms on a website using stored answers"""
        try:
            # Get website configuration
            website_config = self.db.get_website(website_name)
            if not website_config:
                logger.error(f"Website '{website_name}' not found in database")
                return False
            
            website_id = website_config[0]
            
            # Get form answers for this website
            form_answers = self.db.get_form_answers(website_id)
            if not form_answers:
                logger.info(f"No form answers found for website '{website_name}'")
                return True
            
            logger.info(f"Found {len(form_answers)} form answers to fill")
            
            # Fill each form field
            for field_name, field_selector, answer_value, answer_type in form_answers:
                success = self._fill_form_field(field_name, field_selector, answer_value, answer_type)
                if success:
                    logger.info(f"Successfully filled field: {field_name}")
                else:
                    logger.warning(f"Failed to fill field: {field_name}")
            
            # Try to submit the form
            return self._submit_form()
            
        except Exception as e:
            logger.error(f"Error during form auto-fill for {website_name}: {e}")
            return False
    
    def _fill_form_field(self, field_name, field_selector, answer_value, answer_type):
        """Fill a single form field"""
        try:
            element = None
            
            # Try the provided selector first
            if field_selector:
                try:
                    element = self.wait.until(
                        EC.presence_of_element_located((By.CSS_SELECTOR, field_selector))
                    )
                except:
                    logger.warning(f"Could not find element with selector '{field_selector}'")
            
            # If no element found with selector, try to find by field name
            if not element:
                element = self._find_element_by_field_name(field_name)
            
            if not element:
                logger.warning(f"Could not find element for field '{field_name}'")
                return False
            
            # Fill the field based on its type
            if answer_type.lower() == 'select':
                return self._fill_select_field(element, answer_value)
            elif answer_type.lower() == 'checkbox':
                return self._fill_checkbox_field(element, answer_value)
            elif answer_type.lower() == 'radio':
                return self._fill_radio_field(element, answer_value, field_name)
            elif answer_type.lower() == 'file':
                return self._fill_file_field(element, answer_value)
            else:
                return self._fill_text_field(element, answer_value)
                
        except Exception as e:
            logger.error(f"Error filling field '{field_name}': {e}")
            return False
    
    def _find_element_by_field_name(self, field_name):
        """Find an element by various field name attributes"""
        selectors = [
            f'[name="{field_name}"]',
            f'[id="{field_name}"]',
            f'[placeholder*="{field_name}" i]',
            f'[aria-label*="{field_name}" i]',
            f'[title*="{field_name}" i]'
        ]
        
        for selector in selectors:
            try:
                element = self.driver.find_element(By.CSS_SELECTOR, selector)
                return element
            except:
                continue
        
        # Try to find by containing text (for labels)
        try:
            labels = self.driver.find_elements(By.TAG_NAME, 'label')
            for label in labels:
                if field_name.lower() in label.text.lower():
                    # Find the input associated with this label
                    for_attr = label.get_attribute('for')
                    if for_attr:
                        return self.driver.find_element(By.ID, for_attr)
                    else:
                        # Check if label contains an input
                        input_elem = label.find_element(By.TAG_NAME, 'input')
                        return input_elem
        except:
            pass
        
        return None
    
    def _fill_text_field(self, element, value):
        """Fill a text-based input field"""
        try:
            # Clear the field first
            element.clear()
            
            # Type the value
            element.send_keys(value)
            
            # Verify the value was entered
            if element.get_attribute('value') == value:
                return True
            else:
                # Try clicking first then typing
                element.click()
                element.clear()
                element.send_keys(value)
                return element.get_attribute('value') == value
                
        except Exception as e:
            logger.error(f"Error filling text field: {e}")
            return False
    
    def _fill_select_field(self, element, value):
        """Fill a select dropdown field"""
        try:
            select = Select(element)
            
            # Try to select by visible text
            try:
                select.select_by_visible_text(value)
                return True
            except:
                pass
            
            # Try to select by value
            try:
                select.select_by_value(value)
                return True
            except:
                pass
            
            # Try to find option containing the text
            options = select.options
            for option in options:
                if value.lower() in option.text.lower():
                    option.click()
                    return True
            
            logger.warning(f"Could not select option '{value}' in dropdown")
            return False
            
        except Exception as e:
            logger.error(f"Error filling select field: {e}")
            return False
    
    def _fill_checkbox_field(self, element, value):
        """Fill a checkbox field"""
        try:
            # Convert value to boolean
            should_check = str(value).lower() in ['true', '1', 'yes', 'on', 'checked']
            
            current_state = element.is_selected()
            
            if should_check and not current_state:
                element.click()
            elif not should_check and current_state:
                element.click()
            
            return element.is_selected() == should_check
            
        except Exception as e:
            logger.error(f"Error filling checkbox field: {e}")
            return False
    
    def _fill_radio_field(self, element, value, field_name):
        """Fill a radio button field"""
        try:
            # Find all radio buttons with the same name
            radio_buttons = self.driver.find_elements(By.CSS_SELECTOR, f'[name="{field_name}"]')
            
            for radio in radio_buttons:
                if radio.get_attribute('value') == value:
                    radio.click()
                    return radio.is_selected()
            
            # Try to find by matching text with associated label
            radio_buttons = self.driver.find_elements(By.CSS_SELECTOR, 'input[type="radio"]')
            for radio in radio_buttons:
                try:
                    label = self.driver.find_element(By.CSS_SELECTOR, f'label[for="{radio.get_attribute("id")}"]')
                    if value.lower() in label.text.lower():
                        radio.click()
                        return radio.is_selected()
                except:
                    continue
            
            logger.warning(f"Could not find radio button with value '{value}'")
            return False
            
        except Exception as e:
            logger.error(f"Error filling radio field: {e}")
            return False
    
    def _fill_file_field(self, element, value):
        """Fill a file input field"""
        try:
            element.send_keys(value)
            return True
        except Exception as e:
            logger.error(f"Error filling file field: {e}")
            return False
    
    def _submit_form(self):
        """Submit the form"""
        try:
            # Look for submit buttons
            submit_selectors = [
                'button[type="submit"]',
                'input[type="submit"]',
                'button:contains("Submit")',
                'button:contains("Save")',
                'button:contains("Continue")',
                'button:contains("Next")',
                'button:contains("Send")',
                'button:contains("Apply")'
            ]
            
            for selector in submit_selectors:
                try:
                    if ':contains(' in selector:
                        # Handle text-based selectors
                        text = selector.split(':contains("')[1].split('")')[0]
                        buttons = self.driver.find_elements(By.TAG_NAME, 'button')
                        for button in buttons:
                            if text.lower() in button.text.lower():
                                button.click()
                                logger.info(f"Form submitted using button with text: {text}")
                                time.sleep(2)  # Wait for submission
                                return True
                    else:
                        submit_button = self.driver.find_element(By.CSS_SELECTOR, selector)
                        submit_button.click()
                        logger.info(f"Form submitted using selector: {selector}")
                        time.sleep(2)  # Wait for submission
                        return True
                except:
                    continue
            
            # Try to find form and submit via JavaScript
            forms = self.driver.find_elements(By.TAG_NAME, 'form')
            for form in forms:
                try:
                    self.driver.execute_script("arguments[0].submit();", form)
                    logger.info("Form submitted via JavaScript")
                    time.sleep(2)
                    return True
                except:
                    continue
            
            logger.warning("Could not find submit button or form")
            return False
            
        except Exception as e:
            logger.error(f"Error submitting form: {e}")
            return False
    
    def wait_for_form_completion(self, timeout=30):
        """Wait for form submission to complete"""
        try:
            # Wait for page to stabilize
            time.sleep(2)
            
            # Check for common success indicators
            success_indicators = [
                'success', 'submitted', 'complete', 'thank you', 'confirmation'
            ]
            
            page_source = self.driver.page_source.lower()
            for indicator in success_indicators:
                if indicator in page_source:
                    logger.info(f"Form submission appears successful - found '{indicator}'")
                    return True
            
            # Check for error indicators
            error_indicators = [
                'error', 'failed', 'required', 'invalid', 'incorrect'
            ]
            
            for indicator in error_indicators:
                if indicator in page_source:
                    logger.warning(f"Form submission may have failed - found '{indicator}'")
                    return False
            
            logger.info("Form submission completed (no clear success/error indicators)")
            return True
            
        except Exception as e:
            logger.error(f"Error checking form completion: {e}")
            return True  # Assume success if we can't verify
