import os
from dotenv import load_dotenv

load_dotenv()

class Config:
    """Application configuration"""
    SECRET_KEY = os.environ.get('SECRET_KEY') or 'dev-secret-key-change-in-production'
    DEBUG = os.environ.get('DEBUG', 'True').lower() == 'true'
    
    # Database
    DATABASE_PATH = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'data', 'problems.json')
    
    # Search Engine
    MAX_RESULTS = 20
    MIN_SCORE_THRESHOLD = 0.1
    
    # Scraping
    LEETCODE_BASE_URL = 'https://leetcode.com'
    SCRAPING_DELAY = 1  # seconds between requests
    MAX_RETRIES = 3
    
    # Performance
    CACHE_TIMEOUT = 3600  # 1 hour
    SEARCH_TIMEOUT = 0.5  # 500ms max search time
