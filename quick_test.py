#!/usr/bin/env python3
"""
Quick test to verify Car Finder is working
"""

def main():
    print("🚗 Car Finder Quick Test")
    print("=" * 30)
    
    try:
        # Test basic imports
        print("Testing imports...")
        from config import settings
        print("✅ Config imported")
        
        from models import CarListing, UserPreferences
        print("✅ Models imported")
        
        from agent_coordinator import AgentCoordinator
        print("✅ Agent Coordinator imported")
        
        # Test environment variables
        print(f"\nEnvironment check:")
        print(f"OpenAI API Key: {'✅ Set' if settings.openai_api_key else '❌ Missing'}")
        print(f"Email: {'✅ Set' if settings.email_username else '❌ Not set'}")
        
        # Test agent initialization
        print(f"\nTesting agent initialization...")
        coordinator = AgentCoordinator(settings.openai_api_key)
        print("✅ Agent Coordinator initialized")
        
        # Test agent status
        status = coordinator.get_agent_status()
        print(f"✅ Found {len(status)} agents:")
        for name, info in status.items():
            print(f"   - {name}: {info['name']}")
        
        print(f"\n🎉 Car Finder is ready to use!")
        print(f"🚀 Next steps:")
        print(f"   1. Run API server: python main.py")
        print(f"   2. Run web interface: python web_interface.py")
        print(f"   3. Test with example: python example_usage.py")
        
        return True
        
    except Exception as e:
        print(f"❌ Error: {e}")
        print(f"   Check your environment setup and dependencies")
        return False

if __name__ == "__main__":
    success = main()
    exit(0 if success else 1)
