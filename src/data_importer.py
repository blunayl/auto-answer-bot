"""
Data Importer for Web Automation Bot
Import questions and answers from various sources including Google Sheets
"""

import pandas as pd
import json
import csv
import logging
from .database import DatabaseManager

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

class DataImporter:
    def __init__(self, db_manager=None):
        self.db = db_manager if db_manager else DatabaseManager()
    
    def import_from_csv(self, csv_file_path, website_name, question_col='question', answer_col='answer'):
        """Import Q&A from CSV file"""
        try:
            df = pd.read_csv(csv_file_path)
            return self._import_dataframe(df, website_name, question_col, answer_col)
        except Exception as e:
            logger.error(f"Error importing from CSV: {e}")
            return False
    
    def import_from_json(self, json_file_path, website_name):
        """Import Q&A from JSON file"""
        try:
            with open(json_file_path, 'r', encoding='utf-8') as f:
                data = json.load(f)
            
            if isinstance(data, list):
                # List of dictionaries
                df = pd.DataFrame(data)
            elif isinstance(data, dict):
                # Single dictionary or nested structure
                if 'questions' in data:
                    df = pd.DataFrame(data['questions'])
                else:
                    df = pd.DataFrame([data])
            else:
                logger.error("Invalid JSON format")
                return False
            
            return self._import_dataframe(df, website_name, 'question', 'answer')
        except Exception as e:
            logger.error(f"Error importing from JSON: {e}")
            return False
    
    def import_from_google_sheets_csv_export(self, csv_file_path, website_name):
        """
        Import from Google Sheets CSV export
        Google Sheets: File > Download > CSV
        """
        try:
            # Try to detect column names automatically
            df = pd.read_csv(csv_file_path)
            
            # Common column name variations
            question_candidates = ['question', 'questions', 'q', 'prompt', 'problem', 'item']
            answer_candidates = ['answer', 'answers', 'a', 'response', 'solution', 'correct']
            
            question_col = None
            answer_col = None
            
            # Find question column
            for col in df.columns:
                if col.lower().strip() in [q.lower() for q in question_candidates]:
                    question_col = col
                    break
            
            # Find answer column
            for col in df.columns:
                if col.lower().strip() in [a.lower() for a in answer_candidates]:
                    answer_col = col
                    break
            
            # If not found, use first two columns
            if not question_col and len(df.columns) >= 1:
                question_col = df.columns[0]
                logger.info(f"Using first column as question: {question_col}")
            
            if not answer_col and len(df.columns) >= 2:
                answer_col = df.columns[1]
                logger.info(f"Using second column as answer: {answer_col}")
            
            if not question_col or not answer_col:
                logger.error("Could not identify question and answer columns")
                return False
            
            logger.info(f"Using columns - Question: {question_col}, Answer: {answer_col}")
            return self._import_dataframe(df, website_name, question_col, answer_col)
            
        except Exception as e:
            logger.error(f"Error importing from Google Sheets CSV: {e}")
            return False
    
    def _import_dataframe(self, df, website_name, question_col, answer_col):
        """Import Q&A from pandas DataFrame"""
        try:
            # Get website ID
            website_config = self.db.get_website(website_name)
            if not website_config:
                logger.error(f"Website '{website_name}' not found. Please add it first.")
                return False
            
            website_id = website_config[0]
            
            # Clean data
            df = df.dropna(subset=[question_col, answer_col])
            
            imported_count = 0
            for _, row in df.iterrows():
                question = str(row[question_col]).strip()
                answer = str(row[answer_col]).strip()
                
                if question and answer:
                    # Create field name from question (lowercase, replace spaces with underscores)
                    field_name = question.lower().replace(' ', '_').replace('?', '').replace('.', '')
                    field_name = ''.join(c for c in field_name if c.isalnum() or c == '_')
                    
                    # Add to database
                    self.db.add_form_answer(
                        website_id=website_id,
                        field_name=field_name,
                        field_selector=None,  # Let bot auto-detect
                        answer_value=answer,
                        answer_type='text'
                    )
                    imported_count += 1
                    logger.info(f"Imported: {question} -> {answer}")
            
            logger.info(f"Successfully imported {imported_count} Q&A pairs for {website_name}")
            return True
            
        except Exception as e:
            logger.error(f"Error importing DataFrame: {e}")
            return False
    
    def create_sample_csv(self, output_path="sample_questions.csv"):
        """Create a sample CSV file for reference"""
        try:
            sample_data = {
                'question': [
                    'What is your name?',
                    'What is your email address?',
                    'What is your phone number?',
                    'What is your experience level?',
                    'Do you agree to the terms?'
                ],
                'answer': [
                    'John Doe',
                    'john.doe@example.com',
                    '+1234567890',
                    'Intermediate',
                    'Yes'
                ]
            }
            
            df = pd.DataFrame(sample_data)
            df.to_csv(output_path, index=False)
            logger.info(f"Sample CSV created at: {output_path}")
            return True
            
        except Exception as e:
            logger.error(f"Error creating sample CSV: {e}")
            return False
    
    def list_imported_data(self, website_name):
        """List all imported Q&A for a website"""
        try:
            website_config = self.db.get_website(website_name)
            if not website_config:
                logger.error(f"Website '{website_name}' not found")
                return []
            
            website_id = website_config[0]
            answers = self.db.get_form_answers(website_id)
            
            logger.info(f"Imported Q&A for {website_name}:")
            for field_name, field_selector, answer_value, answer_type in answers:
                logger.info(f"  {field_name}: {answer_value}")
            
            return answers
            
        except Exception as e:
            logger.error(f"Error listing imported data: {e}")
            return []

def main():
    """Command line interface for data import"""
    import argparse
    
    parser = argparse.ArgumentParser(description='Import Q&A data into Web Automation Bot')
    parser.add_argument('--file', '-f', required=True, help='Path to data file (CSV or JSON)')
    parser.add_argument('--website', '-w', required=True, help='Website name')
    parser.add_argument('--type', '-t', choices=['csv', 'json', 'google-csv'], default='csv', 
                       help='File type (default: csv)')
    parser.add_argument('--question-col', default='question', help='Question column name (CSV only)')
    parser.add_argument('--answer-col', default='answer', help='Answer column name (CSV only)')
    parser.add_argument('--create-sample', action='store_true', help='Create sample CSV file')
    
    args = parser.parse_args()
    
    importer = DataImporter()
    
    try:
        if args.create_sample:
            importer.create_sample_csv()
            print("Sample CSV file created!")
            return
        
        # Import data
        if args.type == 'csv':
            success = importer.import_from_csv(args.file, args.website, args.question_col, args.answer_col)
        elif args.type == 'json':
            success = importer.import_from_json(args.file, args.website)
        elif args.type == 'google-csv':
            success = importer.import_from_google_sheets_csv_export(args.file, args.website)
        
        if success:
            print(f"Successfully imported data for {args.website}")
            # List imported data
            importer.list_imported_data(args.website)
        else:
            print("Import failed!")
            
    except Exception as e:
        print(f"Error: {e}")

if __name__ == "__main__":
    main()
