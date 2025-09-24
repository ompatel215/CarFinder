#!/usr/bin/env python3
"""
Environment Verification Script for Car Finder Agent Network
This script verifies that your environment variables are set correctly.
"""

import os
import sys
from pathlib import Path

def check_environment():
    """Check if environment variables are properly set"""
    print("🔍 Car Finder Environment Verification")
    print("=" * 50)
    
    # Check if we're in the right directory
    if not Path("config.py").exists():
        print("❌ Error: config.py not found.")
        print("   Make sure you're in the CarFinder project directory.")
        return False
    
    print("✅ Project directory found.")
    
    # Check for .env file
    env_file = Path(".env")
    if env_file.exists():
        print("✅ .env file found.")
    else:
        print("⚠️  .env file not found. Using system environment variables.")
    
    # Try to import and check config
    try:
        from config import settings
        print("✅ Configuration loaded successfully.")
    except ImportError as e:
        print(f"❌ Error importing config: {e}")
        return False
    except Exception as e:
        print(f"❌ Error loading configuration: {e}")
        return False
    
    # Check individual settings
    print("\n📋 Environment Variables Status:")
    print("-" * 40)
    
    # OpenAI API Key (Required)
    if settings.openai_api_key:
        print(f"✅ OpenAI API Key: Set ({len(settings.openai_api_key)} characters)")
        if settings.openai_api_key.startswith("sk-"):
            print("   Format: Valid")
        else:
            print("   Format: ⚠️  Should start with 'sk-'")
    else:
        print("❌ OpenAI API Key: Missing (REQUIRED)")
    
    # Email configuration (Optional)
    if settings.email_username:
        print(f"✅ Email Username: {settings.email_username}")
    else:
        print("ℹ️  Email Username: Not set (optional)")
    
    if settings.email_password:
        print("✅ Email Password: Set")
    else:
        print("ℹ️  Email Password: Not set (optional)")
    
    # Advanced settings
    print(f"⚙️  Scraping Delay: {settings.scraping_delay} seconds")
    print(f"⚙️  Max Concurrent Requests: {settings.max_concurrent_requests}")
    print(f"⚙️  Max Listings Per Search: {settings.max_listings_per_search}")
    print(f"⚙️  Filter Confidence Threshold: {settings.filter_confidence_threshold}")
    
    # Overall status
    print("\n🎯 Overall Status:")
    if settings.openai_api_key and settings.openai_api_key.startswith("sk-"):
        print("✅ Ready to run! All required variables are set.")
        return True
    else:
        print("❌ Setup incomplete. Please set your OpenAI API key.")
        return False

def test_api_connection():
    """Test OpenAI API connection"""
    print("\n🔌 Testing OpenAI API Connection...")
    
    try:
        from config import settings
        if not settings.openai_api_key:
            print("❌ No API key set. Cannot test connection.")
            return False
        
        # Try to import OpenAI
        try:
            from langchain_openai import ChatOpenAI
            print("✅ LangChain OpenAI module imported successfully.")
        except ImportError as e:
            print(f"❌ Error importing LangChain OpenAI: {e}")
            print("   Try running: pip install langchain-openai")
            return False
        
        # Test with a simple LLM call
        try:
            llm = ChatOpenAI(
                model="gpt-3.5-turbo",
                temperature=0.1,
                openai_api_key=settings.openai_api_key
            )
            
            # Simple test call
            response = llm.invoke("Say 'Hello' if you can hear me.")
            print("✅ API connection successful!")
            print(f"   Response: {response.content[:50]}...")
            return True
            
        except Exception as e:
            print(f"❌ API connection failed: {e}")
            return False
            
    except Exception as e:
        print(f"❌ Error testing API: {e}")
        return False

def main():
    """Main verification function"""
    print("🚗 Car Finder Agent Network - Environment Verification")
    print("=" * 60)
    
    # Check environment
    env_ok = check_environment()
    
    if env_ok:
        # Test API connection
        api_ok = test_api_connection()
        
        if api_ok:
            print("\n🎉 Everything looks good! You're ready to use Car Finder.")
            print("\n🚀 Next steps:")
            print("   1. Run the API server: python main.py")
            print("   2. Or test with: python example_usage.py")
            print("   3. Or start the web interface: python web_interface.py")
        else:
            print("\n⚠️  Environment is set up but API connection failed.")
            print("   Check your OpenAI API key and internet connection.")
    else:
        print("\n❌ Environment setup incomplete.")
        print("   Run 'python setup_env.py' to set up your environment variables.")

if __name__ == "__main__":
    main()
