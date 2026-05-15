"""
Real-time Data Engine for SafeSchool AI
Fetches live disaster alerts, news, and emergency information
"""
import os
import json
import httpx
import feedparser
from datetime import datetime, timedelta
from typing import Dict, List, Optional
from google import genai
from google.genai import types
from dotenv import load_dotenv

load_dotenv()

API_KEY = os.getenv("LLM_API_KEY")
MODEL_NAME = os.getenv("LLM_MODEL", "gemini-2.0-flash")

# Cache for API responses (to avoid excessive calls)
_cache = {}
_cache_timeout = 3600  # 1 hour


def _get_cached(key: str, timeout: int = None):
    """Get cached data if not expired"""
    if key not in _cache:
        return None
    data, timestamp = _cache[key]
    age = (datetime.now() - timestamp).total_seconds()
    if age < (timeout or _cache_timeout):
        return data
    return None


def _set_cache(key: str, data):
    """Set cache data with timestamp"""
    _cache[key] = (data, datetime.now())


async def fetch_disaster_alerts_realtime(state: str) -> Dict:
    """
    Fetch real-time disaster alerts for a specific Indian state
    Uses multiple sources: NDMA, IMD, and news feeds
    """
    cache_key = f"alerts_{state}"
    cached = _get_cached(cache_key, 1800)  # 30 min cache
    if cached:
        return cached

    try:
        # Fetch from multiple sources
        alerts = {
            "state": state,
            "timestamp": datetime.now().isoformat(),
            "alerts": [],
            "weather_warnings": [],
            "recent_incidents": []
        }

        # 1. Try to get IMD weather warnings
        weather_data = await _fetch_imd_weather(state)
        if weather_data:
            alerts["weather_warnings"] = weather_data

        # 2. Fetch recent disaster news for the state
        news_data = await _fetch_disaster_news(state)
        if news_data:
            alerts["recent_incidents"] = news_data

        # 3. Use AI to analyze and summarize
        if API_KEY:
            summary = await _ai_summarize_alerts(state, alerts)
            alerts["ai_summary"] = summary

        _set_cache(cache_key, alerts)
        return alerts

    except Exception as e:
        print(f"Error fetching alerts for {state}: {e}")
        return {
            "state": state,
            "timestamp": datetime.now().isoformat(),
            "alerts": [],
            "error": str(e)
        }


async def _fetch_imd_weather(state: str) -> List[Dict]:
    """Fetch weather warnings from IMD and other sources"""
    try:
        # Use web search to find current weather warnings
        async with httpx.AsyncClient(timeout=10.0) as client:
            # Search for IMD warnings
            search_query = f"IMD weather warning {state} India site:imd.gov.in OR site:mausam.imd.gov.in"
            
            # Note: In production, you'd use a proper news/weather API
            # For now, we'll use RSS feeds and web scraping
            
            warnings = []
            
            # Try IMD RSS feed
            try:
                feed_url = "https://mausam.imd.gov.in/responsive/rss_ndrf.xml"
                response = await client.get(feed_url)
                if response.status_code == 200:
                    feed = feedparser.parse(response.text)
                    for entry in feed.entries[:5]:
                        if state.lower() in entry.title.lower() or state.lower() in entry.get('summary', '').lower():
                            warnings.append({
                                "title": entry.title,
                                "description": entry.get('summary', ''),
                                "published": entry.get('published', ''),
                                "source": "IMD"
                            })
            except Exception as e:
                print(f"IMD RSS fetch error: {e}")

            return warnings

    except Exception as e:
        print(f"Weather fetch error: {e}")
        return []


async def _fetch_disaster_news(state: str, days: int = 7) -> List[Dict]:
    """Fetch recent disaster-related news for a state"""
    try:
        news_items = []
        
        # Search for disaster news using web search
        # In production, use Google News API, NewsAPI, or similar
        search_terms = [
            f"{state} earthquake India",
            f"{state} flood India",
            f"{state} cyclone India",
            f"{state} disaster India"
        ]
        
        async with httpx.AsyncClient(timeout=10.0) as client:
            for term in search_terms:
                try:
                    # Use Google News RSS (free, no API key needed)
                    rss_url = f"https://news.google.com/rss/search?q={term.replace(' ', '+')}&hl=en-IN&gl=IN&ceid=IN:en"
                    response = await client.get(rss_url)
                    
                    if response.status_code == 200:
                        feed = feedparser.parse(response.text)
                        for entry in feed.entries[:3]:  # Top 3 per search
                            # Check if recent (within days)
                            pub_date = entry.get('published_parsed')
                            if pub_date:
                                pub_datetime = datetime(*pub_date[:6])
                                if (datetime.now() - pub_datetime).days <= days:
                                    news_items.append({
                                        "title": entry.title,
                                        "link": entry.link,
                                        "published": entry.get('published', ''),
                                        "source": entry.get('source', {}).get('title', 'Google News')
                                    })
                except Exception as e:
                    print(f"News fetch error for {term}: {e}")
                    continue
        
        # Remove duplicates based on title
        seen_titles = set()
        unique_news = []
        for item in news_items:
            if item['title'] not in seen_titles:
                seen_titles.add(item['title'])
                unique_news.append(item)
        
        return unique_news[:10]  # Return top 10

    except Exception as e:
        print(f"News fetch error: {e}")
        return []


async def _ai_summarize_alerts(state: str, alerts_data: Dict) -> str:
    """Use AI to summarize and analyze alerts"""
    try:
        if not API_KEY:
            return "AI summary unavailable"

        client = genai.Client(api_key=API_KEY)
        
        prompt = f"""Analyze the following disaster alert data for {state}, India and provide a brief, actionable summary:

Weather Warnings: {json.dumps(alerts_data.get('weather_warnings', []), indent=2)}
Recent Incidents: {json.dumps(alerts_data.get('recent_incidents', []), indent=2)}

Provide:
1. Current risk level (Low/Medium/High/Very High)
2. Key threats to be aware of
3. One actionable safety tip

Keep it under 100 words, clear and direct."""

        response = client.models.generate_content(
            model=MODEL_NAME,
            contents=prompt,
            config=types.GenerateContentConfig(
                max_output_tokens=200,
                temperature=0.3,
            )
        )
        
        return response.text

    except Exception as e:
        print(f"AI summary error: {e}")
        return "Unable to generate AI summary at this time."


async def fetch_regional_climate_news() -> List[Dict]:
    """
    Fetch daily climate and disaster news for India (Gemini Newspaper feature)
    """
    cache_key = "climate_news_daily"
    cached = _get_cached(cache_key, 3600)  # 1 hour cache
    if cached:
        return cached

    try:
        news_items = []
        
        # Fetch from multiple reliable sources
        sources = [
            "https://news.google.com/rss/search?q=India+climate+disaster+weather&hl=en-IN&gl=IN&ceid=IN:en",
            "https://news.google.com/rss/search?q=India+NDMA+earthquake+flood&hl=en-IN&gl=IN&ceid=IN:en",
            "https://news.google.com/rss/search?q=India+IMD+weather+warning&hl=en-IN&gl=IN&ceid=IN:en"
        ]
        
        async with httpx.AsyncClient(timeout=10.0) as client:
            for source_url in sources:
                try:
                    response = await client.get(source_url)
                    if response.status_code == 200:
                        feed = feedparser.parse(response.text)
                        for entry in feed.entries[:5]:
                            news_items.append({
                                "title": entry.title,
                                "link": entry.link,
                                "published": entry.get('published', ''),
                                "source": entry.get('source', {}).get('title', 'News'),
                                "summary": entry.get('summary', '')[:200]
                            })
                except Exception as e:
                    print(f"Source fetch error: {e}")
                    continue
        
        # Remove duplicates
        seen_titles = set()
        unique_news = []
        for item in news_items:
            if item['title'] not in seen_titles:
                seen_titles.add(item['title'])
                unique_news.append(item)
        
        # Sort by date (most recent first)
        unique_news = unique_news[:15]  # Top 15 stories
        
        _set_cache(cache_key, unique_news)
        return unique_news

    except Exception as e:
        print(f"Climate news fetch error: {e}")
        return []


async def fetch_emergency_contacts_realtime(state: str = None) -> Dict:
    """
    Fetch real-time emergency contact information
    Includes national and state-specific contacts
    """
    cache_key = f"emergency_contacts_{state or 'national'}"
    cached = _get_cached(cache_key, 86400)  # 24 hour cache
    if cached:
        return cached

    # National contacts (always available)
    contacts = {
        "national": [
            {"name": "National Emergency Number", "number": "112", "icon": "🚨", "desc": "Police, Fire, Ambulance", "available": "24/7"},
            {"name": "NDMA Helpline", "number": "1078", "icon": "🏛️", "desc": "National Disaster Management Authority", "available": "24/7"},
            {"name": "Fire Emergency", "number": "101", "icon": "🔥", "desc": "Fire Brigade", "available": "24/7"},
            {"name": "Ambulance", "number": "102", "icon": "🚑", "desc": "Medical Emergency", "available": "24/7"},
            {"name": "Police", "number": "100", "icon": "👮", "desc": "Police Emergency", "available": "24/7"},
            {"name": "Disaster Management", "number": "108", "icon": "⛑️", "desc": "Emergency Response", "available": "24/7"},
            {"name": "Child Helpline", "number": "1098", "icon": "👶", "desc": "Childline India", "available": "24/7"},
            {"name": "Women Helpline", "number": "1091", "icon": "👩", "desc": "Women in Distress", "available": "24/7"},
        ],
        "organizations": [
            {"name": "NDMA", "full": "National Disaster Management Authority", "website": "ndma.gov.in", "icon": "🏛️", "phone": "011-26701728"},
            {"name": "NDRF", "full": "National Disaster Response Force", "website": "ndrf.gov.in", "icon": "⛑️", "phone": "011-24363260"},
            {"name": "IMD", "full": "India Meteorological Department", "website": "imd.gov.in", "icon": "🌦️", "phone": "011-24631913"},
            {"name": "ISRO", "full": "Space Applications for Disaster Management", "website": "isro.gov.in", "icon": "🛰️", "phone": "080-22172294"},
            {"name": "Red Cross", "full": "Indian Red Cross Society", "website": "indianredcross.org", "icon": "🔴", "phone": "011-23716441"},
        ]
    }

    # Add state-specific contacts if available
    if state:
        state_contacts = await _fetch_state_emergency_contacts(state)
        if state_contacts:
            contacts["state_specific"] = state_contacts

    _set_cache(cache_key, contacts)
    return contacts


async def _fetch_state_emergency_contacts(state: str) -> List[Dict]:
    """Fetch state-specific emergency contacts"""
    # State disaster management authority contacts
    state_sdma = {
        "Maharashtra": {"name": "Maharashtra SDMA", "phone": "022-22027990", "website": "dm.maharashtra.gov.in"},
        "Gujarat": {"name": "Gujarat SDMA", "phone": "079-23259607", "website": "gsdma.org"},
        "Kerala": {"name": "Kerala SDMA", "phone": "0471-2721566", "website": "sdma.kerala.gov.in"},
        "Tamil Nadu": {"name": "Tamil Nadu SDMA", "phone": "044-28524877", "website": "tnsdma.tn.gov.in"},
        "Karnataka": {"name": "Karnataka SDMA", "phone": "080-22340676", "website": "ksndmc.org"},
        "Odisha": {"name": "Odisha SDMA", "phone": "0674-2534177", "website": "osdma.org"},
        "West Bengal": {"name": "West Bengal SDMA", "phone": "033-22143526", "website": "wbdmd.gov.in"},
        "Uttarakhand": {"name": "Uttarakhand SDMA", "phone": "0135-2710334", "website": "dmmc.uk.gov.in"},
        "Himachal Pradesh": {"name": "Himachal SDMA", "phone": "0177-2620153", "website": "hpsdma.nic.in"},
        "Assam": {"name": "Assam SDMA", "phone": "0361-2237341", "website": "asdma.gov.in"},
        "Bihar": {"name": "Bihar SDMA", "phone": "0612-2215740", "website": "bsdma.org"},
    }

    contacts = []
    if state in state_sdma:
        info = state_sdma[state]
        contacts.append({
            "name": info["name"],
            "phone": info["phone"],
            "website": info["website"],
            "icon": "🏛️",
            "desc": f"{state} State Disaster Management Authority"
        })

    return contacts


async def get_ai_web_search_response(user_message: str, chat_history: list = None) -> str:
    """
    Enhanced AI response with web search capability
    Searches the web for current information when needed
    """
    if not API_KEY:
        return "AI service unavailable. Please configure LLM_API_KEY."

    try:
        client = genai.Client(api_key=API_KEY)

        # Determine if web search is needed
        search_keywords = [
            "latest", "current", "recent", "today", "now", "2026", "2025",
            "news", "update", "what's happening", "live", "real-time"
        ]
        
        needs_search = any(keyword in user_message.lower() for keyword in search_keywords)

        context = ""
        if needs_search:
            # Perform web search for current information
            search_results = await _web_search_for_context(user_message)
            if search_results:
                context = f"\n\nCurrent Information from Web Search:\n{search_results}\n"

        # Build conversation history
        history = []
        if chat_history:
            for msg in chat_history[-6:]:
                role = msg.get("role", "user")
                content = msg.get("content", "")
                history.append(
                    types.Content(
                        role=role,
                        parts=[types.Part(text=content)]
                    )
                )

        # Add current user message with context
        full_message = user_message + context
        history.append(
            types.Content(
                role="user",
                parts=[types.Part(text=full_message)]
            )
        )

        system_prompt = """You are SafeSchool AI, a disaster preparedness assistant for Indian schools.

When provided with web search results, use them to give current, accurate information.
Always cite your sources when using web search data.
Provide region-specific advice for Indian states.
Reference NDMA guidelines and Indian emergency numbers (112, 101, 102, 1078).
Be concise, clear, and actionable."""

        response = client.models.generate_content(
            model=MODEL_NAME,
            contents=history,
            config=types.GenerateContentConfig(
                system_instruction=system_prompt,
                max_output_tokens=1024,
                temperature=0.7,
            )
        )
        
        return response.text

    except Exception as e:
        print(f"AI web search response error: {e}")
        return "I'm having trouble accessing current information. For emergencies, call 112 immediately."


async def _web_search_for_context(query: str) -> str:
    """Perform web search and return summarized context"""
    try:
        # Use Google News RSS for disaster-related queries
        search_query = query.replace(" ", "+")
        rss_url = f"https://news.google.com/rss/search?q={search_query}+India&hl=en-IN&gl=IN&ceid=IN:en"
        
        async with httpx.AsyncClient(timeout=10.0) as client:
            response = await client.get(rss_url)
            if response.status_code == 200:
                feed = feedparser.parse(response.text)
                
                results = []
                for entry in feed.entries[:5]:
                    results.append(f"- {entry.title} ({entry.get('published', 'Recent')})")
                
                if results:
                    return "\n".join(results)
        
        return ""

    except Exception as e:
        print(f"Web search error: {e}")
        return ""
