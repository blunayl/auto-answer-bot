#!/usr/bin/env python3
"""
Enhanced Course Automation Script for learn.share.com.et
Automates course selection, completion, and video skipping
"""

import sys
import os
import time

# Add src directory to path
sys.path.insert(0, os.path.join(os.path.dirname(__file__), 'src'))

from src.bot_controller import WebAutomationBot
from src.logger_config import get_logger, LogPerformance
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC

logger = get_logger()

class CourseAutomator:
    """Enhanced automation for Moodle courses"""
    
    def __init__(self, username, password):
        self.username = username
        self.password = password
        self.bot = WebAutomationBot(headless=False)
        self.completed_courses = []
        self.current_course = None
        
    def setup_and_login(self):
        """Setup bot and login to platform"""
        logger.info("🚀 Setting up Course Automator...")
        
        # Setup website configuration
        from config.learn_share_com_et import setup_learn_share_com_et
        success = setup_learn_share_com_et(self.username, self.password)
        
        if not success:
            logger.error("❌ Failed to setup website configuration")
            return False
        
        # Setup bot
        self.bot.setup()
        
        # Login
        logger.info("🔐 Logging in to learn.share.com.et...")
        login_success = self.bot.login_manager.login_to_website("learn.share.com.et")
        
        if not login_success:
            logger.error("❌ Login failed")
            return False
        
        logger.info("✅ Login successful!")
        return True
    
    def list_available_courses(self):
        """List all available courses"""
        logger.info("📚 Looking for available courses...")
        
        try:
            # Wait for page to load
            time.sleep(3)
            
            # Look for course cards/links
            course_selectors = [
                '.coursebox',
                '.courselist > .course',
                '[data-region="course-info"]',
                'a[href*="/course/view.php"]',
                '.course-link'
            ]
            
            courses = []
            for selector in course_selectors:
                try:
                    elements = self.bot.driver.find_elements(By.CSS_SELECTOR, selector)
                    if elements:
                        logger.info(f"Found {len(elements)} courses with selector: {selector}")
                        
                        for i, element in enumerate(elements):
                            try:
                                # Try to get course name
                                course_name = ""
                                
                                # Try different ways to get course name
                                name_selectors = ['h3', 'h4', '.coursename', 'a', '.title']
                                for name_sel in name_selectors:
                                    try:
                                        name_elem = element.find_element(By.CSS_SELECTOR, name_sel)
                                        course_name = name_elem.text.strip()
                                        if course_name:
                                            break
                                    except:
                                        continue
                                
                                # Try to get course link
                                course_link = ""
                                try:
                                    link_elem = element.find_element(By.TAG_NAME, 'a')
                                    course_link = link_elem.get_attribute('href')
                                except:
                                    try:
                                        course_link = element.get_attribute('href')
                                    except:
                                        pass
                                
                                if course_name or course_link:
                                    courses.append({
                                        'index': i,
                                        'name': course_name or f"Course {i+1}",
                                        'link': course_link,
                                        'element': element
                                    })
                            except Exception as e:
                                logger.debug(f"Error processing course {i}: {e}")
                                continue
                        
                        if courses:
                            break
                except:
                    continue
            
            if not courses:
                logger.warning("No courses found with standard selectors")
                # Try to find any links that look like courses
                all_links = self.bot.driver.find_elements(By.TAG_NAME, 'a')
                for link in all_links:
                    href = link.get_attribute('href') or ''
                    if '/course/view.php' in href:
                        course_name = link.text.strip() or f"Course {len(courses)+1}"
                        courses.append({
                            'index': len(courses),
                            'name': course_name,
                            'link': href,
                            'element': link
                        })
            
            logger.info(f"📊 Found {len(courses)} courses total")
            return courses
            
        except Exception as e:
            logger.error(f"Error listing courses: {e}")
            return []
    
    def select_courses(self, courses, min_courses=2):
        """Select courses to complete"""
        logger.info(f"🎯 Selecting {min_courses} courses to complete...")
        
        if len(courses) < min_courses:
            logger.warning(f"Only {len(courses)} courses available, completing all")
            return courses[:min_courses]
        
        # Show available courses
        print(f"\n📚 Available Courses:")
        for i, course in enumerate(courses[:10]):  # Show first 10
            print(f"{i+1}. {course['name']}")
        
        # Auto-select first 2 courses for automation
        selected = courses[:min_courses]
        logger.info(f"🎯 Auto-selected courses: {[c['name'] for c in selected]}")
        
        return selected
    
    def complete_course(self, course):
        """Complete a single course"""
        logger.info(f"🎓 Starting course: {course['name']}")
        self.current_course = course['name']
        
        try:
            # Navigate to course
            if course['link']:
                self.bot.driver.get(course['link'])
                logger.info(f"📍 Navigated to: {course['link']}")
            else:
                # Try clicking the course element
                course['element'].click()
                logger.info("📍 Clicked on course element")
            
            time.sleep(3)
            
            # Complete activities in course
            activities_completed = self.complete_course_activities()
            
            self.completed_courses.append({
                'name': course['name'],
                'activities_completed': activities_completed
            })
            
            logger.info(f"✅ Course completed: {course['name']}")
            return True
            
        except Exception as e:
            logger.error(f"❌ Error completing course {course['name']}: {e}")
            return False
    
    def complete_course_activities(self):
        """Complete all activities in a course"""
        logger.info("📋 Looking for course activities...")
        
        activities_completed = 0
        
        try:
            # Look for different types of activities
            activity_selectors = [
                ('quiz', 'a[href*="/mod/quiz/"]'),
                ('assignment', 'a[href*="/mod/assign/"]'),
                ('forum', 'a[href*="/mod/forum/"]'),
                ('resource', 'a[href*="/mod/resource/"]'),
                ('page', 'a[href*="/mod/page/"]'),
                ('url', 'a[href*="/mod/url/"]'),
                ('video', 'a[href*="/mod/video/"]')
            ]
            
            for activity_type, selector in activity_selectors:
                try:
                    activities = self.bot.driver.find_elements(By.CSS_SELECTOR, selector)
                    logger.info(f"Found {len(activities)} {activity_type} activities")
                    
                    for activity in activities:
                        try:
                            activity_name = activity.text.strip()
                            if not activity_name:
                                continue
                            
                            logger.info(f"📝 Completing {activity_type}: {activity_name}")
                            
                            # Click on activity
                            activity.click()
                            time.sleep(2)
                            
                            # Complete based on activity type
                            if activity_type == 'quiz':
                                completed = self.complete_quiz()
                            elif activity_type == 'assignment':
                                completed = self.complete_assignment()
                            elif activity_type == 'forum':
                                completed = self.complete_forum()
                            else:
                                completed = self.complete_resource()
                            
                            if completed:
                                activities_completed += 1
                                logger.info(f"✅ Completed {activity_type}: {activity_name}")
                            
                            # Go back to course
                            self.bot.driver.back()
                            time.sleep(1)
                            
                        except Exception as e:
                            logger.debug(f"Error completing {activity_type}: {e}")
                            continue
                            
                except:
                    continue
            
            # Also try to complete any visible forms
            forms_completed = self.complete_visible_forms()
            activities_completed += forms_completed
            
            logger.info(f"📊 Completed {activities_completed} activities in course")
            return activities_completed
            
        except Exception as e:
            logger.error(f"Error completing course activities: {e}")
            return 0
    
    def complete_quiz(self):
        """Complete a quiz with auto-answers"""
        logger.info("📝 Completing quiz...")
        
        try:
            # Look for quiz questions
            question_selectors = [
                '.que',
                '.question',
                '[data-region="question"]',
                '.formulation'
            ]
            
            questions_completed = 0
            
            for selector in question_selectors:
                questions = self.bot.driver.find_elements(By.CSS_SELECTOR, selector)
                if questions:
                    logger.info(f"Found {len(questions)} quiz questions")
                    
                    for question in questions:
                        try:
                            # Try to answer the question
                            answered = self.bot.form_submitter._fill_form_field(
                                f"question_{questions_completed}", 
                                None, 
                                "Auto Answer"  # Default answer
                            )
                            if answered:
                                questions_completed += 1
                        except:
                            continue
                    
                    break
            
            # Submit quiz
            submit_buttons = self.bot.driver.find_elements(By.CSS_SELECTOR, 
                'button[type="submit"], input[type="submit"], .submitbtn')
            for button in submit_buttons:
                try:
                    if 'submit' in button.text.lower() or 'finish' in button.text.lower():
                        button.click()
                        logger.info("✅ Quiz submitted")
                        time.sleep(2)
                        return True
                except:
                    continue
            
            return questions_completed > 0
            
        except Exception as e:
            logger.error(f"Error completing quiz: {e}")
            return False
    
    def complete_assignment(self):
        """Complete an assignment"""
        logger.info("📝 Completing assignment...")
        
        try:
            # Fill assignment form
            form_success = self.bot.form_submitter.auto_fill_forms("learn.share.com.et")
            
            if form_success:
                # Submit assignment
                submit_buttons = self.bot.driver.find_elements(By.CSS_SELECTOR, 
                    'button[type="submit"], input[type="submit"]')
                for button in submit_buttons:
                    try:
                        if 'save' in button.text.lower() or 'submit' in button.text.lower():
                            button.click()
                            logger.info("✅ Assignment submitted")
                            time.sleep(2)
                            return True
                    except:
                        continue
            
            return form_success
            
        except Exception as e:
            logger.error(f"Error completing assignment: {e}")
            return False
    
    def complete_forum(self):
        """Complete a forum activity"""
        logger.info("💬 Completing forum activity...")
        
        try:
            # Look for forum post form
            textareas = self.bot.driver.find_elements(By.CSS_SELECTOR, 'textarea')
            for textarea in textareas:
                try:
                    textarea.clear()
                    textarea.send_keys("Auto-generated forum post content.")
                    logger.info("📝 Forum post content added")
                except:
                    continue
            
            # Submit forum post
            submit_buttons = self.bot.driver.find_elements(By.CSS_SELECTOR, 
                'button[type="submit"], input[type="submit"]')
            for button in submit_buttons:
                try:
                    if 'post' in button.text.lower() or 'submit' in button.text.lower():
                        button.click()
                        logger.info("✅ Forum post submitted")
                        time.sleep(2)
                        return True
                except:
                    continue
            
            return len(textareas) > 0
            
        except Exception as e:
            logger.error(f"Error completing forum: {e}")
            return False
    
    def complete_resource(self):
        """Complete a resource activity (view/download)"""
        logger.info("📄 Viewing resource...")
        
        try:
            # Just wait a bit to simulate viewing
            time.sleep(2)
            
            # Look for download links or content
            links = self.bot.driver.find_elements(By.TAG_NAME, 'a')
            for link in links:
                try:
                    href = link.get_attribute('href') or ''
                    if href.endswith(('.pdf', '.doc', '.docx', '.ppt', '.pptx')):
                        logger.info(f"📥 Found resource: {link.text}")
                        # Don't actually download, just acknowledge
                except:
                    continue
            
            return True
            
        except Exception as e:
            logger.error(f"Error completing resource: {e}")
            return False
    
    def complete_visible_forms(self):
        """Complete any visible forms on the page"""
        try:
            form_success = self.bot.form_submitter.auto_fill_forms("learn.share.com.et")
            if form_success:
                logger.info("📝 Completed visible forms")
                return 1
            return 0
        except:
            return 0
    
    def skip_videos(self):
        """Skip any videos that appear"""
        logger.info("🎥 Skipping videos...")
        
        try:
            video_success = self.bot.video_skipper.skip_videos("learn.share.com.et")
            return video_success
        except Exception as e:
            logger.error(f"Error skipping videos: {e}")
            return False
    
    def run_automation(self, min_courses=2):
        """Run complete course automation"""
        logger.info(f"🚀 Starting course automation for {min_courses} courses...")
        
        try:
            # Setup and login
            if not self.setup_and_login():
                return False
            
            # List available courses
            courses = self.list_available_courses()
            if not courses:
                logger.error("❌ No courses found")
                return False
            
            # Select courses to complete
            selected_courses = self.select_courses(courses, min_courses)
            
            # Complete each selected course
            for course in selected_courses:
                logger.info(f"🎓 Working on course: {course['name']}")
                
                # Complete course
                success = self.complete_course(course)
                
                if success:
                    # Skip videos if any
                    self.skip_videos()
                    
                    # Wait between courses
                    time.sleep(3)
                else:
                    logger.warning(f"⚠️  Could not complete course: {course['name']}")
            
            # Show summary
            self.show_completion_summary()
            
            return len(self.completed_courses) >= min_courses
            
        except Exception as e:
            logger.error(f"❌ Error in automation: {e}")
            return False
    
    def show_completion_summary(self):
        """Show summary of completed courses"""
        print("\n" + "="*50)
        print("🎓 COURSE COMPLETION SUMMARY")
        print("="*50)
        
        for course in self.completed_courses:
            print(f"✅ {course['name']}")
            print(f"   Activities completed: {course['activities_completed']}")
            print()
        
        print(f"📊 Total courses completed: {len(self.completed_courses)}")
        print("="*50)
    
    def cleanup(self):
        """Clean up resources"""
        if self.bot:
            self.bot.cleanup()

def main():
    """Main function"""
    print("🎓 learn.share.com.et Course Automator")
    print("="*50)
    print()
    
    # Get credentials
    username = input("Enter your username: ").strip()
    password = input("Enter your password: ").strip()
    
    if not username or not password:
        print("❌ Username and password are required!")
        return
    
    # Get number of courses to complete
    try:
        min_courses = int(input("How many courses to complete? (default: 2): ").strip() or "2")
        min_courses = max(1, min_courses)  # At least 1 course
    except:
        min_courses = 2
    
    print(f"\n🚀 Starting automation for {min_courses} course(s)...")
    
    # Create and run automator
    automator = CourseAutomator(username, password)
    
    try:
        success = automator.run_automation(min_courses)
        
        if success:
            print("\n🎉 Automation completed successfully!")
        else:
            print("\n⚠️  Automation completed with some issues")
            
    except KeyboardInterrupt:
        print("\n\n⏹️  Automation interrupted by user")
    except Exception as e:
        print(f"\n❌ Unexpected error: {e}")
    finally:
        automator.cleanup()

if __name__ == "__main__":
    main()
