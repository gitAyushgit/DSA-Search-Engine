#!/usr/bin/env python3
"""
Setup script for DSA Search Engine
"""

import os
import sys
import subprocess
import platform

def check_python_version():
    """Check if Python version is compatible"""
    if sys.version_info < (3, 8):
        print("❌ Python 3.8 or higher is required")
        sys.exit(1)
    print(f"✅ Python {sys.version_info.major}.{sys.version_info.minor} detected")

def install_dependencies():
    """Install required dependencies"""
    print("📦 Installing dependencies...")
    
    try:
        subprocess.check_call([sys.executable, "-m", "pip", "install", "-r", "requirements.txt"])
        print("✅ Dependencies installed successfully")
    except subprocess.CalledProcessError:
        print("❌ Failed to install dependencies")
        sys.exit(1)

def install_playwright_browsers():
    """Install Playwright browsers"""
    print("🌐 Installing Playwright browsers...")
    
    try:
        subprocess.check_call([sys.executable, "-m", "playwright", "install", "chromium"])
        print("✅ Playwright browsers installed")
    except subprocess.CalledProcessError:
        print("⚠️  Failed to install Playwright browsers (scraping may not work)")
        print("   You can install them later with: playwright install")

def create_directories():
    """Create necessary directories"""
    directories = [
        "data",
        "logs",
        "static/css",
        "static/js",
        "templates"
    ]
    
    for directory in directories:
        os.makedirs(directory, exist_ok=True)
    
    print("📁 Directories created")

def check_system_requirements():
    """Check system requirements"""
    print("🔍 Checking system requirements...")
    
    # Check available memory
    try:
        import psutil
        memory = psutil.virtual_memory()
        if memory.total < 2 * 1024 * 1024 * 1024:  # 2GB
            print("⚠️  Low memory detected. Consider closing other applications.")
    except ImportError:
        pass
    
    # Check disk space
    try:
        disk = psutil.disk_usage('.')
        if disk.free < 500 * 1024 * 1024:  # 500MB
            print("⚠️  Low disk space detected.")
    except ImportError:
        pass
    
    print("✅ System requirements check completed")

def run_tests():
    """Run basic tests"""
    print("🧪 Running basic tests...")
    
    try:
        # Test imports
        from app.models import Problem, ProblemDatabase
        from app.search_engine import DSASearchEngine
        from config import Config
        
        # Test database
        database = ProblemDatabase(Config.DATABASE_PATH)
        problems = database.get_all_problems()
        print(f"✅ Database test passed ({len(problems)} problems loaded)")
        
        # Test search engine
        search_engine = DSASearchEngine(database)
        print("✅ Search engine test passed")
        
    except Exception as e:
        print(f"❌ Test failed: {e}")
        return False
    
    return True

def main():
    """Main setup function"""
    print("🚀 DSA Search Engine Setup")
    print("=" * 40)
    
    # Check Python version
    check_python_version()
    
    # Check system requirements
    check_system_requirements()
    
    # Create directories
    create_directories()
    
    # Install dependencies
    install_dependencies()
    
    # Install Playwright browsers
    install_playwright_browsers()
    
    # Run tests
    if run_tests():
        print("\n🎉 Setup completed successfully!")
        print("\nNext steps:")
        print("1. Run the application: python run.py")
        print("2. Open your browser to: http://localhost:5000")
        print("3. Start searching for coding problems!")
        print("\nFor more information, see README.md")
    else:
        print("\n❌ Setup failed. Please check the error messages above.")
        sys.exit(1)

if __name__ == '__main__':
    main()
