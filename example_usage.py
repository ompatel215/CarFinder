"""
Example usage of the Car Finder Agent Network
"""
import asyncio
import os
from agent_coordinator import AgentCoordinator
from models import SearchRequest, UserPreferences, CarListing

async def main():
    """Example usage of the Car Finder system"""
    
    # Check if OpenAI API key is set
    if not os.getenv("OPENAI_API_KEY"):
        print("❌ Please set your OPENAI_API_KEY environment variable")
        print("   export OPENAI_API_KEY='your_api_key_here'")
        return
    
    # Initialize the agent coordinator
    print("🚀 Initializing Car Finder Agent Network...")
    coordinator = AgentCoordinator(os.getenv("OPENAI_API_KEY"))
    
    # Example 1: Search for cars
    print("\n🔍 Example 1: Searching for cars...")
    
    preferences = UserPreferences(
        max_price=25000,
        min_year=2018,
        max_mileage=50000,
        makes=["Toyota", "Honda"],
        zip_code="90210"
    )
    
    search_request = SearchRequest(
        preferences=preferences,
        max_results=10
    )
    
    try:
        search_results = await coordinator.execute_car_search_workflow(search_request)
        print(f"✅ Search completed: {search_results.get('status')}")
        
        if search_results.get('filtered_listings'):
            print(f"📊 Found {len(search_results['filtered_listings'])} matching cars")
            for i, listing in enumerate(search_results['filtered_listings'][:3], 1):
                car = listing['listing']
                print(f"   {i}. {car['year']} {car['make']} {car['model']} - ${car['price']:,.0f}")
        else:
            print("ℹ️  No listings found (this is expected in demo mode)")
            
    except Exception as e:
        print(f"❌ Search failed: {e}")
    
    # Example 2: Draft negotiation email
    print("\n📧 Example 2: Drafting negotiation email...")
    
    # Create a sample listing
    sample_listing = CarListing(
        id="demo_123",
        title="2019 Toyota Camry LE",
        price=22000,
        year=2019,
        make="Toyota",
        model="Camry",
        mileage=35000,
        listing_url="https://example.com/listing",
        source="autotrader"
    )
    
    user_info = {
        "name": "John Smith",
        "email": "john@example.com",
        "phone": "555-1234"
    }
    
    negotiation_params = {
        "strategy": "friendly_inquiry",
        "tone": "professional",
        "proposed_price": 20000,
        "send_email": False
    }
    
    try:
        negotiation_results = await coordinator.execute_negotiation_workflow(
            listing=sample_listing,
            user_info=user_info,
            negotiation_params=negotiation_params
        )
        
        print(f"✅ Negotiation workflow completed: {negotiation_results.get('status')}")
        
        if negotiation_results.get('email_draft'):
            email = negotiation_results['email_draft']
            print(f"📝 Email Subject: {email['subject']}")
            print(f"📄 Email Preview:")
            print("   " + email['body'][:200] + "...")
            
    except Exception as e:
        print(f"❌ Negotiation failed: {e}")
    
    # Example 3: Check system health
    print("\n🏥 Example 3: System health check...")
    health = coordinator.get_system_health()
    print(f"✅ System Status: {health['system']['status']}")
    print(f"🤖 Active Agents: {health['agents']['active']}/{health['agents']['total']}")
    print(f"📋 Active Tasks: {health['tasks']['active']}")
    
    # Example 4: Get agent capabilities
    print("\n🛠️  Example 4: Agent capabilities...")
    agent_status = coordinator.get_agent_status()
    for agent_name, agent_info in agent_status.items():
        print(f"   {agent_name}: {', '.join(agent_info['capabilities'])}")
    
    print("\n🎉 Example completed! Check the README for more detailed usage instructions.")

if __name__ == "__main__":
    asyncio.run(main())
