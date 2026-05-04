from selenium import webdriver
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from selenium.webdriver.common.action_chains import ActionChains
import time
import logging
from .database import DatabaseManager

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

class VideoSkipper:
    def __init__(self, db_manager, driver):
        self.db = db_manager
        self.driver = driver
        self.wait = WebDriverWait(driver, 10)
        self.actions = ActionChains(driver)
    
    def skip_videos(self, website_name):
        """Automatically skip videos on a website"""
        try:
            # Get website configuration
            website_config = self.db.get_website(website_name)
            if not website_config:
                logger.error(f"Website '{website_name}' not found in database")
                return False
            
            website_id = website_config[0]
            
            # Get video configuration for this website
            video_config = self.db.get_video_config(website_id)
            if not video_config:
                logger.info(f"No video configuration found for website '{website_name}'")
                return True
            
            video_selector, skip_button_selector, auto_skip_delay = video_config
            
            logger.info(f"Starting video skipper for {website_name} with {auto_skip_delay}s delay")
            
            # Monitor and skip videos
            return self._monitor_and_skip_videos(video_selector, skip_button_selector, auto_skip_delay)
            
        except Exception as e:
            logger.error(f"Error in video skipper for {website_name}: {e}")
            return False
    
    def _monitor_and_skip_videos(self, video_selector, skip_button_selector, auto_skip_delay):
        """Monitor page for videos and skip them"""
        try:
            skip_count = 0
            max_skips = 50  # Prevent infinite loops
            check_interval = 2  # Check every 2 seconds
            
            while skip_count < max_skips:
                # Look for videos
                videos_found = self._find_videos(video_selector)
                
                if videos_found:
                    logger.info(f"Found {len(videos_found)} video(s) to process")
                    
                    for video in videos_found:
                        if self._skip_single_video(video, skip_button_selector, auto_skip_delay):
                            skip_count += 1
                            logger.info(f"Successfully skipped video #{skip_count}")
                
                # Check if there are any skip buttons visible
                skip_buttons = self._find_skip_buttons(skip_button_selector)
                if skip_buttons:
                    for button in skip_buttons:
                        if self._click_skip_button(button):
                            skip_count += 1
                            logger.info(f"Clicked skip button #{skip_count}")
                
                # Wait before next check
                time.sleep(check_interval)
                
                # Check if we're still on the same page (might have navigated away)
                if self._should_stop_monitoring():
                    logger.info("Stopping video monitoring - page changed or no videos detected")
                    break
            
            logger.info(f"Video skipping completed. Total skips: {skip_count}")
            return True
            
        except Exception as e:
            logger.error(f"Error monitoring videos: {e}")
            return False
    
    def _find_videos(self, video_selector):
        """Find video elements on the page"""
        videos = []
        
        try:
            if video_selector:
                # Use custom selector if provided
                video_elements = self.driver.find_elements(By.CSS_SELECTOR, video_selector)
                videos.extend(video_elements)
            else:
                # Try common video selectors
                common_selectors = [
                    'video',
                    'iframe[src*="youtube"]',
                    'iframe[src*="vimeo"]',
                    'iframe[src*="dailymotion"]',
                    'iframe[src*="twitch"]',
                    'div[class*="video" i]',
                    'div[class*="player" i]',
                    'div[id*="video" i]',
                    'div[id*="player" i]',
                    '[data-video]',
                    '[data-player]'
                ]
                
                for selector in common_selectors:
                    try:
                        elements = self.driver.find_elements(By.CSS_SELECTOR, selector)
                        videos.extend(elements)
                    except:
                        continue
            
            # Filter out already processed videos
            unique_videos = []
            seen_videos = set()
            
            for video in videos:
                video_id = video.get_attribute('id') or video.get_attribute('src') or str(hash(str(video.get_attribute('outerHTML'))))
                if video_id not in seen_videos:
                    seen_videos.add(video_id)
                    unique_videos.append(video)
            
            return unique_videos
            
        except Exception as e:
            logger.error(f"Error finding videos: {e}")
            return []
    
    def _find_skip_buttons(self, skip_button_selector):
        """Find skip buttons on the page"""
        skip_buttons = []
        
        try:
            if skip_button_selector:
                # Use custom selector if provided
                buttons = self.driver.find_elements(By.CSS_SELECTOR, skip_button_selector)
                skip_buttons.extend(buttons)
            else:
                # Try common skip button selectors
                common_selectors = [
                    'button:contains("Skip")',
                    'button:contains("skip")',
                    'button:contains("Skip Ad")',
                    'button:contains("Skip Advertisement")',
                    'button[class*="skip" i]',
                    'button[id*="skip" i]',
                    'a:contains("Skip")',
                    'a:contains("skip")',
                    'div[class*="skip" i]:not([disabled])',
                    'span[class*="skip" i]',
                    '[data-skip]',
                    '.skip-button',
                    '.video-skip',
                    '.ad-skip'
                ]
                
                for selector in common_selectors:
                    try:
                        if ':contains(' in selector:
                            # Handle text-based selectors
                            text = selector.split(':contains("')[1].split('")')[0]
                            elements = self.driver.find_elements(By.TAG_NAME, 'button')
                            for element in elements:
                                if text.lower() in element.text.lower() and element.is_displayed() and element.is_enabled():
                                    skip_buttons.append(element)
                            
                            # Also check anchor tags
                            elements = self.driver.find_elements(By.TAG_NAME, 'a')
                            for element in elements:
                                if text.lower() in element.text.lower() and element.is_displayed():
                                    skip_buttons.append(element)
                        else:
                            elements = self.driver.find_elements(By.CSS_SELECTOR, selector)
                            for element in elements:
                                if element.is_displayed() and (element.tag_name != 'button' or element.is_enabled()):
                                    skip_buttons.append(element)
                    except:
                        continue
            
            return skip_buttons
            
        except Exception as e:
            logger.error(f"Error finding skip buttons: {e}")
            return []
    
    def _skip_single_video(self, video, skip_button_selector, auto_skip_delay):
        """Skip a single video"""
        try:
            # Try to get video element and check if it's playing
            if video.tag_name.lower() == 'video':
                return self._skip_html5_video(video, auto_skip_delay)
            elif video.tag_name.lower() == 'iframe':
                return self._skip_iframe_video(video, skip_button_selector, auto_skip_delay)
            else:
                return self._skip_embedded_video(video, skip_button_selector, auto_skip_delay)
                
        except Exception as e:
            logger.error(f"Error skipping video: {e}")
            return False
    
    def _skip_html5_video(self, video_element, auto_skip_delay):
        """Skip an HTML5 video"""
        try:
            # Check if video is playing
            if not video_element.is_displayed():
                return False
            
            # Try to fast forward to the end
            try:
                duration = self.driver.execute_script("return arguments[0].duration", video_element)
                if duration and duration > 0:
                    self.driver.execute_script("arguments[0].currentTime = arguments[0].duration - 1", video_element)
                    logger.info("Fast-forwarded HTML5 video to end")
                    time.sleep(1)
                    return True
            except:
                pass
            
            # Try to pause and seek
            try:
                self.driver.execute_script("arguments[0].pause()", video_element)
                self.driver.execute_script("arguments[0].currentTime = arguments[0].duration", video_element)
                return True
            except:
                pass
            
            return False
            
        except Exception as e:
            logger.error(f"Error skipping HTML5 video: {e}")
            return False
    
    def _skip_iframe_video(self, iframe, skip_button_selector, auto_skip_delay):
        """Skip a video in an iframe"""
        try:
            # Switch to iframe
            self.driver.switch_to.frame(iframe)
            
            # Look for skip buttons inside iframe
            skip_buttons = self._find_skip_buttons(skip_button_selector)
            for button in skip_buttons:
                if self._click_skip_button(button):
                    self.driver.switch_to.default_content()
                    return True
            
            # Try common YouTube skip methods
            if 'youtube' in iframe.get_attribute('src').lower():
                if self._skip_youtube_video():
                    self.driver.switch_to.default_content()
                    return True
            
            # Switch back to main content
            self.driver.switch_to.default_content()
            return False
            
        except Exception as e:
            logger.error(f"Error skipping iframe video: {e}")
            try:
                self.driver.switch_to.default_content()
            except:
                pass
            return False
    
    def _skip_embedded_video(self, video_container, skip_button_selector, auto_skip_delay):
        """Skip an embedded video player"""
        try:
            # Look for skip buttons within or near the video container
            skip_buttons = self._find_skip_buttons(skip_button_selector)
            
            # Filter buttons that are near this video container
            for button in skip_buttons:
                if self._is_button_near_video(button, video_container):
                    if self._click_skip_button(button):
                        return True
            
            # Try to click on the video itself to reveal controls
            try:
                video_container.click()
                time.sleep(1)
                
                # Look for skip buttons again
                new_skip_buttons = self._find_skip_buttons(skip_button_selector)
                for button in new_skip_buttons:
                    if self._click_skip_button(button):
                        return True
                        
            except:
                pass
            
            return False
            
        except Exception as e:
            logger.error(f"Error skipping embedded video: {e}")
            return False
    
    def _skip_youtube_video(self):
        """Skip YouTube video specifically"""
        try:
            # Try common YouTube skip selectors
            youtube_selectors = [
                '.ytp-skip-ad-button',
                '.ytp-ad-skip-button',
                'button[aria-label*="Skip" i]',
                'button[title*="Skip" i]',
                '.videoAdUiSkipButton'
            ]
            
            for selector in youtube_selectors:
                try:
                    skip_button = self.driver.find_element(By.CSS_SELECTOR, selector)
                    if skip_button.is_displayed() and skip_button.is_enabled():
                        skip_button.click()
                        logger.info("Clicked YouTube skip button")
                        return True
                except:
                    continue
            
            return False
            
        except Exception as e:
            logger.error(f"Error skipping YouTube video: {e}")
            return False
    
    def _click_skip_button(self, button):
        """Click a skip button safely"""
        try:
            # Scroll into view if needed
            self.driver.execute_script("arguments[0].scrollIntoView({block: 'center'});", button)
            time.sleep(0.5)
            
            # Try regular click
            try:
                button.click()
                return True
            except:
                pass
            
            # Try JavaScript click
            try:
                self.driver.execute_script("arguments[0].click();", button)
                return True
            except:
                pass
            
            # Try action chains click
            try:
                self.actions.move_to_element(button).click().perform()
                return True
            except:
                pass
            
            return False
            
        except Exception as e:
            logger.error(f"Error clicking skip button: {e}")
            return False
    
    def _is_button_near_video(self, button, video_container):
        """Check if a button is near a video container"""
        try:
            # Get positions
            button_rect = button.rect
            video_rect = video_container.rect
            
            # Check if button is within reasonable distance of video
            distance_threshold = 200  # pixels
            
            # Simple distance check
            x_distance = abs(button_rect['x'] - video_rect['x'])
            y_distance = abs(button_rect['y'] - video_rect['y'])
            
            return x_distance < distance_threshold or y_distance < distance_threshold
            
        except:
            return True  # Assume it's near if we can't determine
    
    def _should_stop_monitoring(self):
        """Check if we should stop monitoring for videos"""
        try:
            # Check if URL contains 'complete', 'finished', 'done', etc.
            current_url = self.driver.current_url.lower()
            stop_indicators = ['complete', 'finished', 'done', 'thank', 'success', 'result']
            
            for indicator in stop_indicators:
                if indicator in current_url:
                    return True
            
            # Check page source for completion indicators
            page_source = self.driver.page_source.lower()
            completion_indicators = ['thank you', 'complete', 'finished', 'done', 'success']
            
            for indicator in completion_indicators:
                if indicator in page_source:
                    return True
            
            return False
            
        except:
            return False
