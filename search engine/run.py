#!/usr/bin/env python3
"""
DSA Search Engine - Main Application Runner
"""

import os
import sys
import asyncio
from app import create_app
from app.models import ProblemDatabase
from scraper.data_processor import DataProcessor
from config import Config

def initialize_sample_data():
    """Initialize the database with sample data if empty"""
    database = ProblemDatabase(Config.DATABASE_PATH)
    
    if len(database.get_all_problems()) == 0:
        print("No problems found in database. Initializing with sample data...")
        
        # Create sample problems
        processor = DataProcessor(database)
        sample_problems = processor.generate_sample_data(100)
        
        # Add problems to database
        for problem in sample_problems:
            database.add_problem(problem)
        
        print(f"Initialized database with {len(sample_problems)} sample problems")
        
        # Refresh search index
        from app.search_engine import DSASearchEngine
        search_engine = DSASearchEngine(database)
        print("Search index built successfully")
        
        return True
    else:
        print(f"Database already contains {len(database.get_all_problems())} problems")
        return False

def run_scraper():
    """Run the LeetCode scraper to collect problems"""
    print("Starting LeetCode scraper...")
    
    try:
        from scraper.leetcode_scraper import LeetCodeScraper
        from app.models import ProblemDatabase
        from scraper.data_processor import DataProcessor
        
        database = ProblemDatabase(Config.DATABASE_PATH)
        processor = DataProcessor(database)
        
        # Run scraper
        scraper = LeetCodeScraper()
        
        # Use asyncio to run the async scraper
        async def scrape():
            problems = await scraper.scrape_problems(max_problems=100)  # Start with 100 for testing
            processed_problems = processor.process_problems(problems)
            
            # Add to database
            for problem in processed_problems:
                database.add_problem(problem)
            
            print(f"Scraped and processed {len(processed_problems)} problems")
            
            # Refresh search index
            from app.search_engine import DSASearchEngine
            search_engine = DSASearchEngine(database)
            print("Search index updated")
        
        asyncio.run(scrape())
        
    except Exception as e:
        print(f"Error running scraper: {e}")
        print("Falling back to sample data...")
        initialize_sample_data()

def main():
    """Main application entry point"""
    print("🚀 Starting DSA Search Engine...")
    
    # Check if we need to initialize data
    if not os.path.exists(Config.DATABASE_PATH) or os.path.getsize(Config.DATABASE_PATH) == 0:
        initialize_sample_data()
    
    # Create Flask app
    app = create_app()
    
    # Print startup information
    database = ProblemDatabase(Config.DATABASE_PATH)
    problem_count = len(database.get_all_problems())
    
    print(f"📊 Database loaded with {problem_count} problems")
    print(f"🔍 Search engine ready")
    print(f"🌐 Starting web server on http://localhost:5000")
    print(f"📝 API endpoints available at /api/*")
    
    # Run the application
    app.run(
        host='0.0.0.0',
        port=5000,
        debug=Config.DEBUG,
        threaded=True
    )

if __name__ == '__main__':
    # Handle command line arguments
    if len(sys.argv) > 1:
        command = sys.argv[1]
        
        if command == 'scrape':
            run_scraper()
        elif command == 'init':
            initialize_sample_data()
        elif command == 'help':
            print("""
DSA Search Engine - Available Commands:

  python run.py          - Start the web server
  python run.py scrape   - Run LeetCode scraper
  python run.py init     - Initialize with sample data
  python run.py help     - Show this help message

For more information, see README.md
            """)
        else:
            print(f"Unknown command: {command}")
            print("Use 'python run.py help' for available commands")
    else:
        main()
