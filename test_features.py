"""
Feature Testing Script for SafeSchool AI
Tests all real-time data features and Phase 2 implementations
"""
import asyncio
import sys
from realtime_data import (
    fetch_disaster_alerts_realtime,
    fetch_regional_climate_news,
    fetch_emergency_contacts_realtime,
    get_ai_web_search_response
)


async def test_disaster_alerts():
    """Test real-time disaster alerts fetching"""
    print("\n" + "="*60)
    print("TEST 1: Real-Time Disaster Alerts")
    print("="*60)
    
    test_states = ["Maharashtra", "Kerala", "Gujarat"]
    
    for state in test_states:
        print(f"\n📍 Testing {state}...")
        try:
            alerts = await fetch_disaster_alerts_realtime(state)
            print(f"✅ Success!")
            print(f"   - Timestamp: {alerts.get('timestamp', 'N/A')}")
            print(f"   - Weather Warnings: {len(alerts.get('weather_warnings', []))}")
            print(f"   - Recent Incidents: {len(alerts.get('recent_incidents', []))}")
            if 'ai_summary' in alerts:
                print(f"   - AI Summary: {alerts['ai_summary'][:100]}...")
        except Exception as e:
            print(f"❌ Error: {e}")


async def test_climate_news():
    """Test climate news digest fetching"""
    print("\n" + "="*60)
    print("TEST 2: Gemini Newspaper (Climate News)")
    print("="*60)
    
    try:
        news_items = await fetch_regional_climate_news()
        print(f"✅ Success! Fetched {len(news_items)} news items")
        
        if news_items:
            print("\n📰 Sample Headlines:")
            for i, item in enumerate(news_items[:5], 1):
                print(f"   {i}. {item['title'][:80]}...")
                print(f"      Source: {item['source']} | {item['published']}")
        else:
            print("⚠️  No news items found (may be cached or API issue)")
    except Exception as e:
        print(f"❌ Error: {e}")


async def test_emergency_contacts():
    """Test emergency contacts fetching"""
    print("\n" + "="*60)
    print("TEST 3: Emergency Contacts")
    print("="*60)
    
    test_states = ["Maharashtra", "Kerala", None]
    
    for state in test_states:
        state_name = state or "National"
        print(f"\n📞 Testing {state_name}...")
        try:
            contacts = await fetch_emergency_contacts_realtime(state)
            print(f"✅ Success!")
            print(f"   - National Contacts: {len(contacts.get('national', []))}")
            print(f"   - Organizations: {len(contacts.get('organizations', []))}")
            if state and 'state_specific' in contacts:
                print(f"   - State-Specific: {len(contacts.get('state_specific', []))}")
        except Exception as e:
            print(f"❌ Error: {e}")


async def test_ai_web_search():
    """Test AI web search capability"""
    print("\n" + "="*60)
    print("TEST 4: AI Web Search")
    print("="*60)
    
    test_queries = [
        "What are the latest weather warnings in India?",
        "Recent earthquake news in India",
        "Current flood situation in India"
    ]
    
    for query in test_queries:
        print(f"\n🔍 Query: {query}")
        try:
            response = await get_ai_web_search_response(query, [])
            print(f"✅ Success!")
            print(f"   Response: {response[:200]}...")
        except Exception as e:
            print(f"❌ Error: {e}")


async def test_caching():
    """Test caching mechanism"""
    print("\n" + "="*60)
    print("TEST 5: Caching Performance")
    print("="*60)
    
    import time
    
    print("\n⏱️  Testing cache performance for Maharashtra alerts...")
    
    # First call (should fetch from API)
    start = time.time()
    alerts1 = await fetch_disaster_alerts_realtime("Maharashtra")
    time1 = time.time() - start
    print(f"   First call: {time1:.2f}s (API fetch)")
    
    # Second call (should use cache)
    start = time.time()
    alerts2 = await fetch_disaster_alerts_realtime("Maharashtra")
    time2 = time.time() - start
    print(f"   Second call: {time2:.2f}s (cached)")
    
    if time2 < time1:
        print(f"✅ Cache working! Speedup: {time1/time2:.1f}x faster")
    else:
        print("⚠️  Cache may not be working as expected")


def test_database_models():
    """Test database models"""
    print("\n" + "="*60)
    print("TEST 6: Database Models")
    print("="*60)
    
    try:
        from models import init_db, SessionLocal, User, EmergencyEvent, SafetyCheckIn, HazardReport
        
        print("\n🗄️  Initializing database...")
        init_db()
        print("✅ Database initialized successfully")
        
        db = SessionLocal()
        try:
            # Test user query
            users = db.query(User).all()
            print(f"✅ Users table: {len(users)} users found")
            
            # Test emergency events
            emergencies = db.query(EmergencyEvent).all()
            print(f"✅ Emergency events table: {len(emergencies)} events found")
            
            # Test check-ins
            checkins = db.query(SafetyCheckIn).all()
            print(f"✅ Safety check-ins table: {len(checkins)} check-ins found")
            
            # Test hazard reports
            reports = db.query(HazardReport).all()
            print(f"✅ Hazard reports table: {len(reports)} reports found")
            
        finally:
            db.close()
            
    except Exception as e:
        print(f"❌ Error: {e}")


def test_imports():
    """Test all imports"""
    print("\n" + "="*60)
    print("TEST 7: Module Imports")
    print("="*60)
    
    modules = [
        ("fastapi", "FastAPI"),
        ("sqlalchemy", "SQLAlchemy"),
        ("google.genai", "Gemini AI"),
        ("feedparser", "RSS Parser"),
        ("httpx", "HTTP Client"),
        ("jinja2", "Jinja2 Templates"),
        ("dotenv", "Python Dotenv"),
    ]
    
    for module_name, display_name in modules:
        try:
            __import__(module_name)
            print(f"✅ {display_name}: Installed")
        except ImportError:
            print(f"❌ {display_name}: NOT INSTALLED")


async def run_all_tests():
    """Run all tests"""
    print("\n" + "="*60)
    print("🧪 SafeSchool AI - Feature Testing Suite")
    print("="*60)
    
    # Test imports first
    test_imports()
    
    # Test database
    test_database_models()
    
    # Test real-time features
    await test_disaster_alerts()
    await test_climate_news()
    await test_emergency_contacts()
    
    # Test AI features (only if API key is set)
    import os
    if os.getenv("LLM_API_KEY"):
        await test_ai_web_search()
    else:
        print("\n⚠️  Skipping AI tests (LLM_API_KEY not set)")
    
    # Test caching
    await test_caching()
    
    print("\n" + "="*60)
    print("✅ All tests completed!")
    print("="*60)
    print("\n💡 Next steps:")
    print("   1. Run 'python app.py' to start the server")
    print("   2. Visit http://localhost:8000")
    print("   3. Login with: admin/admin123 or student1/student123")
    print("   4. Test features in the browser")
    print("\n")


if __name__ == "__main__":
    try:
        asyncio.run(run_all_tests())
    except KeyboardInterrupt:
        print("\n\n⚠️  Tests interrupted by user")
        sys.exit(0)
    except Exception as e:
        print(f"\n\n❌ Fatal error: {e}")
        import traceback
        traceback.print_exc()
        sys.exit(1)
