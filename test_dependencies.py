#!/usr/bin/env python3
"""
Test script to verify all dependencies are installed correctly
"""

def test_imports():
    """Test importing all required modules"""
    print("🔍 Testing Car Finder Dependencies...")
    print("=" * 50)
    
    # Test core dependencies
    try:
        import langchain
        print("✅ LangChain: OK")
    except ImportError as e:
        print(f"❌ LangChain: FAILED - {e}")
        return False
    
    try:
        import langchain_openai
        print("✅ LangChain OpenAI: OK")
    except ImportError as e:
        print(f"❌ LangChain OpenAI: FAILED - {e}")
        return False
    
    try:
        import langchain_community
        print("✅ LangChain Community: OK")
    except ImportError as e:
        print(f"❌ LangChain Community: FAILED - {e}")
        return False
    
    # Test web framework
    try:
        import fastapi
        print("✅ FastAPI: OK")
    except ImportError as e:
        print(f"❌ FastAPI: FAILED - {e}")
        return False
    
    try:
        import uvicorn
        print("✅ Uvicorn: OK")
    except ImportError as e:
        print(f"❌ Uvicorn: FAILED - {e}")
        return False
    
    # Test web scraping
    try:
        import beautifulsoup4
        print("✅ BeautifulSoup4: OK")
    except ImportError as e:
        print(f"❌ BeautifulSoup4: FAILED - {e}")
        return False
    
    try:
        import selenium
        print("✅ Selenium: OK")
    except ImportError as e:
        print(f"❌ Selenium: FAILED - {e}")
        return False
    
    # Test data handling
    try:
        import pydantic
        print("✅ Pydantic: OK")
    except ImportError as e:
        print(f"❌ Pydantic: FAILED - {e}")
        return False
    
    try:
        import pandas
        print("✅ Pandas: OK")
    except ImportError as e:
        print(f"❌ Pandas: FAILED - {e}")
        return False
    
    try:
        import numpy
        print("✅ NumPy: OK")
    except ImportError as e:
        print(f"❌ NumPy: FAILED - {e}")
        return False
    
    # Test async support
    try:
        import aiohttp
        print("✅ AioHTTP: OK")
    except ImportError as e:
        print(f"❌ AioHTTP: FAILED - {e}")
        return False
    
    # Test templates
    try:
        import jinja2
        print("✅ Jinja2: OK")
    except ImportError as e:
        print(f"❌ Jinja2: FAILED - {e}")
        return False
    
    return True

def test_car_finder_imports():
    """Test importing Car Finder specific modules"""
    print("\n🚗 Testing Car Finder Modules...")
    print("=" * 50)
    
    try:
        from config import settings
        print("✅ Config: OK")
    except ImportError as e:
        print(f"❌ Config: FAILED - {e}")
        return False
    
    try:
        from models import CarListing, UserPreferences
        print("✅ Models: OK")
    except ImportError as e:
        print(f"❌ Models: FAILED - {e}")
        return False
    
    try:
        from agent_coordinator import AgentCoordinator
        print("✅ Agent Coordinator: OK")
    except ImportError as e:
        print(f"❌ Agent Coordinator: FAILED - {e}")
        return False
    
    try:
        from agents.base_agent import BaseAgent
        print("✅ Base Agent: OK")
    except ImportError as e:
        print(f"❌ Base Agent: FAILED - {e}")
        return False
    
    return True

def main():
    """Main test function"""
    print("🚗 Car Finder Agent Network - Dependency Test")
    print("=" * 60)
    
    # Test basic imports
    basic_ok = test_imports()
    
    if basic_ok:
        # Test Car Finder specific imports
        car_finder_ok = test_car_finder_imports()
        
        if car_finder_ok:
            print("\n🎉 All dependencies are working correctly!")
            print("✅ You're ready to use Car Finder!")
            return True
        else:
            print("\n⚠️  Basic dependencies work but Car Finder modules have issues.")
            print("   Check your project structure and imports.")
            return False
    else:
        print("\n❌ Some dependencies are missing or broken.")
        print("   Run: pip install -r requirements.txt")
        return False

if __name__ == "__main__":
    success = main()
    exit(0 if success else 1)
